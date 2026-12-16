"""H007: precious-metals trend on metals unseen by H003 (silver, platinum, palladium).

    python research/h007_metals_trend.py

Same machinery and parameters as H003 (research/h003_fx_trend.py). Pre-registered in HYPOTHESES.md.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from qlab import costs, metrics  # noqa: E402
from qlab.config import DATA_DIR, METALS  # noqa: E402

from h003_fx_trend import HOLDOUT_START, PPY, run, with_swap  # noqa: E402

OUT = Path(__file__).parent / "results"
JUMP = 0.15


def load():
    """Daily bars on UTC days (Mon-Fri), labelled by close time (day start + 1 day)."""
    d1 = DATA_DIR / "fx" / "1d"
    syms = [s for s in METALS if (d1 / f"{s}.parquet").exists()]
    days = {s: pd.read_parquet(d1 / f"{s}.parquet") for s in syms}
    days = {s: d[d.index.dayofweek < 5] for s, d in days.items()}  # Sunday rows are a 2-hour stub session
    px = pd.DataFrame({s: d.mid_close for s, d in days.items()}).sort_index()
    px.index = px.index + pd.Timedelta("1D")
    half_spread = {s: (d.spread / d.mid_close).median() * 1e4 / 2 for s, d in days.items()}
    cost = pd.Series({s: half_spread[s] + costs.FX_ECN.one_way_bps for s in syms})
    return syms, px, cost


def main():
    OUT.mkdir(exist_ok=True)
    syms, px, cost = load()
    missing = [s for s in METALS if s not in syms]
    print(f"Metals with data: {' '.join(syms)}" + (f"   MISSING: {' '.join(missing)}" if missing else ""))
    print("Daily bars:", "  ".join(f"{s}:{px[s].notna().sum()} from {px[s].first_valid_index():%Y-%m-%d}" for s in syms))
    print("One-way cost bps:", cost.round(2).to_dict())

    r = px.pct_change(fill_method=None)
    jumps = r.stack().dropna()
    jumps = jumps[jumps.abs() > JUMP]  # pandas 3 stack() keeps NaN, so filter after stacking
    print(f"\nData check: daily moves > {JUMP:.0%}:",
          "none" if jumps.empty else "  ".join(f"{c} {t:%Y-%m-%d} {v:+.1%}" for (t, c), v in jumps.items()))
    print("Buy & hold by year (%):")
    print((r.groupby(r.index.year).apply(lambda x: (1 + x.fillna(0)).prod() - 1) * 100).round(1).T.to_string())

    res = run(px, cost)
    start = res.weights.abs().sum(axis=1).gt(0).idxmax()
    rows = []
    for label, rr in [("swap 0%", with_swap(res, 0.0)), ("swap 1%/yr [DECIDING]", with_swap(res, 0.01)),
                      ("swap 2%/yr", with_swap(res, 0.02)), ("costs x2, swap 1%", with_swap(run(px, cost, 2.0), 0.01))]:
        rr = rr[start:]
        s = metrics.summary(rr, PPY)
        ho = rr[rr.index >= HOLDOUT_START]
        rows.append({"variant": label, "CAGR": s["CAGR"], "Vol": s["Vol"], "Sharpe": s["Sharpe"], "MaxDD": s["MaxDD"],
                     "PSR": s["DSR"], "Holdout_return": (1 + ho).prod() - 1,
                     **{str(y): v for y, v in metrics.by_year(rr).items()}})
    tbl = pd.DataFrame(rows).set_index("variant")
    pd.set_option("display.width", 220)
    print(f"\nBasket (trading from {start:%Y-%m-%d}):")
    print(tbl.to_string(float_format=lambda x: f"{x:+.3f}"))
    tbl.to_csv(OUT / "h007_metals_trend.csv", float_format="%.4f")

    solo = {}
    for s in syms:
        r1 = run(px[[s]], cost[[s]])
        st = r1.weights.abs().sum(axis=1).gt(0).idxmax()
        ss = metrics.summary(with_swap(r1, 0.01)[st:], PPY)
        solo[s] = {"Sharpe": ss["Sharpe"], "CAGR": ss["CAGR"], "MaxDD": ss["MaxDD"]}
    solo = pd.DataFrame(solo).T
    print("\nEach metal on its own (1% swap):")
    print(solo.to_string(float_format=lambda x: f"{x:+.3f}"))
    solo.to_csv(OUT / "h007_per_metal.csv", float_format="%.4f")

    d = tbl.loc["swap 1%/yr [DECIDING]"]
    n_pos = int((solo.Sharpe > 0).sum())
    ok = d.Sharpe >= 0.3 and n_pos >= 2 and len(syms) == 3
    print(f"\nPre-registered bar: basket Sharpe >= 0.3 after 1% swap ({d.Sharpe:.2f}) AND >= 2 of 3 metals "
          f"positive alone ({n_pos}/{len(syms)}) -> {'PASS' if ok else 'FAIL'}")


if __name__ == "__main__":
    main()
