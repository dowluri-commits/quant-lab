"""FX carry paper engine (H004b book + H004d stop), one step per completed UTC weekday.

For each new close D (in order, catching up after downtime):
  1. mark both books to the close: price move, carry accrual (r_ccy - r_USD)/260, swap markup
  2. shadow book = H004b without the stop; it drives the stop rule
  3. target weights from rates usable at D+1 (same clock as the backtest) and the last 60 closes
  4. stop/re-entry step on the shadow equity; live target = target if in the market else 0
  5. trade both books through the no-trade band; live fills at the close bid/ask + commission,
     shadow at the backtest's modelled cost
Positions are USD notionals per currency (+ long the currency vs USD) and drift with price.
"""
from __future__ import annotations

import logging
import time
from datetime import date, timedelta

import numpy as np
import pandas as pd

from qlab.data import fred
from qlab.paper_fx.config import FxConfig
from qlab.paper_fx.ledger import FxLedger
from qlab.paper_fx.source import FxSource
from qlab.strategies import fx_carry as fc

log = logging.getLogger("qlab.paper_fx")
CCYS = list(fc.PAIRS)


def usd_values(closes: pd.DataFrame) -> pd.DataFrame:
    """Closes (pair, bid/ask) -> USD value of each currency (mid)."""
    out = {}
    for c, (pair, direct) in fc.PAIRS.items():
        if (pair, "bid") in closes.columns:
            mid = (closes[(pair, "bid")] + closes[(pair, "ask")]) / 2
            out[c] = mid if direct else 1.0 / mid
        else:
            out[c] = pd.Series(np.nan, index=closes.index)
    return pd.DataFrame(out)


def half_spread_bps(closes: pd.DataFrame) -> pd.DataFrame:
    out = {}
    for c, (pair, _) in fc.PAIRS.items():
        if (pair, "bid") in closes.columns:
            b, a = closes[(pair, "bid")], closes[(pair, "ask")]
            out[c] = (a - b) / ((a + b) / 2) * 1e4 / 2
    return pd.DataFrame(out).reindex(columns=CCYS)


