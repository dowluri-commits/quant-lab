"""H001b: crypto trend + market-regime filter. Pre-registered in HYPOTHESES.md.

    python research/h001b_regime.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from qlab import backtest, costs, metrics  # noqa: E402
from qlab.config import CRYPTO_UNIVERSE  # noqa: E402
from qlab.data import store  # noqa: E402
from qlab.strategies import trend  # noqa: E402

HOLDOUT_START = "2025-07-01"
N_TRIALS = 3  # H001 family: L/S, long-only, regime


def load():
    perp = store.crypto_panel(CRYPTO_UNIVERSE, "um", "1h")
    funding_h = store.funding_panel(CRYPTO_UNIVERSE, perp.index)
    px = trend.to_daily(perp)
    return px, px.pct_change(fill_method=None), funding_h.rolling("1D").sum().reindex(px.index)


def run(px, rets, fund, **kw):
    w = trend.crypto_trend(px, **kw)
    return backtest.run(w, rets, costs.BINANCE_PERP_TAKER.one_way_bps, carry=fund, buffer=0.005)


def row(name, res):
    r = res.returns
    s = metrics.summary(r, 365, N_TRIALS)
    ho = metrics.summary(r[r.index >= HOLDOUT_START], 365)
    yrs = metrics.by_year(r)
    return {"strategy": name, "CAGR": s["CAGR"], "Vol": s["Vol"], "Sharpe": s["Sharpe"],
            "MaxDD": s["MaxDD"], "Calmar": s["Calmar"], "DSR": s["DSR"],
            "Holdout_Sharpe": ho["Sharpe"], "Holdout_CAGR": ho["CAGR"],
            "Turnover": res.turnover.sum() / s["Years"],
            **{str(y): v for y, v in yrs.items()}}


def main():
    px, rets, fund = load()
    out = Path(__file__).parent / "results"
    out.mkdir(exist_ok=True)

    base = {"H001 long/short": run(px, rets, fund),
            "H001 long-only": run(px, rets, fund, long_only=True),
            "H001b regime (pre-registered)": run(px, rets, fund, regime={})}
    tbl = pd.DataFrame([row(k, v) for k, v in base.items()]).set_index("strategy")
    pd.set_option("display.width", 200)
    print(tbl.to_string(float_format=lambda x: f"{x:.2f}"))
    tbl.to_csv(out / "h001b_main.csv", float_format="%.4f")

    # Time spent in each regime and where the short side made/lost money.
    state = trend.market_regime(px)
    sc = trend.regime_scales(state)
    print(f"\nRegime share of days: bull {(state.bull == 1).mean():.0%}, "
          f"bear+shorts-on {(sc['short'] == 1).mean():.0%}, "
          f"bear+shorts-off {((state.bull == 0) & (sc['short'] == 0)).mean():.0%}")
    reg = base["H001b regime (pre-registered)"]
    held = reg.weights.shift(1).fillna(0)
    long_pnl = (held.clip(lower=0) * rets.fillna(0)).sum(axis=1)
    short_pnl = (held.clip(upper=0) * rets.fillna(0)).sum(axis=1)
    l_s = base["H001 long/short"]
    held0 = l_s.weights.shift(1).fillna(0)
    short0 = (held0.clip(upper=0) * rets.fillna(0)).sum(axis=1)
    attrib = pd.DataFrame({"H001b long leg": long_pnl.groupby(long_pnl.index.year).sum(),
                           "H001b short leg": short_pnl.groupby(short_pnl.index.year).sum(),
                           "H001 short leg": short0.groupby(short0.index.year).sum()})
    print("\nGross P&L by leg and year (sum of daily returns):")
    print(attrib.to_string(float_format=lambda x: f"{x:+.1%}"))
    attrib.to_csv(out / "h001b_leg_attribution.csv", float_format="%.4f")

    # Stability grid: reported, never used for selection.
    grid = pd.DataFrame(index=[150, 200, 250], columns=[0.4, 0.5, 0.6], dtype=float)
    for ma in grid.index:
        for thr in grid.columns:
            res = run(px, rets, fund, regime={"btc_ma": ma, "breadth_thr": thr})
            grid.loc[ma, thr] = metrics.summary(res.returns, 365)["Sharpe"]
    grid.index.name = "BTC MA \\ breadth thr"
    print("\nStability grid (full-sample Sharpe):")
    print(grid.to_string(float_format=lambda x: f"{x:.2f}"))
    grid.to_csv(out / "h001b_grid.csv", float_format="%.4f")

    corr = pd.concat({k: v.returns for k, v in base.items()}, axis=1).corr()
    print("\nReturn correlations:")
    print(corr.to_string(float_format=lambda x: f"{x:.2f}"))


if __name__ == "__main__":
    main()
