"""H004d: H004b + drawdown stop with trend-confirmed re-entry. Pre-registered in HYPOTHESES.md.

    python research/h004d_fx_carry_stop.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import h004b_fx_carry_xs as b  # noqa: E402
from qlab import metrics  # noqa: E402

OUT = Path(__file__).parent / "results"


def gate(shadow: pd.Series, W: pd.DataFrame, vals: pd.DataFrame, stop=0.05, cooldown=10, look=20, sma=20):
    """1 = in the market for weights decided at that close, 0 = flat. Also returns stop dates."""
    ma = vals.rolling(sma, min_periods=sma).mean()
    eq = (1 + shadow.fillna(0)).cumprod()
    mask = pd.Series(1.0, index=W.index)
    inn, last_stop_i, reentry_i, stops = True, None, 0, []
    for i, t in enumerate(W.index):
        if inn:
            ref = eq.iloc[max(i - look + 1, reentry_i):i + 1].max()
            if eq.iloc[i] / ref - 1 <= -stop:
                inn, last_stop_i = False, i
                stops.append(t)
        else:
            longs = W.columns[W.loc[t] > 0]
            ok = len(longs) > 0 and bool((vals.loc[t, longs] > ma.loc[t, longs]).all())
            if i - last_stop_i >= cooldown and ok:
                inn, reentry_i = True, i
        mask.iloc[i] = 1.0 if inn else 0.0
    return mask, stops


def main():
    vals, cost = b.load()
    rets = vals.pct_change(fill_method=None)
    rates = b.usable_rates(vals.index)
    carry = rates[list(b.PAIRS)].sub(rates["USD"], axis=0)
    W = b.weights(rates, rets, 2)
    shadow, held_s, _, _ = b.backtest(W, rets, carry, cost)
    start = held_s.abs().sum(axis=1).gt(0).idxmax()

    rows, detail = [], {}
    for label, kw in [("stop 5%, cooldown 10 [DECIDING]", {}), ("stop 4%", {"stop": 0.04}),
                      ("stop 6%", {"stop": 0.06}), ("cooldown 5", {"cooldown": 5}),
                      ("cooldown 20", {"cooldown": 20}), ("no stop (H004b)", None)]:
        if kw is None:
            net, held, n_stops, flat = shadow, held_s, 0, 0.0
        else:
            mask, stops = gate(shadow, W, vals, **kw)
            net, held, _, _ = b.backtest(W.mul(mask, axis=0), rets, carry, cost)
            n_stops, flat = len(stops), 1 - mask[start:].mean()
            detail[label] = (mask, stops, net)
        r = net[start:]
        pre, ho = r[r.index < b.HOLDOUT_START], r[r.index >= b.HOLDOUT_START]
        s, sp = metrics.summary(r, b.PPY, n_trials=5), metrics.summary(pre, b.PPY, n_trials=5)
        rows.append({"variant": label, "CAGR": s["CAGR"], "Vol": s["Vol"], "Sharpe": s["Sharpe"],
                     "Sharpe_pre_holdout": sp["Sharpe"], "DSR_pre": sp["DSR"], "MaxDD": s["MaxDD"],
                     "Holdout_return": (1 + ho).prod() - 1, "stops": n_stops, "time_flat": flat,
                     **{str(y): x for y, x in metrics.by_year(r).items()}})
    tbl = pd.DataFrame(rows).set_index("variant")
    pd.set_option("display.width", 280)
    print(f"Trading from {start:%Y-%m-%d}")
    print(tbl.to_string(float_format=lambda x: f"{x:+.2f}" if abs(x) < 10 else f"{x:.0f}"))
    tbl.to_csv(OUT / "h004d_fx_carry_stop.csv", float_format="%.4f")

    mask, stops, net = detail["stop 5%, cooldown 10 [DECIDING]"]
    print("\nStops (deciding variant): date, shadow return while flat, days flat")
    ev = []
    for t in stops:
        after = mask[t:]
        back = after[after.index > t]
        re = back[back == 1].index[0] if (back == 1).any() else None
        seg = shadow[t:re].iloc[1:] if re is not None else shadow[t:].iloc[1:]
        ev.append({"stop": t.strftime("%Y-%m-%d"), "reentry": re.strftime("%Y-%m-%d") if re is not None else "still flat",
                   "shadow_while_flat": (1 + seg).prod() - 1, "days_flat": len(seg)})
    ev = pd.DataFrame(ev)
    print(ev.to_string(index=False, float_format=lambda x: f"{x:+.2%}"))
    ev.to_csv(OUT / "h004d_stops.csv", index=False, float_format="%.4f")
    lost = ev.shadow_while_flat.clip(lower=0).sum(); avoided = -ev.shadow_while_flat.clip(upper=0).sum()
    print(f"Sum of shadow returns while flat: avoided losses {avoided:.1%}, missed gains {lost:.1%}")
    cov = mask["2020-02-20":"2020-04-10"]
    print(f"COVID: flat {(cov == 0).mean():.0%} of 2020-02-20..04-10; "
          f"tariff: flat {(mask['2025-04-01':'2025-04-30'] == 0).mean():.0%} of April 2025")

    d = tbl.loc["stop 5%, cooldown 10 [DECIDING]"]
    ok = {"Sharpe_pre>=0.4": d.Sharpe_pre_holdout >= 0.4, "MaxDD>=-15%": d.MaxDD >= -0.15,
          "holdout>=0": d.Holdout_return >= 0}
    print(f"\nPre-registered bar: Sharpe pre-holdout {d.Sharpe_pre_holdout:+.2f}, MaxDD {d.MaxDD:+.1%}, "
          f"holdout {d.Holdout_return:+.1%} -> {'PASS' if all(ok.values()) else 'FAIL ' + str([k for k, v in ok.items() if not v])}")


if __name__ == "__main__":
    main()
