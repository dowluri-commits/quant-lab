"""H003: FX + gold time-series trend (daily, vol-targeted). Pre-registered in HYPOTHESES.md.

    python research/h003_fx_trend.py

Uses whatever FX instruments have data in data/fx/1h (7 of 8 at the time of the first run).
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from qlab import backtest, costs, metrics  # noqa: E402
from qlab.config import DATA_DIR, FX_UNIVERSE  # noqa: E402
from qlab.data import store  # noqa: E402
from qlab.strategies import trend  # noqa: E402

HOLDOUT_START = "2025-07-01"
PPY = 260
OUT = Path(__file__).parent / "results"


def load():
    syms = [s for s in FX_UNIVERSE if (DATA_DIR / "fx" / "1h" / f"{s}.parquet").exists()]
    bars = {s: store.load_fx(s, "1h") for s in syms}
    mid = pd.DataFrame({s: b.mid_close for s, b in bars.items()})
    # Daily close = last hourly mid in (D-1 21:00, D 21:00] UTC. Taking only the exact 21:00 bar
    # dropped ~75 gold days (gold pauses trading around that hour) and lost those days' moves.
    px = mid.resample("1D", label="right", closed="right", offset="21h").last()
    px = px[px.index.dayofweek < 5]
    half_spread = {s: (b.spread / b.mid_close)[b.index.hour == 21].median() * 1e4 / 2 for s, b in bars.items()}
    cost = pd.Series({s: half_spread[s] + costs.FX_ECN.one_way_bps for s in syms})
    return syms, px, cost


def run(px, cost, cost_mult=1.0):
    w = trend.vol_target_weights(px, trend.tsmom_signal(px, (10, 20, 40, 80, 160)),
                                 target_vol=0.10, ppy=PPY, max_gross=4.0, min_history=170)
    return backtest.run(w, px.pct_change(fill_method=None), cost * cost_mult, buffer=0.005)


def with_swap(res, swap_annual):
    held_gross = res.weights.shift(1).fillna(0).abs().sum(axis=1)
    return res.returns - held_gross * swap_annual / PPY


def main():
    OUT.mkdir(exist_ok=True)
    syms, px, cost = load()
    print(f"Instruments ({len(syms)}): {' '.join(syms)}")
    print("Data coverage (daily 21:00 UTC bars):",
          "  ".join(f"{s}:{px[s].notna().sum()}" for s in syms))
    print("One-way cost bps:", cost.round(2).to_dict())

    res = run(px, cost)
    start = res.weights.abs().sum(axis=1).gt(0).idxmax()
    gross_exp = res.weights.shift(1).fillna(0).abs().sum(axis=1)[start:].mean()
    print(f"\nTrading from {start:%Y-%m-%d}; average gross exposure {gross_exp:.2f}x; "
          f"turnover {res.turnover[start:].sum() / (len(res.returns[start:]) / PPY):.1f}x/yr")

    rows = []
    for label, r in [("swap 0% (gross)", with_swap(res, 0.0)), ("swap 0.5%/yr", with_swap(res, 0.005)),
                     ("swap 1%/yr  [DECIDING]", with_swap(res, 0.01)), ("swap 2%/yr", with_swap(res, 0.02)),
                     ("costs x2, swap 1%/yr", with_swap(run(px, cost, 2.0), 0.01))]:
        r = r[start:]
        s = metrics.summary(r, PPY)
        ho = r[r.index >= HOLDOUT_START]
        rows.append({"variant": label, "CAGR": s["CAGR"], "Vol": s["Vol"], "Sharpe": s["Sharpe"],
                     "MaxDD": s["MaxDD"], "PSR": s["DSR"], "Holdout_return": (1 + ho).prod() - 1,
                     **{str(y): v for y, v in metrics.by_year(r).items()}})
    tbl = pd.DataFrame(rows).set_index("variant")
    pd.set_option("display.width", 220)
    print("\n" + tbl.to_string(float_format=lambda x: f"{x:+.2f}" if abs(x) < 10 else f"{x:.0f}"))
    tbl.to_csv(OUT / "h003_fx_trend.csv", float_format="%.4f")

    held = res.weights.shift(1).fillna(0)
    contrib = (held * px.pct_change(fill_method=None).fillna(0))[start:].sum().sort_values()
    solo = {}
    for s in syms:
        r1 = run(px[[s]], cost[[s]])
        st = r1.weights.abs().sum(axis=1).gt(0).idxmax()
        solo[s] = metrics.summary(with_swap(r1, 0.01)[st:], PPY)["Sharpe"]
    per = pd.DataFrame({"gross_contribution": contrib, "solo_sharpe_after_1pct_swap": pd.Series(solo)})
    print("\nPer instrument:")
    print(per.to_string(float_format=lambda x: f"{x:+.3f}"))
    per.to_csv(OUT / "h003_per_instrument.csv", float_format="%.4f")

    d = tbl.loc["swap 1%/yr  [DECIDING]"]
    ok = d.Sharpe >= 0.3 and d.Holdout_return >= 0
    print(f"\nPre-registered bar (Sharpe >= 0.3 after 1% swap AND holdout >= 0): "
          f"Sharpe {d.Sharpe:.2f}, holdout {d.Holdout_return:+.1%} -> {'PASS' if ok else 'FAIL'}")


if __name__ == "__main__":
    main()
