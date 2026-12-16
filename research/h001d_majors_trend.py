"""H001d: long-only crypto trend on the point-in-time top-N majors. Pre-registered in HYPOTHESES.md.

    python research/h001d_majors_trend.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from qlab import backtest, costs, metrics, universe  # noqa: E402
from qlab.config import DATA_DIR  # noqa: E402
from qlab.data import store  # noqa: E402
from qlab.strategies import trend  # noqa: E402

COST = costs.BINANCE_PERP_TAKER.one_way_bps
HOLDOUT = "2025-07-01"
OUT = Path(__file__).parent / "results"


def load():
    d1 = DATA_DIR / "crypto" / "um" / "1d"
    frames = {f.stem: pd.read_parquet(f) for f in sorted(d1.glob("*.parquet"))}
    px = pd.DataFrame({s: f.close for s, f in frames.items()}).sort_index()
    qv = pd.DataFrame({s: f.quote_volume for s, f in frames.items()}).reindex(px.index)
    return px, qv


def run(px, qv, n, fund_cache):
    member = universe.top_n_by_volume(qv, n=n)
    ever = list(member.columns[member.any()])
    missing = [s for s in ever if s not in fund_cache]
    if missing:
        f = store.funding_panel(missing, px.index)
        for s in missing:
            fund_cache[s] = f[s] if s in f else pd.Series(0.0, index=px.index)
    fund = pd.DataFrame({s: fund_cache[s] for s in ever}).fillna(0.0)
    w = trend.crypto_trend(px[ever], long_only=True, universe=member[ever])
    res = backtest.run(w, px[ever].pct_change(fill_method=None), COST, carry=fund, buffer=0.005)
    return res, member[ever], w


def stats(r, n_trials=1):
    s = metrics.summary(r, 365, n_trials=n_trials)
    return {k: s[k] for k in ("CAGR", "Vol", "Sharpe", "MaxDD", "DSR")}


def main():
    OUT.mkdir(exist_ok=True)
    px, qv = load()
    cache = {}
    fund_btc = store.funding_panel(["BTCUSDT"], px.index)["BTCUSDT"].fillna(0.0)
    btc = backtest.run(pd.DataFrame(1.0, index=px.index, columns=["BTCUSDT"]),
                       px[["BTCUSDT"]].pct_change(fill_method=None), COST, carry=fund_btc.to_frame())

    results = {n: run(px, qv, n, cache) for n in (3, 5, 8)}
    res5, mem5, w5 = results[5]
    start = w5.abs().sum(axis=1).gt(0).idxmax()
    end_is = pd.Timestamp(HOLDOUT, tz=px.index.tz) - pd.Timedelta("1s")
    print(f"First trade {start:%Y-%m-%d}; in-sample to {end_is:%Y-%m-%d}")

    rows = []
    for label, r in [("top-5 [DECIDING]", res5.returns), ("top-3", results[3][0].returns),
                     ("top-8", results[8][0].returns), ("BTC buy & hold", btc.returns)]:
        r = r[start:]
        ins, ho = r[:end_is], r[end_is:].iloc[1:]
        rows.append({"variant": label, **{f"IS_{k}": v for k, v in stats(ins, 5).items()},
                     **{f"ALL_{k}": v for k, v in stats(r).items()},
                     "Holdout_return": (1 + ho).prod() - 1, "Holdout_Sharpe": stats(ho)["Sharpe"],
                     **{str(y): v for y, v in metrics.by_year(r).items()}})
    tbl = pd.DataFrame(rows).set_index("variant")
    pd.set_option("display.width", 300)
    print(tbl.drop(columns=["ALL_DSR"]).to_string(float_format=lambda x: f"{x:+.2f}"))
    tbl.to_csv(OUT / "h001d_majors_trend.csv", float_format="%.4f")

    held = res5.weights.shift(1).fillna(0)
    rets = px[held.columns].pct_change(fill_method=None).fillna(0)
    contrib = (held * rets)[start:].sum().sort_values(ascending=False)
    days_member = mem5[start:].sum()
    print("\nTop-5 membership (days) and gross P&L contribution:")
    print("  " + "  ".join(f"{c}:{days_member[c]}d {contrib[c]:+.1%}" for c in contrib.index if days_member[c] > 0))
    print(f"Average gross exposure {held[start:].abs().sum(axis=1).mean():.2f}x; "
          f"time with zero exposure {(held[start:].abs().sum(axis=1) == 0).mean():.0%}")

    t, b = tbl.loc["top-5 [DECIDING]"], tbl.loc["BTC buy & hold"]
    ok = {"IS Sharpe >= 0.80": t.IS_Sharpe >= 0.80, "IS Sharpe > BTC": t.IS_Sharpe > b.IS_Sharpe,
          "IS MaxDD >= -25%": t.IS_MaxDD >= -0.25,
          "top-3/5/8 all > BTC": all(tbl.loc[v, "IS_Sharpe"] > b.IS_Sharpe for v in ("top-3", "top-5 [DECIDING]", "top-8"))}
    print("\nPre-registered bar (in-sample): " + "; ".join(f"{k}: {'ok' if v else 'NO'}" for k, v in ok.items()))
    print(f"  top-5 IS Sharpe {t.IS_Sharpe:.2f} (DSR {t.IS_DSR:.2f}), MaxDD {t.IS_MaxDD:.1%}; BTC IS Sharpe {b.IS_Sharpe:.2f}"
          f" -> {'PASS' if all(ok.values()) else 'FAIL'}")


if __name__ == "__main__":
    main()
