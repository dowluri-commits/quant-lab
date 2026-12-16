"""H004c: H004b with crash-aware sizing (max of 60/250-day vol, gross cap 2x). Pre-registered.

    python research/h004c_fx_carry_crash.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import h004b_fx_carry_xs as b  # noqa: E402
from qlab import metrics  # noqa: E402

OUT = Path(__file__).parent / "results"


def returns(markup=b.MARKUP, cost_mult=1.0, crash_aware=True, data=None):
    vals, cost, rets, carry, rates = data or prepare()
    kw = dict(long_look=250, max_gross=2.0) if crash_aware else {}
    W = b.weights(rates, rets, 2, **kw)
    net, held, price, cpnl = b.backtest(W, rets, carry, cost, markup, cost_mult)
    return net, held


def prepare():
    vals, cost = b.load()
    rets = vals.pct_change(fill_method=None)
    rates = b.usable_rates(vals.index)
    carry = rates[list(b.PAIRS)].sub(rates["USD"], axis=0)
    return vals, cost, rets, carry, rates


def main():
    data = prepare()
    rows = {}
    for label, kw in [("H004c, markup 0.5% [DECIDING]", {}), ("H004c, markup 1%", {"markup": 0.01}),
                      ("H004c, costs x2", {"cost_mult": 2.0}),
                      ("H004b (reference)", {"crash_aware": False})]:
        net, held = returns(data=data, **kw)
        rows[label] = (net, held)
    start = rows["H004c, markup 0.5% [DECIDING]"][1].abs().sum(axis=1).gt(0).idxmax()
    out = []
    for label, (net, held) in rows.items():
        r = net[start:]
        pre, ho = r[r.index < b.HOLDOUT_START], r[r.index >= b.HOLDOUT_START]
        s, sp = metrics.summary(r, b.PPY, n_trials=4), metrics.summary(pre, b.PPY, n_trials=4)
        eq = (1 + r).cumprod(); dd = eq / eq.cummax() - 1
        out.append({"variant": label, "CAGR": s["CAGR"], "Vol": s["Vol"], "Sharpe": s["Sharpe"],
                    "Sharpe_pre_holdout": sp["Sharpe"], "DSR_pre": sp["DSR"], "MaxDD": s["MaxDD"],
                    "MaxDD_date": dd.idxmin().strftime("%Y-%m-%d"), "Holdout_return": (1 + ho).prod() - 1,
                    "avg_gross": held.shift(1).fillna(0).abs().sum(axis=1)[start:].mean(),
                    **{str(y): x for y, x in metrics.by_year(r).items()}})
    tbl = pd.DataFrame(out).set_index("variant")
    pd.set_option("display.width", 260)
    print(f"Common start {start:%Y-%m-%d} (250-day vol needs a year of history)")
    print(tbl.to_string(float_format=lambda x: f"{x:+.2f}" if abs(x) < 10 else f"{x:.0f}"))
    tbl.to_csv(OUT / "h004c_fx_carry_crash.csv", float_format="%.4f")
    g = rows["H004c, markup 0.5% [DECIDING]"][1].abs().sum(axis=1)
    gb = rows["H004b (reference)"][1].abs().sum(axis=1)
    print(f"\nGross going into COVID (2020-02-20): H004c {g['2020-02-20':].iloc[0]:.2f}x, H004b {gb['2020-02-20':].iloc[0]:.2f}x")
    d = tbl.loc["H004c, markup 0.5% [DECIDING]"]
    ok = d.Sharpe_pre_holdout >= 0.4 and d.MaxDD >= -0.20
    print(f"Pre-registered bar: Sharpe pre-holdout {d.Sharpe_pre_holdout:+.2f} (>= 0.4), MaxDD {d.MaxDD:+.1%} "
          f"(>= -20%) -> {'PASS' if ok else 'FAIL'}")


if __name__ == "__main__":
    main()
