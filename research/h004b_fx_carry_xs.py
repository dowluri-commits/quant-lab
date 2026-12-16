"""H004b: dollar-neutral cross-sectional FX carry. Pre-registered in HYPOTHESES.md.

    python research/h004b_fx_carry_xs.py

12 currencies, common 00:00 UTC daily close. Long the 2 highest-rate currencies, short the 2
lowest, net USD exposure 0, book at 10% vol.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from qlab import costs, metrics  # noqa: E402
from qlab.config import DATA_DIR  # noqa: E402
from qlab.data import fred, store  # noqa: E402

HOLDOUT_START = "2025-07-01"
PPY = 260
OUT = Path(__file__).parent / "results"
# currency -> (pair, True if the pair is XXXUSD i.e. price = USD value of 1 unit)
from qlab.strategies.fx_carry import PAIRS, RATE_CC, backtest, weights  # noqa: E402,F401
MARKUP = 0.005


def load():
    """USD value of each currency at the 00:00 UTC daily close (labelled by close time), and one-way cost bps."""
    vals, cost = {}, {}
    for ccy, (pair, direct) in PAIRS.items():
        f1d = DATA_DIR / "fx" / "1d" / f"{pair}.parquet"
        if f1d.exists():
            d = pd.read_parquet(f1d)
            d = d[d.index.dayofweek < 5]            # Sunday rows are a 2-hour stub
            mid, spr = d.mid_close, (d.spread / d.mid_close)
            mid.index = mid.index + pd.Timedelta("1D")
        else:
            h = store.load_fx(pair, "1h")           # close-time labelled
            mid = h.mid_close.resample("1D", label="right", closed="right").last()
            mid = mid[(mid.index - pd.Timedelta("1D")).dayofweek < 5].dropna()
            hh = h[h.index.hour == 0]
            spr = hh.spread / hh.mid_close
        vals[ccy] = mid if direct else 1.0 / mid
        cost[ccy] = spr.median() * 1e4 / 2 + costs.FX_ECN.one_way_bps
    return pd.DataFrame(vals).sort_index(), pd.Series(cost)


def usable_rates(days):
    return pd.DataFrame({c: fred.usable_daily(fred.short_rate(cc)[0], days) for c, cc in RATE_CC.items()})


def main():
    OUT.mkdir(exist_ok=True)
    vals, cost = load()
    rets = vals.pct_change(fill_method=None)
    rates = usable_rates(vals.index)
    carry = rates[list(PAIRS)].sub(rates["USD"], axis=0)   # % p.a. earned by long ccy vs USD
    print("Daily closes:", "  ".join(f"{c}:{vals[c].notna().sum()}" for c in vals))
    print("One-way cost bps:", cost.round(2).to_dict())

    runs = {}
    for label, k, mk, cm in [("k=2, markup 0.5% [DECIDING]", 2, MARKUP, 1.0), ("k=2, no markup", 2, 0.0, 1.0),
                             ("k=2, markup 1%", 2, 0.01, 1.0), ("k=2, costs x2", 2, MARKUP, 2.0),
                             ("k=3, markup 0.5%", 3, MARKUP, 1.0)]:
        if k not in runs:
            runs[k] = weights(rates, rets, k)
        net, held, price, cpnl = backtest(runs[k], rets, carry, cost, mk, cm)
        runs[(label,)] = (net, held, price, cpnl)

    net0, held0, price0, carry0 = runs[("k=2, markup 0.5% [DECIDING]",)]
    start = held0.abs().sum(axis=1).gt(0).idxmax()
    rows = []
    for key, v in runs.items():
        if not isinstance(key, tuple):
            continue
        r = v[0][start:]
        pre, ho = r[r.index < HOLDOUT_START], r[r.index >= HOLDOUT_START]
        s, sp = metrics.summary(r, PPY, n_trials=3), metrics.summary(pre, PPY, n_trials=3)
        rows.append({"variant": key[0], "CAGR": s["CAGR"], "Vol": s["Vol"], "Sharpe": s["Sharpe"],
                     "Sharpe_pre_holdout": sp["Sharpe"], "DSR_pre": sp["DSR"], "MaxDD": s["MaxDD"],
                     "Holdout_return": (1 + ho).prod() - 1,
                     **{str(y): x for y, x in metrics.by_year(r).items()}})
    tbl = pd.DataFrame(rows).set_index("variant")
    pd.set_option("display.width", 260)
    print(f"\nTrading from {start:%Y-%m-%d}")
    print(tbl.to_string(float_format=lambda x: f"{x:+.2f}" if abs(x) < 10 else f"{x:.0f}"))
    tbl.to_csv(OUT / "h004b_fx_carry_xs.csv", float_format="%.4f")

    h = held0.shift(1).fillna(0)[start:]
    per = pd.DataFrame({"price": (h * rets.fillna(0))[start:].sum(),
                        "carry": (h * carry.fillna(0) / 100 / PPY)[start:].sum(),
                        "days_long": (h > 0).sum(), "days_short": (h < 0).sum()})
    per["total"] = per.price + per.carry
    print("\nPer currency (gross):\n" + per.sort_values("total").to_string(float_format=lambda x: f"{x:+.3f}"))
    per.to_csv(OUT / "h004b_per_currency.csv", float_format="%.4f")

    print(f"\nGross split: price {price0[start:].sum():+.3f}, carry {carry0[start:].sum():+.3f}")
    usd_basket = -rets[list(PAIRS)].mean(axis=1)[start:].fillna(0)      # long USD vs the 11
    print(f"Net USD exposure (mean |sum of weights|): {h.sum(axis=1).abs().mean():.3f}; "
          f"corr to long-USD basket {net0[start:].corr(usd_basket):+.2f}")
    sys.path.insert(0, str(Path(__file__).parent))
    import h004_fx_carry as h4
    from h003_fx_trend import load as l3
    _, px3, cost3 = l3()
    _, netA, _ = h4.build(px3, cost3, "A", r=h4.rates(px3.index)[0])
    a = netA.copy(); a.index = a.index.normalize() + pd.Timedelta("1D")  # 21:00 close -> next 00:00 label, approx
    j = pd.concat([net0[start:], a], axis=1, join="inner").dropna()
    print(f"corr to H004-A (approx., clocks differ by 3h): {j.iloc[:, 0].corr(j.iloc[:, 1]):+.2f}")
    print("\nHoldings at month ends (last 6): ")
    me = held0[start:].resample("ME").last().tail(6)
    print(me.apply(lambda r: " ".join(f"{c}{v:+.2f}" for c, v in r.items() if v != 0), axis=1).to_string())

    d = tbl.loc["k=2, markup 0.5% [DECIDING]"]
    ok = {"Sharpe_pre>=0.4": d.Sharpe_pre_holdout >= 0.4, "holdout>=0": d.Holdout_return >= 0,
          "MaxDD>=-20%": d.MaxDD >= -0.20}
    print(f"\nPre-registered bar: Sharpe pre-holdout {d.Sharpe_pre_holdout:+.2f}, holdout {d.Holdout_return:+.1%}, "
          f"MaxDD {d.MaxDD:+.1%} -> {'PASS' if all(ok.values()) else 'FAIL ' + str([k for k, v in ok.items() if not v])}")


if __name__ == "__main__":
    main()