class FxEngine:
    def __init__(self, cfg: FxConfig, source: FxSource, ledger: FxLedger):
        self.cfg, self.src, self.led = cfg, source, ledger

    # ---------- setup ----------
    def bootstrap(self) -> None:
        if self.led.get("last_day") is not None:
            return
        end = self.src.today() - timedelta(days=1)
        start = end - timedelta(days=self.cfg.history_days)
        log.info("Bootstrapping %s .. %s closes", start, end)
        hist = self.src.history(start, end)
        hist = hist[[d.weekday() < 5 for d in hist.index]]
        for day, row in hist.iterrows():
            cl = {p: (row[(p, "bid")], row[(p, "ask")]) for p, _ in fc.PAIRS.values()
                  if (p, "bid") in row.index and np.isfinite(row[(p, "bid")]) and np.isfinite(row[(p, "ask")])}
            self.led.save_closes(str(day), cl)
        model = half_spread_bps(self.led.closes()).median() + self.cfg.commission_bps
        model = model.fillna(model.max())
        last = str(max(hist.index))
        st, eq_hist = self.warm_stop(self.led.closes(), model)
        for k, v in {"last_day": last, "started_day": last, "equity": self.cfg.capital_usd,
                     "shadow_equity": self.cfg.capital_usd, "live_pos": {}, "shadow_pos": {},
                     "stop": st.to_dict(), "shadow_eq_hist": eq_hist,
                     "model_cost_bps": model.round(3).to_dict(), "stops": 0}.items():
            self.led.set(k, v)
        self.led.commit()
        log.info("Bootstrapped %d days; trading starts after %s; stop rule says %s", len(hist), last,
                 "IN" if st.inn else f"FLAT ({st.days_since_stop} days since the stop)")

    def warm_stop(self, closes: pd.DataFrame, model_bps: pd.Series) -> tuple[fc.StopState, list[float]]:
        """Replay the no-stop book over the bootstrap history so a fresh bot starts in the stop state
        the rule is actually in (e.g. flat after a recent stop), not blindly in the market."""
        cfg = self.cfg
        vals = usd_values(closes)
        vals.index = pd.DatetimeIndex([pd.Timestamp(d, tz="UTC") + pd.Timedelta("1D") for d in vals.index])
        rets = vals.pct_change(fill_method=None)
        monthly = self.src.rates_monthly()
        rates = pd.DataFrame({c: fred.usable_daily(monthly[cc], vals.index, cfg.rate_lag_months)
                              for c, cc in fc.RATE_CC.items()})
        carry = rates[CCYS].sub(rates["USD"], axis=0)
        W = fc.weights(rates, rets[CCYS], cfg.k, cfg.target_vol, cfg.max_gross, cfg.vol_look)
        shadow, *_ = fc.backtest(W, rets[CCYS], carry, model_bps.reindex(CCYS), cfg.swap_markup,
                                 buffer=cfg.buffer)
        eq = (1 + shadow.fillna(0)).cumprod().to_numpy()
        ma = vals.rolling(cfg.reentry_sma, min_periods=cfg.reentry_sma).mean()
        st = fc.StopState(days_since_reentry=-1)
        for i, t in enumerate(W.index):
            longs = W.columns[W.loc[t] > 0]
            above = len(longs) > 0 and bool((vals.loc[t, longs] > ma.loc[t, longs]).all())
            st, _ = fc.stop_step(st, eq[:i + 1], above, cfg.stop, cfg.cooldown, cfg.stop_look)
        hist = (eq[-(cfg.stop_look + 5):] / eq[-1] * cfg.capital_usd).tolist()
        return st, hist

    # ---------- daily step ----------
    def pending_days(self) -> list[date]:
        last = date.fromisoformat(self.led.get("last_day"))
        end = self.src.today() - timedelta(days=1)
        return [d.date() for d in pd.date_range(last + timedelta(days=1), end, freq="D") if d.weekday() < 5]

    def catch_up(self) -> int:
        n = 0
        for day in self.pending_days():
            if not self.process_day(day):
                break
            n += 1
        return n

    def _rates_at(self, day: date) -> pd.Series:
        t = pd.DatetimeIndex([pd.Timestamp(day, tz="UTC") + pd.Timedelta("1D")])
        monthly = self.src.rates_monthly()
        return pd.Series({c: float(fred.usable_daily(monthly[cc], t, self.cfg.rate_lag_months).iloc[0])
                          for c, cc in fc.RATE_CC.items()})

    def process_day(self, day: date) -> bool:
        cfg, led = self.cfg, self.led
        cl = self.src.day_close(day)
        missing = [p for p, _ in fc.PAIRS.values() if p not in cl]
        if missing:
            late = (self.src.today() - day).days
            if late <= cfg.max_wait_days:
                log.info("%s: waiting for closes of %s", day, " ".join(missing))
                return False
            log.warning("%s: no close for %s after %d days; carrying on without", day, " ".join(missing), late)
        if not cl:
            log.warning("%s: no closes at all (holiday?); skipping the day", day)
            led.set("last_day", str(day))
            led.commit()
            return True
        led.save_closes(str(day), cl)
        closes = led.closes()
        vals = usd_values(closes)
        rets = vals.pct_change(fill_method=None)
        r_t = rets.iloc[-1].fillna(0.0)
        rates = self._rates_at(day)
        carry = (rates[CCYS] - rates["USD"]).fillna(0.0)

        # 1. mark to market
        books, attrib = {}, {}
        for b in ("live", "shadow"):
            pos = pd.Series(led.get(f"{b}_pos"), dtype=float).reindex(CCYS).fillna(0.0)
            eq = led.get("equity" if b == "live" else "shadow_equity")
            price = float((pos * r_t).sum())
            carry_pnl = float((pos * carry / 100 / fc.PPY).sum())
            markup = float(pos.abs().sum() * cfg.swap_markup / fc.PPY)
            eq += price + carry_pnl - markup
            books[b] = [pos * (1 + r_t), eq]
            attrib[b] = (price, carry_pnl, markup, float(pos.abs().sum()))

        # 2-4. target and stop
        tgt = fc.target_weights(rates, rets.reindex(columns=CCYS), cfg.k, cfg.target_vol, cfg.max_gross,
                                cfg.vol_look)
        tgt = pd.Series(0.0, index=CCYS) if tgt is None else tgt.reindex(CCYS).fillna(0.0)
        hist = led.get("shadow_eq_hist") + [books["shadow"][1]]
        ma = vals.iloc[-cfg.reentry_sma:].mean() if len(vals) >= cfg.reentry_sma else vals.iloc[-1] * np.nan
        longs = [c for c in CCYS if tgt[c] > 0]
        above = bool(longs) and bool((vals.iloc[-1][longs] > ma[longs]).all())
        st, event = fc.stop_step(fc.StopState(**led.get("stop")), hist, above, cfg.stop, cfg.cooldown,
                                 cfg.stop_look)
        if event:
            log.warning("%s: %s (shadow equity %.2f, 20-day high %.2f)", day, event.upper(), hist[-1],
                        max(hist[-cfg.stop_look:]))
            led.set("stops", led.get("stops") + (event == "stop"))
        live_tgt = tgt if st.inn else tgt * 0.0

        # 5. trade
        model_bps = pd.Series(led.get("model_cost_bps")).reindex(CCYS)
        actual_bps = half_spread_bps(closes.iloc[[-1]]).iloc[0] + cfg.commission_bps
        costs = {}
        for b, target in (("shadow", tgt), ("live", live_tgt)):
            pos, eq = books[b]
            cur_w = pos / eq
            new_w = fc.buffer_step(cur_w, target, cfg.buffer)
            if b == "live":   # can't trade a currency with no close today: keep it
                new_w = new_w.where(vals.iloc[-1].notna(), cur_w)
            dn = (new_w - cur_w) * eq
            bps = (actual_bps if b == "live" else model_bps).fillna(model_bps)
            cost = float((dn.abs() * bps / 1e4).sum())
            eq -= cost
            books[b] = [new_w * eq, eq]
            costs[b] = cost
            if b == "live":
                for c in dn.index[dn.abs() > 1e-9]:
                    pair, direct = fc.PAIRS[c]
                    bid, ask = cl.get(pair, (np.nan, np.nan))
                    buy_pair = (dn[c] > 0) == direct           # long ccy = buy XXXUSD / sell USDXXX
                    px = ask if buy_pair else bid
                    units = abs(dn[c]) / px if direct else abs(dn[c])
                    reason = ("stop" if event == "stop" else "reentry" if event == "reentry" else
                              "open" if cur_w[c] == 0 else "close" if new_w[c] == 0 else "rebalance")
                    led.add_fill(day=str(day), ccy=c, pair=pair, side="BUY" if buy_pair else "SELL",
                                 units=float(units), price=float(px), usd_notional=float(dn[c]),
                                 cost_usd=float(abs(dn[c]) * bps[c] / 1e4),
                                 model_cost_usd=float(abs(dn[c]) * model_bps[c] / 1e4), reason=reason)

        price, carry_pnl, markup, gross = attrib["live"]
        led.add_daily(day=str(day), equity=books["live"][1], shadow_equity=books["shadow"][1], price_pnl=price,
                      carry_pnl=carry_pnl, markup=markup, costs=costs["live"], gross=gross,
                      in_market=int(st.inn), event=event or "",
                      detail={"weights": (books["live"][0] / books["live"][1]).round(4)[lambda s: s != 0].to_dict(),
                              "target": tgt.round(4)[lambda s: s != 0].to_dict(),
                              "rates": rates.round(3).to_dict(), "missing": missing})
        for k, v in {"live_pos": books["live"][0].to_dict(), "shadow_pos": books["shadow"][0].to_dict(),
                     "equity": books["live"][1], "shadow_equity": books["shadow"][1], "stop": st.to_dict(),
                     "shadow_eq_hist": hist[-(cfg.stop_look + 5):], "last_day": str(day)}.items():
            led.set(k, v)
        led.commit()
        log.info("%s: equity %.2f (price %+.2f carry %+.2f markup %.2f costs %.2f) %s%s", day,
                 books["live"][1], price, carry_pnl, markup, costs["live"],
                 "IN" if st.inn else "FLAT", f" [{event}]" if event else "")
        return True

    def run_forever(self) -> None:
        self.bootstrap()
        while True:
            try:
                n = self.catch_up()
                if n:
                    log.info("processed %d day(s)", n)
            except Exception:
                log.exception("cycle failed; retrying next poll")
            time.sleep(self.cfg.poll_minutes * 60)
