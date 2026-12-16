"""H002-R: funding carry on the point-in-time universe. Pre-registered in HYPOTHESES.md.

    python research/h002_pit.py

Daily resolution: pair return = spot ret - perp ret over (t-1d, t]; funding paid in that window
is received by the short-perp leg. Signal = trailing 3-day realised funding, annualised.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from qlab import backtest, costs, metrics, universe  # noqa: E402
from qlab.config import CRYPTO_UNIVERSE, DATA_DIR  # noqa: E402
from qlab.data import binance_vision, store  # noqa: E402
from qlab.strategies import funding_carry  # noqa: E402

HOLDOUT_START = "2025-07-01"
OUT = Path(__file__).parent / "results"
TAKER = costs.BINANCE_SPOT_TAKER.one_way_bps + costs.BINANCE_PERP_TAKER.one_way_bps
MAKER = 7.5 + costs.BINANCE_PERP_MAKER.one_way_bps


def panel(market: str, field: str = "close") -> pd.DataFrame:
    d = DATA_DIR / "crypto" / market / "1d"
    return pd.DataFrame({f.stem: pd.read_parquet(f)[field] for f in sorted(d.glob("*.parquet"))}).sort_index()


def daily_funding(symbols, index) -> pd.DataFrame:
    fdir = DATA_DIR / "crypto" / "funding"
    for s in symbols:
        if not (fdir / f"{s}.parquet").exists():
            f = binance_vision.download_funding(s)
            if not f.empty:
                f.to_parquet(fdir / f"{s}.parquet")
    have = [s for s in symbols if (fdir / f"{s}.parquet").exists()]
    return store.funding_panel(have, index).reindex(columns=symbols).fillna(0.0)


def carry(spot, perp, fund, eligible, cost, enter=0.15, exit_=0.0, window=3, n_slots=16):
    pr = spot.pct_change(fill_method=None) - perp.pct_change(fill_method=None)
    sig = (fund.rolling(window, min_periods=window).sum() * 365 / window).where(eligible)
    on = funding_carry.hysteresis(sig, enter, exit_)
    w = on * 0.75 / n_slots
    return backtest.run(w, pr, cost, carry=-fund), pr


def summarise(name, res, pr, rows, dead=()):
    r = res.returns
    start = res.weights.abs().sum(axis=1).gt(0).idxmax()
    r = r[start:]
    s = metrics.summary(r, 365, n_trials=4)
    ho = r[r.index >= HOLDOUT_START]
    held = res.weights.shift(1).fillna(0)
    coin_pnl = (held * pr.fillna(0)).sum() + (held * fund_global.reindex(held.index).fillna(0)).sum()
    top = coin_pnl.sort_values(ascending=False)
    top_share = top.iloc[0] / top[top > 0].sum() if (top > 0).any() else np.nan
    worst_day = float((held * pr.fillna(0)).min().min())  # basis move only, before funding
    row = {"strategy": name, "CAGR": s["CAGR"], "Vol": s["Vol"], "Sharpe": s["Sharpe"], "MaxDD": s["MaxDD"],
           "DSR": s["DSR"], "Holdout_return": (1 + ho).prod() - 1,
           "Invested_days": res.weights.abs().sum(axis=1)[start:].gt(0).mean(),
           "Top_coin": top.index[0], "Top_coin_share": top_share,
           "Worst_pair_day_pct_equity": worst_day,
           "Dead_coin_pnl": coin_pnl.reindex(list(dead)).sum(),
           "Cost_drag_yr": res.costs[start:].sum() / s["Years"], "Carry_yr": res.carry[start:].sum() / s["Years"]}
    rows.append(row)
    print(f"\n=== {name}")
    print("  ", metrics.fmt({k: s[k] for k in ("CAGR", "Vol", "Sharpe", "MaxDD", "DSR")}),
          f"  holdout {row['Holdout_return']:+.1%}  invested {row['Invested_days']:.0%} of days")
    print("   by year:", "  ".join(f"{y}:{v:+.1%}" for y, v in metrics.by_year(r).items()))
    print("   top coins:", "  ".join(f"{c}:{v:+.1%}" for c, v in top.head(6).items()),
          f"  (top share {top_share:.0%})")
    print(f"   worst single pair-day: {worst_day:+.2%} of equity;  dead-coin P&L {row['Dead_coin_pnl']:+.1%}")
    if len(dead):
        dp = coin_pnl.reindex(list(dead)).dropna()
        print("   dead coins:", "  ".join(f"{c}:{v:+.2%}" for c, v in dp[dp.abs() > 1e-4].sort_values().items()))
    wd = (held * pr.fillna(0)).stack().nsmallest(3)
    print("   worst pair-days:", "  ".join(f"{c} {t:%Y-%m-%d} {v:+.2%}" for (t, c), v in wd.items()))
    return coin_pnl


fund_global = None


def main():
    global fund_global
    OUT.mkdir(exist_ok=True)
    perp_px = panel("um")
    spot_px = panel("spot")
    qv = panel("um", "quote_volume").reindex(perp_px.index)
    rows = []

    # 1) Validation: daily resolution on the fixed 16 vs the hourly baseline (Sharpe 2.85, CAGR 6.8%).
    syms = CRYPTO_UNIVERSE
    fund = daily_funding(syms, perp_px.index)
    fund_global = fund
    elig = spot_px[syms].reindex(perp_px.index).notna() & perp_px[syms].notna()
    res, pr = carry(spot_px[syms].reindex(perp_px.index), perp_px[syms], fund, elig, TAKER)
    summarise("VALIDATION fixed-16 daily (taker)", res, pr, rows)
    s = rows[-1]
    ok = abs(s["Sharpe"] / 2.85 - 1) <= 0.25 and abs(s["CAGR"] - 0.068) <= 0.02
    print(f"   validation vs hourly (Sharpe 2.85, CAGR 6.8%): {'PASS' if ok else 'FAIL'}")

    # 2) Point-in-time universe.
    member = universe.top_n_by_volume(qv, n=16)
    ever = list(member.columns[member.any()])
    have_spot = [c for c in ever if c in spot_px.columns]
    print(f"\nPIT: {len(ever)} coins ever in top-16; {len(have_spot)} hedgeable with Binance spot")
    spot = spot_px.reindex(index=perp_px.index, columns=ever)
    fund = daily_funding(ever, perp_px.index)
    fund_global = fund
    # Per-day sanity: only hedge when spot and perp are the same instrument (prices within 10%).
    # A whole-coin exclusion would drop e.g. FTT during its 2022 collapse (ratio ~1.0 then,
    # diverging only after 2023), which is exactly the case this test exists for.
    ratio = spot / perp_px[ever]
    same = (ratio - 1).abs() < 0.10
    off = (~same & spot.notna() & member[ever]).sum()
    print("   member-days blocked by spot/perp mismatch:", off[off > 0].to_dict() or "none")
    elig = member[ever] & same & perp_px[ever].notna()
    print(f"   avg hedgeable members per day: {elig.sum(axis=1)[elig.any(axis=1)].mean():.1f} of 16")
    dead = [c for c in ever if perp_px[c].last_valid_index() < perp_px.index[-1] - pd.Timedelta("30D")]
    out = {}
    for label, c in (("taker", TAKER), ("maker", MAKER)):
        res, pr = carry(spot, perp_px[ever], fund, elig, c)
        out[label] = summarise(f"H002-R PIT top-16 ({label})", res, pr, rows, dead)

    tbl = pd.DataFrame(rows).set_index("strategy")
    tbl.to_csv(OUT / "h002r_pit.csv", float_format="%.4f")
    out["taker"].sort_values().to_csv(OUT / "h002r_coin_pnl.csv", float_format="%.5f")

    t = tbl.loc["H002-R PIT top-16 (taker)"]
    checks = {"Sharpe >= 1.5": t.Sharpe >= 1.5, "MaxDD >= -10%": t.MaxDD >= -0.10,
              "CAGR >= 4%": t.CAGR >= 0.04, "holdout >= 0": t.Holdout_return >= 0,
              "top coin <= 50% of P&L": t.Top_coin_share <= 0.5}
    print("\nPre-registered pass bars (taker):")
    for k, v in checks.items():
        print(f"   {'PASS' if v else 'FAIL'}  {k}")
    print("\nPROMOTE TO PAPER" if all(checks.values()) else "\nNOT PROMOTED")


if __name__ == "__main__":
    main()
