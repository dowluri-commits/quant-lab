"""H002 funding-carry paper engine.

Daily cycle (00:05 UTC):  accrue funding -> risk check -> (monthly) universe -> signals
                          -> exits -> margin top-up/release -> entries -> snapshot
Monitor (every poll):     accrue funding -> liquidation check on mark-price highs since last
                          check -> alarm top-up if mark rose > topup_alarm since last top-up

Accounting (one USDT wallet):
    equity = cash + sum(spot_qty * spot_mid) + sum(margin + qty * (perp_entry - mark))
Funding is credited to the position's isolated margin, as on the exchange.
"""
from __future__ import annotations

import logging
import statistics
import time
from datetime import datetime, timezone

from qlab.paper import strategy as strat
from qlab.paper.broker import SimBroker, floor_step
from qlab.paper.config import Config
from qlab.paper.ledger import Ledger, Position
from qlab.paper.market import Market

log = logging.getLogger("qlab.paper")
HOUR_MS = 3_600_000


def utc(ms: int) -> datetime:
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc)


class Engine:
    def __init__(self, cfg: Config, market: Market, ledger: Ledger, broker: SimBroker | None = None):
        self.cfg, self.m, self.led = cfg, market, ledger
        self.broker = broker or SimBroker(market, cfg.fee_spot, cfg.fee_perp)
        if self.led.get("cash") is None:
            now = self.m.now_ms()
            self.led.set("cash", cfg.capital_usdt)
            self.led.set("started_ms", now)
            self.led.set("capital", cfg.capital_usdt)
            self.led.add_event(now, "start", None, capital=cfg.capital_usdt, mode=cfg.mode, leverage=cfg.leverage)
            self.led.commit()

    # ------------------------------------------------------------------ state helpers
    @property
    def cash(self) -> float:
        return float(self.led.get("cash"))

    @cash.setter
    def cash(self, v: float) -> None:
        self.led.set("cash", v)

    def equity(self, marks: dict[str, float], mids: dict[str, float]) -> float:
        eq = self.cash
        for p in self.led.positions().values():
            mark = marks.get(p.perp, p.perp_entry)
            mid = mids.get(p.spot, mark / p.scale)
            eq += p.spot_qty * mid + p.margin_balance(mark)
        return eq

    # ------------------------------------------------------------------ scheduling
    def cycle_due(self, now: int) -> bool:
        t = utc(now)
        hh, mm = (int(x) for x in self.cfg.daily_cycle_utc.split(":"))
        today = t.strftime("%Y-%m-%d")
        if self.led.get("last_cycle_day") is None:
            return True  # first start: act immediately
        return self.led.get("last_cycle_day") != today and (t.hour, t.minute) >= (hh, mm)

    def run_forever(self) -> None:
        log.info("paper bot running (mode=%s, leverage=%.2fx, capital=%.0f USDT)",
                 self.cfg.mode, self.cfg.leverage, self.cfg.capital_usdt)
        while True:
            try:
                now = self.m.now_ms()
                self.monitor(now)
                if self.cycle_due(now):
                    self.daily_cycle(now)
            except KeyboardInterrupt:
                raise
            except Exception:  # keep running; state is in SQLite
                log.exception("cycle failed; will retry")
                time.sleep(60)
                continue
            time.sleep(self.cfg.poll_seconds)

    # ------------------------------------------------------------------ daily cycle
    def daily_cycle(self, now: int) -> None:
        log.info("daily cycle %s", utc(now).isoformat(timespec="minutes"))
        self.accrue_funding(now, force=True)
        self.check_risk(now)

        perps = self.m.perp_symbols()
        spots = self.m.spot_symbols()
        universe = self.refresh_universe(now, perps)
        marks, mids = self.m.marks(), self.m.spot_mids()
        held = self.led.positions()

        pairs = {}
        for s in set(universe) | set(held):
            pr = strat.spot_pair_for(s, set(spots))
            if pr is None or s not in marks or pr.spot not in mids:
                continue
            if abs(mids[pr.spot] * pr.scale / marks[s] - 1) < self.cfg.max_spot_perp_gap:
                pairs[s] = pr
        tradeable = {s for s in pairs if s in universe}

        signals = {}
        for s in set(universe) | set(held):
            ev = self.m.funding_history(s, now - (self.cfg.signal_window_h + 24) * HOUR_MS)
            signals[s] = strat.funding_signal(ev, now, self.cfg.signal_window_h)

        exits, entries = strat.decide(set(held), signals, tradeable, self.cfg.enter_ann,
                                      self.cfg.exit_ann, self.cfg.n_slots)
        for s in exits:
            sig = signals.get(s)
            why = ("left universe" if s not in universe else "no spot hedge" if s not in pairs
                   else "no funding history" if sig is None else f"signal {sig:+.1%} < exit {self.cfg.exit_ann:.0%}")
            self.close(s, f"exit: {why}", now)

        marks = self.m.marks()
        for p in self.led.positions().values():
            p.signal = signals.get(p.perp) or 0.0
            self.top_up(p, marks.get(p.perp, p.perp_entry), "daily")
            self.release(p, marks.get(p.perp, p.perp_entry))
            self.led.save_position(p)

        eq = self.equity(marks, mids)
        notional = eq * (1 - self.cfg.reserve_frac) / self.cfg.n_slots / (1 + self.cfg.margin_frac)
        for s in entries:
            self.open(pairs[s], notional, signals[s], perps[s], spots[pairs[s].spot], marks[s], now)

        self.snapshot(now, universe=universe, signals={k: v for k, v in signals.items() if v is not None})
        self.led.set("last_cycle_day", utc(now).strftime("%Y-%m-%d"))
        self.led.commit()
        log.info("cycle done: %d pairs held, equity %.2f, cash %.2f",
                 len(self.led.positions()), self.equity(self.m.marks(), self.m.spot_mids()), self.cash)

    def refresh_universe(self, now: int, perps) -> list[str]:
        month = utc(now).strftime("%Y-%m")
        if self.led.get("universe_month") == month and self.led.get("universe"):
            return self.led.get("universe")
        vol24 = self.m.perp_24h_quote_volume()
        cands = strat.universe_candidates(perps, vol24, now, self.cfg.min_listing_days, self.cfg.universe_candidates)
        avg30 = {}
        for s in cands:
            v = self.m.perp_daily_quote_volume(s, 30)
            if len(v) >= 30:
                avg30[s] = statistics.fmean(v)
        uni = strat.rank_universe(avg30, self.cfg.universe_size)
        self.led.set("universe", uni)
        self.led.set("universe_month", month)
        self.led.add_event(now, "universe", None, month=month, members=uni)
        log.info("universe %s: %s", month, " ".join(uni))
        return uni

    # ------------------------------------------------------------------ trading
    def open(self, pair, notional, signal, pinfo, sinfo, mark, now) -> bool:
        m = self.cfg.margin_frac
        coarse = max(pinfo.step, sinfo.step / pair.scale)
        qty = floor_step(notional / mark, coarse)
        spot_qty = floor_step(qty * pair.scale, sinfo.step) if sinfo.step else qty * pair.scale
        if qty <= 0 or qty * mark < max(pinfo.min_notional, 5.0) or spot_qty * mark / pair.scale < sinfo.min_notional:
            self.led.add_event(now, "skip", pair.perp, why="below min notional", notional=notional)
            return False
        fs = self.broker.market_order("spot", pair.spot, "buy", spot_qty)
        fp = self.broker.market_order("perp", pair.perp, "sell", qty)
        if fs is None or fp is None:
            self.led.add_event(now, "skip", pair.perp, why="book too thin")
            return False
        margin = m * qty * fp.vwap
        need = fs.notional + fs.fee + fp.fee + margin
        eq = self.equity(self.m.marks(), self.m.spot_mids())
        if self.cash - need < 0.5 * self.cfg.reserve_frac * eq:
            self.led.add_event(now, "skip", pair.perp, why="cash reserve", need=need, cash=self.cash)
            return False
        self.cash = self.cash - need
        p = Position(pair.perp, pair.spot, pair.scale, qty, spot_qty, fs.vwap, fp.vwap, margin,
                     fp.vwap, now, now, now, float(signal))
        self.led.save_position(p)
        self.led.add_fill(pair.perp, fs, "open")
        self.led.add_fill(pair.perp, fp, "open")
        self.led.add_event(now, "open", pair.perp, notional=qty * fp.vwap, signal=signal,
                           basis_bps=(fs.vwap * pair.scale / fp.vwap - 1) * 1e4,
                           leg_gap_ms=fp.ts_ms - fs.ts_ms)
        log.info("OPEN  %-14s qty %g notional %.0f signal %.0f%%", pair.perp, qty, qty * fp.vwap, signal * 100)
        return True

    def close(self, perp: str, reason: str, now: int, liquidated_at: float | None = None) -> bool:
        p = self.led.positions()[perp]
        fs = self.broker.market_order("spot", p.spot, "sell", p.spot_qty)
        fp = None if liquidated_at else self.broker.market_order("perp", p.perp, "buy", p.qty)
        if fs is None or (fp is None and not liquidated_at):
            self.led.add_event(now, "close_failed", perp, reason=reason)
            log.warning("could not close %s (thin book); will retry", perp)
            return False
        self.cash = self.cash + fs.notional - fs.fee
        if liquidated_at:
            perp_pnl = -p.margin          # the whole isolated margin (incl. funding credited) is lost
        else:
            perp_pnl = p.qty * (p.perp_entry - fp.vwap)
            self.cash = self.cash + p.margin + perp_pnl - fp.fee
        self.led.add_fill(perp, fs, reason)
        if fp:
            self.led.add_fill(perp, fp, reason)

        # Round-trip decomposition from cash flows:
        #   net = spot P&L + perp P&L + funding - all fees (entry and exit, both legs)
        q = self.led.db
        funding = q.execute("SELECT COALESCE(SUM(amount),0) FROM funding WHERE perp=? AND ts_ms>=?",
                            (perp, p.opened_ms)).fetchone()[0]
        fees, slip = q.execute("SELECT COALESCE(SUM(fee),0), COALESCE(SUM(ABS(vwap-mid)*qty),0) FROM fills "
                               "WHERE perp=? AND ts_ms>=?", (perp, p.opened_ms)).fetchone()
        basis = p.spot_qty * (fs.vwap - p.spot_entry) + perp_pnl
        net = basis + funding - fees
        self.led.add_round_trip(perp=perp, opened_ms=p.opened_ms, closed_ms=now, reason=reason,
                                notional=p.qty * p.perp_entry, funding=funding, basis_pnl=basis,
                                fees=fees, slippage=slip, net=net)
        self.led.delete_position(perp)
        self.led.add_event(now, "close", perp, reason=reason, net=net, funding=funding)
        log.info("CLOSE %-14s %s  net %+.2f (funding %+.2f)", perp, reason, net, funding)
        return True

    # ------------------------------------------------------------------ margin & risk
    def top_up(self, p: Position, mark: float, reason: str) -> None:
        target = self.cfg.margin_frac * p.qty * mark
        need = target - p.margin_balance(mark)
        if need <= 0:
            return
        if self.cash < need:
            self.raise_cash(need - self.cash, exclude=p.perp)
        add = min(need, max(self.cash, 0.0))
        p.margin += add
        self.cash = self.cash - add
        p.ref_mark = mark
        self.led.add_event(self.m.now_ms(), "topup", p.perp, reason=reason, amount=add, short=need - add)

    def release(self, p: Position, mark: float) -> None:
        target = self.cfg.margin_frac * p.qty * mark
        bal = p.margin_balance(mark)
        if bal > self.cfg.release_excess_above * target:
            excess = bal - target
            p.margin -= excess
            self.cash = self.cash + excess
            p.ref_mark = mark
            self.led.add_event(self.m.now_ms(), "release", p.perp, amount=excess)

    def raise_cash(self, amount: float, exclude: str) -> None:
        now = self.m.now_ms()
        target = self.cash + amount
        for p in sorted(self.led.positions().values(), key=lambda x: x.signal):
            if self.cash >= target:
                break
            if p.perp != exclude:
                self.led.add_event(now, "trim", p.perp, why="cash for margin top-up", needed=amount)
                self.close(p.perp, "trim: cash for top-up", now)

    def check_risk(self, now: int) -> None:
        marks = self.m.marks()
        for p in list(self.led.positions().values()):
            mark = marks.get(p.perp)
            if mark is None:
                self.led.add_event(now, "warning", p.perp, why="no mark price (delisted?)")
                continue
            high = self.m.mark_high_since(p.perp, p.last_check_ms) or mark
            high = max(high, mark)
            liq = p.liq_price(self.cfg.mmr)
            if high >= liq:
                self.led.add_event(now, "liquidation", p.perp, mark_high=high, liq_price=liq,
                                   margin_lost=p.margin, excursion=high / p.ref_mark - 1)
                log.warning("LIQUIDATED %s: mark high %.6g >= liq %.6g", p.perp, high, liq)
                self.close(p.perp, "liquidation", now, liquidated_at=liq)
                continue
            if mark / p.ref_mark - 1 > self.cfg.topup_alarm:
                self.top_up(p, mark, "alarm")
            p.last_check_ms = now
            self.led.save_position(p)
        self.led.commit()

    def accrue_funding(self, now: int, force: bool = False) -> None:
        last = self.led.get("last_funding_poll", 0)
        if not force and now - last < 15 * 60_000:
            return
        for p in self.led.positions().values():
            for e in self.m.funding_history(p.perp, p.last_funding_ms + 1):
                if e.time_ms <= p.opened_ms or e.time_ms > now:
                    continue
                mark = e.mark or p.perp_entry
                amount = e.rate * p.qty * mark          # short receives when rate > 0
                if self.led.add_funding(p.perp, e.time_ms, e.rate, mark, amount):
                    p.margin += amount
                p.last_funding_ms = max(p.last_funding_ms, e.time_ms)
            self.led.save_position(p)
        self.led.set("last_funding_poll", now)
        self.led.commit()

    def monitor(self, now: int) -> None:
        self.accrue_funding(now)
        self.check_risk(now)
        last = self.led.get("last_snapshot_ms", 0)
        if now - last >= HOUR_MS:
            self.snapshot(now)
            self.led.commit()

    def snapshot(self, now: int, **detail) -> None:
        marks, mids = self.m.marks(), self.m.spot_mids()
        eq = self.equity(marks, mids)
        self.led.add_equity(now, eq, self.cash, len(self.led.positions()), **detail)
        self.led.set("last_snapshot_ms", now)
