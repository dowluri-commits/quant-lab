"""Paper-trading report: P&L decomposition and execution quality vs the backtest model."""
from __future__ import annotations

import json
from datetime import datetime, timezone

from qlab.paper.config import Config
from qlab.paper.ledger import Ledger


def _d(ms: int) -> str:
    return datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d %H:%M")


def report(cfg: Config, led: Ledger, marks: dict | None = None) -> str:
    q = led.db
    out = []
    started, capital = led.get("started_ms"), led.get("capital")
    if started is None:
        return "No paper account yet. Run `python -m qlab.paper run` first."
    eq_rows = q.execute("SELECT ts_ms, equity FROM equity ORDER BY ts_ms").fetchall()
    last_ts, last_eq = eq_rows[-1] if eq_rows else (started, capital)
    days = max((last_ts - started) / 86_400_000, 1e-9)
    ret = last_eq / capital - 1
    peak, mdd = capital, 0.0
    for _, e in eq_rows:
        peak = max(peak, e)
        mdd = min(mdd, e / peak - 1)
    out += ["H002 funding carry · paper account (simulated fills on live Binance books)",
            f"  running {days:.1f} days since {_d(started)} UTC · last snapshot {_d(last_ts)}",
            f"  equity {last_eq:,.2f} USDT (start {capital:,.0f}) · return {ret:+.2%}"
            + (f" · annualised {(1 + ret) ** (365 / days) - 1:+.1%}" if days >= 30 else " · (annualised shown after 30 days)"),
            f"  max drawdown {mdd:.2%} · cash {led.get('cash'):,.2f}"]

    funding = q.execute("SELECT COALESCE(SUM(amount),0), COUNT(*) FROM funding").fetchone()
    fees = q.execute("SELECT COALESCE(SUM(fee),0) FROM fills").fetchone()[0]
    slip = q.execute("SELECT COALESCE(SUM(ABS(vwap-mid)*qty),0) FROM fills").fetchone()[0]
    liqs = q.execute("SELECT COUNT(*) FROM events WHERE kind='liquidation'").fetchone()[0]
    topups = q.execute("SELECT COUNT(*), COALESCE(SUM(json_extract(detail,'$.amount')),0) FROM events "
                       "WHERE kind='topup'").fetchone()
    resid = (last_eq - capital) - funding[0] + fees
    out += ["", "P&L decomposition (USDT)",
            f"  funding received     {funding[0]:+12.2f}   ({funding[1]} payments)",
            f"  trading fees         {-fees:+12.2f}",
            f"  basis / mark-to-market (incl. slippage {slip:.2f}, liquidations) {resid:+.2f}",
            f"  liquidations {liqs} · margin top-ups {topups[0]} ({topups[1]:.2f} USDT)"]

    legs = q.execute("SELECT market, COUNT(*), AVG(slippage_bps), MAX(slippage_bps), "
                     "AVG(fee/(qty*vwap))*1e4 FROM fills GROUP BY market").fetchall()
    out += ["", "Execution quality (one-way, bps of notional)"]
    for mkt, n, avg, mx, fee_bps in legs:
        out.append(f"  {mkt:5s} legs {n:4d}: slippage avg {avg:5.2f} max {mx:6.2f} · fee {fee_bps:5.2f}")
    if legs:
        pair = sum(a + f for _, _, a, _, f in legs)
        verdict = "within" if pair <= 1.5 * cfg.model_pair_cost_bps else "ABOVE"
        out.append(f"  pair one-way cost {pair:.1f} bps vs backtest model {cfg.model_pair_cost_bps:.1f} bps "
                   f"-> {verdict} the 1.5x promotion band")
    opens = q.execute("SELECT detail FROM events WHERE kind='open'").fetchall()
    if opens:
        bas = [json.loads(d)["basis_bps"] for (d,) in opens]
        gaps = [json.loads(d)["leg_gap_ms"] for (d,) in opens]
        out.append(f"  entry basis (spot vs perp fill) avg {sum(bas) / len(bas):+.1f} bps · "
                   f"leg gap avg {sum(gaps) / len(gaps):.0f} ms")

    rts = q.execute("SELECT perp, opened_ms, closed_ms, reason, notional, funding, basis_pnl, fees, net "
                    "FROM round_trips ORDER BY closed_ms DESC LIMIT 10").fetchall()
    if rts:
        out += ["", "Last round trips"]
        for perp, o, c, why, n, f, b, fe, net in rts:
            out.append(f"  {perp:14s} {(c - o) / 86_400_000:5.1f}d notional {n:9.0f} funding {f:+8.2f} "
                       f"basis {b:+8.2f} fees {fe:7.2f} net {net:+8.2f}  [{why}]")

    pos = led.positions()
    out += ["", f"Open pairs: {len(pos)}/{cfg.n_slots}"]
    for p in sorted(pos.values(), key=lambda x: -x.signal):
        mark = (marks or {}).get(p.perp, p.perp_entry)
        liq = p.liq_price(cfg.mmr)
        out.append(f"  {p.perp:14s} notional {p.qty * mark:9.0f} signal {p.signal:6.1%} "
                   f"margin {p.margin_balance(mark) / (p.qty * mark):5.1%} liq +{liq / mark - 1:5.1%} away")
    uni = led.get("universe") or []
    out += ["", f"Universe {led.get('universe_month')}: {' '.join(uni)}"]
    return "\n".join(out)
