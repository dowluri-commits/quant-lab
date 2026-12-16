"""H004: FX carry, with and without a trend filter. Pre-registered in HYPOTHESES.md.

    python research/h004_fx_carry.py

Rates: FRED/OECD monthly short rates, usable two months after the month they average.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from h003_fx_trend import load as load_fx  # noqa: E402
from qlab import backtest, metrics  # noqa: E402
from qlab.data import fred  # noqa: E402
from qlab.strategies import trend  # noqa: E402

HOLDOUT_START = "2025-07-01"
PPY = 260
OUT = Path(__file__).parent / "results"
PAIRS = {"EURUSD": ("EZ", "US"), "GBPUSD": ("GB", "US"), "USDJPY": ("US", "JP"),
         "AUDUSD": ("AU", "US"), "USDCAD": ("US", "CA"), "USDCHF": ("US", "CH")}
MIN_CARRY = 0.25  # % p.a.
MARKUP = 0.005     # broker swap markup, deciding


def rates(days):
    out, notes = {}, []
    for cc in sorted({c for p in PAIRS.values() for c in p}):
        m, src = fred.short_rate(cc)
        out[cc] = fred.usable_daily(m, days)
        imm = src[(src == "immediate") & (src.index >= "2019-01-01")]
        if len(imm):
            notes.append(f"{cc}: immediate-rate splice for {imm.index[0]:%Y-%m}..{imm.index[-1]:%Y-%m}")
        notes.append(f"{cc}: last print {m.index[-1]:%Y-%m} (in force to end of sample)")
    return pd.DataFrame(out), notes


def build(px, cost, variant, markup=MARKUP, cost_mult=1.0, r=None):
    syms = [s for s in PAIRS if s in px.columns]
    px = px[syms]
    carry = pd.DataFrame({s: r[PAIRS[s][0]] - r[PAIRS[s][1]] for s in syms})  # % p.a., long pair
    sign = np.sign(carry).where(carry.abs() >= MIN_CARRY, 0.0)
    if variant == "A":
        sig = sign
    else:
        tr = trend.tsmom_signal(px, (10, 20, 40, 80, 160))
        sig = (sign * tr.abs()).where(np.sign(tr) == sign, 0.0)
    sig = sig.where(px.notna())
    w = trend.vol_target_weights(px, sig, target_vol=0.10, ppy=PPY, max_gross=4.0, min_history=170)
    # backtest carry = rate paid by a long per bar; a long pair *earns* the differential
    res = backtest.run(w, px.pct_change(fill_method=None), cost[syms] * cost_mult,
                       carry=-carry / 100 / PPY, buffer=0.005)
    held_gross = res.weights.shift(1).fillna(0).abs().sum(axis=1)
    net = res.returns - held_gross * markup / PPY
    return res, net, carry


def main():
    OUT.mkdir(exist_ok=True)
    _, px, cost = load_fx()
    r, notes = rates(px.index)
    print("Rate data:\n  " + "\n  ".join(notes))
    rows, per_pair, results = [], {}, {}
    for v in ("A", "B"):
        res, net, carry = build(px, cost, v, r=r)
        start = res.weights.abs().sum(axis=1).gt(0).idxmax()
        results[v] = (res, net, start)
        for label, rr in [("no markup", build(px, cost, v, 0.0, r=r)[1]), ("markup 0.5% [DECIDING]", net),
                          ("markup 1%", build(px, cost, v, 0.01, r=r)[1]),
                          ("costs x2, markup 0.5%", build(px, cost, v, cost_mult=2.0, r=r)[1])]:
            rr = rr[start:]
            s = metrics.summary(rr, PPY, n_trials=2)
            ho = rr[rr.index >= HOLDOUT_START]
            rows.append({"variant": f"{v}: {label}", "CAGR": s["CAGR"], "Vol": s["Vol"], "Sharpe": s["Sharpe"],
                         "MaxDD": s["MaxDD"], "DSR": s["DSR"], "Holdout_return": (1 + ho).prod() - 1,
                         **{str(y): x for y, x in metrics.by_year(rr).items()}})
        held = res.weights.shift(1).fillna(0)
        price_pnl = (held * px[held.columns].pct_change(fill_method=None).fillna(0))[start:].sum()
        carry_pnl = (held * carry.reindex(held.index).fillna(0) / 100 / PPY)[start:].sum()
        per_pair[v] = pd.DataFrame({"price": price_pnl, "carry": carry_pnl, "total": price_pnl + carry_pnl,
                                    "avg_weight": held[start:].mean(),
                                    "days_held": (held[start:] != 0).sum()})
    tbl = pd.DataFrame(rows).set_index("variant")
    pd.set_option("display.width", 240)
    print("\n" + tbl.to_string(float_format=lambda x: f"{x:+.2f}" if abs(x) < 10 else f"{x:.0f}"))
    tbl.to_csv(OUT / "h004_fx_carry.csv", float_format="%.4f")
    pp = pd.concat(per_pair, names=["variant", "pair"])
    print("\nPer pair (gross, before costs):\n" + pp.to_string(float_format=lambda x: f"{x:+.3f}"))
    pp.to_csv(OUT / "h004_per_pair.csv", float_format="%.4f")

    print("\nCarry differential (% p.a., long pair) by year-end:")
    _, _, carry = build(px, cost, "A", r=r)
    print(carry.resample("YE").last().round(2).to_string())

    print("\nPre-registered bar: Sharpe >= 0.4 after 0.5% markup, holdout >= 0, MaxDD >= -20%, "
          "no pair > 60% of gross P&L")
    for v in ("A", "B"):
        d = tbl.loc[f"{v}: markup 0.5% [DECIDING]"]
        tot = per_pair[v]["total"]
        share = (tot.clip(lower=0).max() / tot.clip(lower=0).sum()) if tot.clip(lower=0).sum() > 0 else np.nan
        checks = {"Sharpe": d.Sharpe >= 0.4, "holdout": d.Holdout_return >= 0, "MaxDD": d.MaxDD >= -0.20,
                  "concentration": share <= 0.60}
        print(f"  {v}: Sharpe {d.Sharpe:+.2f}, holdout {d.Holdout_return:+.1%}, MaxDD {d.MaxDD:+.1%}, "
              f"top pair {tot.idxmax()} {share:.0%} of positive P&L -> "
              f"{'PASS' if all(checks.values()) else 'FAIL ' + str([k for k, ok in checks.items() if not ok])}")


if __name__ == "__main__":
    main()
