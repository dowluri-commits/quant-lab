"""H001-R: robustness checks for H001 long-only trend. Pre-registered in HYPOTHESES.md.

    python research/h001_robustness.py            # R1-R6 (fixed 16-coin universe)
    python research/h001_robustness.py --pit      # + R7 point-in-time universe (needs 1d all-symbol data)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from qlab import backtest, costs, metrics, universe  # noqa: E402
from qlab.config import CRYPTO_UNIVERSE, DATA_DIR  # noqa: E402
from qlab.data import binance_vision, store  # noqa: E402
from qlab.strategies import trend  # noqa: E402

BASE_LB = (10, 20, 40, 80, 160)
COST = costs.BINANCE_PERP_TAKER.one_way_bps
BAR = 0.80
OUT = Path(__file__).parent / "results"


def sharpe(r):
    return metrics.summary(r, 365)["Sharpe"]


def load(hour=0):
    perp = store.crypto_panel(CRYPTO_UNIVERSE, "um", "1h")
    fund_h = store.funding_panel(CRYPTO_UNIVERSE, perp.index)
    px = perp[perp.index.hour == hour]
    return px, px.pct_change(fill_method=None), fund_h.rolling("1D").sum().reindex(px.index)


def bt(px, rets, fund, cost=COST, **kw):
    w = trend.crypto_trend(px, long_only=True, **kw)
    return backtest.run(w, rets, cost, carry=fund, buffer=0.005)


def check(rows, check_id, variant, res_or_sharpe, passed=None, **extra):
    s = res_or_sharpe if isinstance(res_or_sharpe, float) else sharpe(res_or_sharpe.returns)
    rows.append({"check": check_id, "variant": variant, "Sharpe": s,
                 "pass": (s >= BAR) if passed is None else passed, **extra})


def r1_to_r6(rows):
    px, rets, fund = load()
    base = bt(px, rets, fund)
    check(rows, "R0", "base case", base, passed=True)

    for m in (1.5, 2.0):
        res = bt(px, rets, fund, cost=COST * m)
        check(rows, "R1", f"costs x{m}", res, passed=None if m == 1.5 else True)

    for m in (0.8, 1.2):
        lb = tuple(max(2, round(L * m)) for L in BASE_LB)
        check(rows, "R2", f"lookbacks x{m} {lb}", bt(px, rets, fund, lookbacks=lb))
    for drop in BASE_LB:
        lb = tuple(L for L in BASE_LB if L != drop)
        check(rows, "R2", f"drop {drop}d", bt(px, rets, fund, lookbacks=lb))

    for h in (0, 6, 12, 18):
        check(rows, "R3", f"rebalance {h:02d}:00 UTC", bt(*load(h)))

    for span in (15, 30, 60):
        check(rows, "R4", f"vol span {span}d", bt(px, rets, fund, vol_span=span))
    for tv in (0.20, 0.30, 0.40):
        check(rows, "R4", f"target vol {tv:.0%}", bt(px, rets, fund, target_vol=tv))

    rng = np.random.default_rng(42)
    subs = [sharpe(bt(px[c], rets[c], fund[c]).returns)
            for c in (list(rng.choice(CRYPTO_UNIVERSE, 8, replace=False)) for _ in range(200))]
    subs = np.array(subs)
    check(rows, "R5", "200 random 8-coin subsets: median", float(np.median(subs)),
          passed=bool(np.median(subs) >= BAR and (subs > 0.5).mean() >= 0.8),
          share_above_0_5=float((subs > 0.5).mean()), p10=float(np.percentile(subs, 10)))

    # Compare on the SAME window: trend cannot trade a coin's first `min_history` days, so
    # buy & hold over the full listing history would get credit for periods trend never sees.
    # (The first run of this check used mismatched windows; both versions are reported.)
    wins = []
    for c in CRYPTO_UNIVERSE:
        tr = bt(px[[c]], rets[[c]], fund[[c]])
        bh = backtest.run(pd.DataFrame(1.0, index=px.index, columns=[c]).where(px[[c]].notna(), 0.0),
                          rets[[c]], COST, carry=fund[[c]])
        live = tr.weights[c].ne(0).idxmax()           # first day trend is allowed to hold c
        window = (px.index > live) & px[c].notna().to_numpy()
        wins.append({"coin": c,
                     "trend_sharpe": sharpe(tr.returns[window]),
                     "buyhold_same_window": sharpe(bh.returns[window]),
                     "buyhold_full_listing": sharpe(bh.returns[px[c].notna()]),
                     "trend_maxdd": metrics.summary(tr.returns[window], 365)["MaxDD"],
                     "buyhold_maxdd": metrics.summary(bh.returns[window], 365)["MaxDD"]})
    wins = pd.DataFrame(wins).set_index("coin")
    wins["trend_wins"] = wins.trend_sharpe > wins.buyhold_same_window
    wins.to_csv(OUT / "h001r_per_coin.csv", float_format="%.3f")
    print(wins.to_string(float_format=lambda x: f"{x:.2f}"))
    share = wins.trend_wins.mean()
    mismatched = (wins.trend_sharpe > wins.buyhold_full_listing).sum()
    check(rows, "R6", f"trend beats buy&hold on {wins.trend_wins.sum()}/{len(wins)} coins (same window; "
          f"{mismatched}/{len(wins)} with the original mismatched window)", float(share),
          passed=bool(share >= 2 / 3))
    return base


def r7(rows):
    d1 = DATA_DIR / "crypto" / "um" / "1d"
    files = sorted(d1.glob("*.parquet"))
    if not files:
        print("R7 skipped: run binance_vision.update_daily_universe() first")
        return
    frames = {f.stem: pd.read_parquet(f) for f in files}
    px = pd.DataFrame({s: f.close for s, f in frames.items()}).sort_index()
    qv = pd.DataFrame({s: f.quote_volume for s, f in frames.items()}).reindex(px.index)
    member = universe.top_n_by_volume(qv, n=16)
    ever = member.columns[member.any()]
    print(f"R7: {len(files)} symbols loaded, {len(ever)} ever in the monthly top-16:")
    print("   ", " ".join(sorted(ever)))

    fund_dir = DATA_DIR / "crypto" / "funding"
    for s in ever:
        if not (fund_dir / f"{s}.parquet").exists():
            f = binance_vision.download_funding(s)
            if not f.empty:
                f.to_parquet(fund_dir / f"{s}.parquet")
    have = [s for s in ever if (fund_dir / f"{s}.parquet").exists()]
    fund = store.funding_panel(have, px.index - pd.Timedelta("1D"))  # daily bar (t-1d, t]
    fund.index = px.index
    fund = fund.reindex(columns=px.columns).fillna(0.0)

    px_u, fund_u, mem_u = px[ever], fund[ever], member[ever]
    rets = px_u.pct_change(fill_method=None)
    w = trend.crypto_trend(px_u, long_only=True, universe=mem_u)
    res = backtest.run(w, rets, COST, carry=fund_u, buffer=0.005)
    btc = backtest.run(pd.DataFrame(1.0, index=px.index, columns=["BTCUSDT"]),
                       px[["BTCUSDT"]].pct_change(fill_method=None), COST, carry=fund[["BTCUSDT"]])
    start = w.abs().sum(axis=1).gt(0).idxmax()
    s = metrics.summary(res.returns[start:], 365, n_trials=4)
    b = metrics.summary(btc.returns[start:], 365)
    ok = s["Sharpe"] >= BAR and s["MaxDD"] >= -0.25 and s["Sharpe"] > b["Sharpe"]
    check(rows, "R7", "point-in-time top-16 (dead coins incl.)", float(s["Sharpe"]), passed=bool(ok),
          MaxDD=s["MaxDD"], CAGR=s["CAGR"], DSR=s["DSR"], BTC_Sharpe=b["Sharpe"])
    print("R7 by year:", "  ".join(f"{y}:{v:+.0%}" for y, v in metrics.by_year(res.returns[start:]).items()))
    dead = [c for c in ever if px[c].last_valid_index() < px.index[-1] - pd.Timedelta("30D")]
    held = res.weights.shift(1).fillna(0)
    pnl = (held * rets.fillna(0)).sum()
    print("R7 coins that later died/delisted, and their gross P&L contribution:")
    print("   ", "  ".join(f"{c}:{pnl[c]:+.1%}" for c in dead) or "none")
    mem_u.to_parquet(OUT / "h001r_pit_membership.parquet")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pit", action="store_true")
    a = ap.parse_args()
    OUT.mkdir(exist_ok=True)
    rows = []
    r1_to_r6(rows)
    if a.pit:
        r7(rows)
    tbl = pd.DataFrame(rows)
    pd.set_option("display.width", 200)
    print(tbl.to_string(index=False, float_format=lambda x: f"{x:.2f}"))
    tbl.to_csv(OUT / "h001r_checks.csv", index=False, float_format="%.4f")
    print("\nALL PASS" if tbl["pass"].all() else "\nFAILED: " + ", ".join(tbl.loc[~tbl["pass"], "variant"]))


if __name__ == "__main__":
    main()
