"""H002-S: liquidation stress test for the short perp leg of funding carry. Pre-registered.

    python research/h002_stress.py

Daily OHLC is enough: a day's high IS the intraday maximum. Mark-price highs are what
Binance liquidates on; last-price highs (wicks) are the conservative stress case.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import h002_pit as base  # noqa: E402

from qlab import costs, metrics, universe  # noqa: E402
from qlab.config import DATA_DIR  # noqa: E402

MMR = 0.02            # maintenance margin rate (conservative across tiers)
LIQ_FEE = 0.0125      # liquidation clearance fee
REENTRY = costs.BINANCE_PERP_TAKER.one_way_bps / 1e4
HAIRCUT = {"BTCUSDT": 0.95, "ETHUSDT": 0.95}   # portfolio-margin collateral ratio; others 0.80 (assumed)
HAIRCUT_DEFAULT = 0.80
LEVERAGES = (1.0, 1.5, 2.0, 3.0, 5.0)
BASE_NOTIONAL = 0.75  # notional per slot in the H002-R book (= 1 / (1 + 1/3), i.e. 3x)
OUT = Path(__file__).parent / "results"


def build_book():
    perp = base.panel("um")
    spot = base.panel("spot").reindex(index=perp.index)
    qv = base.panel("um", "quote_volume").reindex(perp.index)
    member = universe.top_n_by_volume(qv, n=16)
    ever = list(member.columns[member.any()])
    spot = spot.reindex(columns=ever)
    fund = base.daily_funding(ever, perp.index)
    base.fund_global = fund
    same = (spot / perp[ever] - 1).abs() < 0.10
    elig = member[ever] & same & perp[ever].notna()
    res, pr = base.carry(spot, perp[ever], fund, elig, base.TAKER)
    return res, ever, perp.index


def ohlc(kind: str, cols, index) -> tuple[pd.DataFrame, pd.DataFrame]:
    d = DATA_DIR / "crypto" / ("um_mark" if kind == "mark" else "um") / "1d"
    hi = pd.DataFrame({c: pd.read_parquet(d / f"{c}.parquet").high for c in cols}).reindex(index)
    cl = pd.DataFrame({c: pd.read_parquet(d / f"{c}.parquet").close for c in cols}).reindex(index)
    return hi, cl


def events(held: pd.DataFrame, hi: pd.DataFrame, cl: pd.DataFrame, lev: float, policy: str):
    """Returns per-day cost (fraction of pair notional) and event list."""
    m = 1.0 / lev
    cost = pd.DataFrame(0.0, index=held.index, columns=held.columns)
    ev = []
    H, C, P = hi.to_numpy(), cl.to_numpy(), held.to_numpy()
    for j, c in enumerate(held.columns):
        if policy == "pm":
            h = HAIRCUT.get(c, HAIRCUT_DEFAULT)
            thr = (1 + m) / (1 - h + MMR) - 1   # price-multiple threshold for a hedged book
        else:
            thr = m - MMR
        ref = np.nan
        for i in range(1, len(held)):
            if not P[i, j]:
                ref = np.nan
                continue
            if policy == "topup":
                ref_i = C[i - 1, j]            # margin reset at the prior close
            else:
                if np.isnan(ref):
                    ref = C[i - 1, j]          # position entered at the prior close
                ref_i = ref
            if np.isnan(ref_i) or np.isnan(H[i, j]):
                continue
            exc = H[i, j] / ref_i - 1
            if exc > thr:
                retrace = max(H[i, j] - C[i, j], 0) / ref_i
                cost.iat[i, j] = retrace + MMR + LIQ_FEE + REENTRY
                ev.append((held.index[i], c, exc, cost.iat[i, j]))
                if policy != "topup":
                    ref = C[i, j]      # re-hedged at the close
    return cost, ev


def paper_spec_returns(lev: float = 1.5) -> pd.Series:
    """Daily returns of the paper-trading spec: mark-price liquidations, isolated margin, daily top-up."""
    res, ever, index = build_book()
    held = res.weights.shift(1).fillna(0) > 0
    start = res.weights.abs().sum(axis=1).gt(0).idxmax()
    hi, cl = ohlc("mark", ever, index)
    cost, _ = events(held, hi, cl, lev, "topup")
    scale = (1 / (1 + 1 / lev)) / BASE_NOTIONAL
    w = res.weights.shift(1).fillna(0) * scale
    return (res.returns * scale - (w * cost).sum(axis=1))[start:]


def main():
    OUT.mkdir(exist_ok=True)
    res, ever, index = build_book()
    held = res.weights.shift(1).fillna(0) > 0
    start = res.weights.abs().sum(axis=1).gt(0).idxmax()
    years = (index[-1] - start).days / 365.25
    rows, all_events = [], []
    for kind in ("mark", "last"):
        hi, cl = ohlc(kind, ever, index)
        for policy in ("topup", "notopup", "pm"):
            for lev in LEVERAGES:
                m = 1 / lev
                notional = 1 / (1 + m)
                scale = notional / BASE_NOTIONAL
                cost, ev = events(held, hi, cl, lev, policy)
                w = res.weights.shift(1).fillna(0) * scale      # pair weight held over the day
                liq = (w * cost).sum(axis=1)
                r = (res.returns * scale - liq)[start:]
                s = metrics.summary(r, 365)
                rows.append({"price": kind, "policy": policy, "leverage": lev, "notional_per_slot": notional,
                             "events": len(ev), "events_per_yr": len(ev) / years,
                             "liq_cost_yr": liq[start:].sum() / years,
                             "CAGR": s["CAGR"], "Sharpe": s["Sharpe"], "MaxDD": s["MaxDD"]})
                all_events += [(kind, policy, lev, t, c, e, k) for t, c, e, k in ev]
    tbl = pd.DataFrame(rows)
    tbl.to_csv(OUT / "h002s_stress.csv", index=False, float_format="%.4f")
    evs = pd.DataFrame(all_events, columns=["price", "policy", "leverage", "date", "coin", "excursion", "cost"])
    evs.to_csv(OUT / "h002s_events.csv", index=False, float_format="%.4f")

    pd.set_option("display.width", 200)
    fmt = {"notional_per_slot": "{:.2f}".format, "events_per_yr": "{:.1f}".format,
           "liq_cost_yr": "{:.2%}".format, "CAGR": "{:.2%}".format, "Sharpe": "{:.2f}".format,
           "MaxDD": "{:.2%}".format}
    for (kind, policy), g in tbl.groupby(["price", "policy"], sort=False):
        print(f"\n=== {kind}-price, policy={policy}")
        print(g.drop(columns=["price", "policy"]).to_string(index=False, formatters=fmt))

    ok = tbl[(tbl.price == "mark") & (tbl.policy == "topup") & (tbl.events_per_yr <= 1)
             & (tbl.CAGR >= 0.04) & (tbl.MaxDD >= -0.05)]
    print("\nDecision rule (mark price, daily top-up): events/yr <= 1, CAGR >= 4%, MaxDD >= -5%")
    if ok.empty:
        print("   NO leverage passes")
    else:
        print(f"   highest passing leverage: {ok.leverage.max():g}x")
    worst = evs[(evs.price == "mark") & (evs.policy == "topup")]
    if len(worst):
        w3 = worst[worst.leverage == 3.0].nlargest(8, "excursion")
        print("\nLargest mark-price excursions that liquidate at 3x (daily top-up):")
        print(w3[["date", "coin", "excursion", "cost"]].to_string(index=False,
              formatters={"excursion": "{:+.0%}".format, "cost": "{:.1%}".format}))


if __name__ == "__main__":
    main()
