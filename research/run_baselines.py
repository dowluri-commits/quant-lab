"""First-pass baselines for H001 (crypto trend), H002 (funding carry), H003 (FX trend).

    python research/run_baselines.py

Holdout rule: everything from HOLDOUT_START onward is reported separately and
must NOT be used to choose parameters. Parameters here are pre-registered
defaults from the literature, not optimised.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from qlab import backtest, costs, metrics  # noqa: E402
from qlab.config import CRYPTO_UNIVERSE, FX_UNIVERSE  # noqa: E402
from qlab.data import store  # noqa: E402
from qlab.strategies import funding_carry, trend  # noqa: E402

HOLDOUT_START = "2025-07-01"
pd.set_option("display.width", 160)


def report(name: str, res: backtest.Result, ppy: float, n_trials: int = 1) -> dict:
    r = res.returns
    ins, oos = r[r.index < HOLDOUT_START], r[r.index >= HOLDOUT_START]
    s_all = metrics.summary(r, ppy, n_trials)
    s_in = metrics.summary(ins, ppy)
    s_oos = metrics.summary(oos, ppy)
    yrs = s_all["Years"]
    turnover = res.turnover.sum() / yrs
    cost_drag = res.costs.sum() / yrs
    carry = res.carry.sum() / yrs
    print(f"\n=== {name}")
    print("  full    ", metrics.fmt(s_all))
    print("  in-samp ", metrics.fmt({k: s_in[k] for k in ("CAGR", "Sharpe", "MaxDD")}))
    print("  holdout ", metrics.fmt({k: s_oos[k] for k in ("CAGR", "Sharpe", "MaxDD")}))
    print(f"  turnover {turnover:.1f}x/yr   cost drag {cost_drag:.1%}/yr   carry {carry:+.1%}/yr")
    print("  by year ", "  ".join(f"{y}:{v:+.0%}" for y, v in metrics.by_year(r).items()))
    return {"name": name, **s_all, "IS_Sharpe": s_in["Sharpe"], "OOS_Sharpe": s_oos["Sharpe"],
            "Turnover": turnover, "CostDrag": cost_drag, "Carry": carry}


def crypto_trend_tests() -> list[dict]:
    perp = store.crypto_panel(CRYPTO_UNIVERSE, "um", "1h")
    funding_h = store.funding_panel(CRYPTO_UNIVERSE, perp.index)
    px = trend.to_daily(perp)
    rets = px.pct_change(fill_method=None)
    # funding paid over each daily bar = sum of hourly funding in (t-1d, t]
    fund_d = funding_h.rolling("1D").sum().reindex(px.index)
    cost = costs.BINANCE_PERP_TAKER.one_way_bps
    out = []
    bench = backtest.run(pd.DataFrame(1.0, index=px.index, columns=["BTCUSDT"]), rets[["BTCUSDT"]],
                         cost, carry=fund_d[["BTCUSDT"]])
    out.append(report("Benchmark: BTC perp buy & hold", bench, 365))
    for long_only in (False, True):
        w = trend.crypto_trend(px, long_only=long_only)
        res = backtest.run(w, rets, cost, carry=fund_d, buffer=0.005)
        tag = "long-only" if long_only else "long/short"
        out.append(report(f"H001 crypto trend {tag} (16 perps, daily, taker)", res, 365, n_trials=4))
    return out


def funding_carry_tests() -> list[dict]:
    spot = store.crypto_panel(CRYPTO_UNIVERSE, "spot", "1h")
    perp = store.crypto_panel(CRYPTO_UNIVERSE, "um", "1h")
    idx = spot.index.intersection(perp.index)
    spot, perp = spot.loc[idx], perp.loc[idx]
    fund = store.funding_panel(CRYPTO_UNIVERSE, idx)
    pr = funding_carry.pair_returns(spot, perp)
    out = []
    pair_cost_taker = costs.BINANCE_SPOT_TAKER.one_way_bps + costs.BINANCE_PERP_TAKER.one_way_bps
    pair_cost_maker = 7.5 + costs.BINANCE_PERP_MAKER.one_way_bps  # BNB-discounted spot + maker perp
    for enter, exit_ in ((0.15, 0.0), (0.25, 0.05)):
        w = funding_carry.carry_weights(fund, enter=enter, exit=exit_)
        for label, c in (("taker", pair_cost_taker), ("maker", pair_cost_maker)):
            res = backtest.run(w, pr, c, carry=-fund)  # pair is short perp: receives funding
            out.append(report(f"H002 funding carry enter>{enter:.0%} exit<{exit_:.0%} ({label})",
                              res, 365 * 24, n_trials=4))
    return out


def fx_trend_tests() -> list[dict]:
    syms = [s for s in FX_UNIVERSE if (store.DATA_DIR / "fx" / "1h" / f"{s}.parquet").exists()]
    if not syms:
        print("\n(no FX data yet: skipped H003)")
        return []
    bars = {s: store.load_fx(s, "1h") for s in syms}
    # Daily close at 21:00 UTC (~NY 5pm rollover region; avoids the illiquid rollover hour itself).
    # Last hourly mid in (D-1 21:00, D 21:00] UTC (exact-21:00 sampling dropped gold days; see H003 note).
    px = pd.DataFrame({s: b.mid_close for s, b in bars.items()})
    px = px.resample("1D", label="right", closed="right", offset="21h").last()
    px = px[px.index.dayofweek < 5]
    rets = px.pct_change(fill_method=None)
    # cost = half the median spread at that hour + broker commission/slippage
    half_spread = {s: (b.spread / b.mid_close)[b.index.hour == 21].median() * 1e4 / 2 for s, b in bars.items()}
    cost = pd.Series({s: half_spread[s] + costs.FX_ECN.one_way_bps for s in syms})
    print("\nFX one-way cost (bps):", cost.round(2).to_dict())
    w = trend.vol_target_weights(px, trend.tsmom_signal(px, (10, 20, 40, 80, 160)),
                                 target_vol=0.10, ppy=260, max_gross=4.0, min_history=170)
    res = backtest.run(w, rets, cost, buffer=0.005)
    return [report(f"H003 FX/gold trend ({len(syms)} instruments, daily, swap NOT modelled)", res, 260, n_trials=2)]


if __name__ == "__main__":
    rows = crypto_trend_tests() + funding_carry_tests() + fx_trend_tests()
    tbl = pd.DataFrame(rows).set_index("name")
    out = Path(__file__).parent / "results"
    out.mkdir(exist_ok=True)
    tbl.to_csv(out / "baselines.csv", float_format="%.4f")
    print("\nSaved research/results/baselines.csv")
