"""X001: do crypto funding carry (H002 paper spec) and dollar-neutral FX carry lose together? Pre-registered.

    python research/x001_carry_stress_corr.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import h002_stress  # noqa: E402
import h004c_fx_carry_crash as h4c  # noqa: E402
from qlab import metrics  # noqa: E402

OUT = Path(__file__).parent / "results"
WINDOWS = {"COVID": ("2020-02-20", "2020-04-03"), "Crypto crash 2021": ("2021-05-10", "2021-06-30"),
           "Terra": ("2022-05-05", "2022-06-30"), "FTX": ("2022-11-01", "2022-11-30"),
           "Yen-carry unwind": ("2024-07-25", "2024-08-09"), "Tariff shock": ("2025-04-01", "2025-04-30"),
           "Crypto liquidations Oct 2025": ("2025-10-09", "2025-10-17")}


def to_weekday(r: pd.Series) -> pd.Series:
    """Sum calendar-day returns (log) into weekday buckets: Sat/Sun go to the following Monday."""
    lr = np.log1p(r)
    idx = r.index.tz_localize(None) if r.index.tz is not None else r.index
    idx = idx.normalize()
    bump = pd.to_timedelta(np.where(idx.dayofweek == 5, 2, np.where(idx.dayofweek == 6, 1, 0)), unit="D")
    lr.index = idx + bump
    return np.expm1(lr.groupby(level=0).sum())


def main():
    crypto = h002_stress.paper_spec_returns(1.5)
    fx_net, _ = h4c.returns(crash_aware=False)               # H004c failed -> H004b (pre-registered)
    fx = fx_net.copy()
    fx.index = fx.index.tz_localize(None).normalize() - pd.Timedelta("1D")  # close label -> trading day
    fx = fx[fx.index.dayofweek < 5]
    c = to_weekday(crypto)
    df = pd.concat({"crypto_carry": c, "fx_carry": fx}, axis=1, join="inner").dropna()
    st = max(df.crypto_carry.ne(0).idxmax(), df.fx_carry.ne(0).idxmax())
    df = df[st:]
    print(f"Overlap {df.index[0]:%Y-%m-%d} .. {df.index[-1]:%Y-%m-%d}, {len(df)} weekdays")
    for col in df:
        s = metrics.summary(df[col], 260)
        print(f"  {col}: CAGR {s['CAGR']:+.1%}, vol {s['Vol']:.1%}, Sharpe {s['Sharpe']:.2f}, MaxDD {s['MaxDD']:.1%}")

    wk = np.expm1(np.log1p(df).resample("W-FRI").sum())
    corr_d, corr_w = df.corr().iloc[0, 1], wk.corr().iloc[0, 1]
    tail = (df.crypto_carry <= df.crypto_carry.quantile(0.10)) | (df.fx_carry <= df.fx_carry.quantile(0.10))
    corr_t = df[tail].corr().iloc[0, 1]
    print(f"\nCorrelation: daily {corr_d:+.2f}, weekly {corr_w:+.2f}, on tail days (either in worst 10%, n={tail.sum()}) {corr_t:+.2f}")
    print(f"Days both lose: {((df < 0).all(axis=1)).mean():.0%}  (crypto carry is flat {(df.crypto_carry == 0).mean():.0%} of days)")

    # 50/50 risk parity on trailing 250-day vol (lagged one day)
    vol = df.rolling(250, min_periods=60).std().shift(1)
    w = (1 / vol).div((1 / vol).sum(axis=1), axis=0).fillna(0.5)
    combo = (w * df).sum(axis=1)
    rows = []
    for name, (a, b) in WINDOWS.items():
        seg = df[a:b]
        if seg.empty:
            continue
        rr = (1 + seg).prod() - 1
        rows.append({"window": name, "from": a, "to": b, "crypto_carry": rr.crypto_carry, "fx_carry": rr.fx_carry,
                     "combo": (1 + combo[a:b]).prod() - 1,
                     "both_lose_>1%": bool((rr < -0.01).all())})
    tw = pd.DataFrame(rows).set_index("window")
    print("\nStress windows:\n" + tw.to_string(float_format=lambda x: f"{x:+.2%}"))
    tw.to_csv(OUT / "x001_stress_windows.csv", float_format="%.4f")

    sc = metrics.summary(combo, 260)
    print(f"\n50/50 risk-parity combo: CAGR {sc['CAGR']:+.1%}, vol {sc['Vol']:.1%}, Sharpe {sc['Sharpe']:.2f}, MaxDD {sc['MaxDD']:.1%}")
    by = pd.DataFrame({k: metrics.by_year(v) for k, v in {"crypto_carry": df.crypto_carry, "fx_carry": df.fx_carry, "combo": combo}.items()})
    print("By year:\n" + by.to_string(float_format=lambda x: f"{x:+.1%}"))
    pd.DataFrame({"crypto_carry": df.crypto_carry, "fx_carry": df.fx_carry, "combo": combo}).to_csv(
        OUT / "x001_daily_returns.csv", float_format="%.6f")

    nb = int(tw["both_lose_>1%"].sum())
    ok = corr_w < 0.3 and corr_t < 0.3 and nb <= 2
    print(f"\nRead-out: weekly corr {corr_w:+.2f} (<0.3), tail corr {corr_t:+.2f} (<0.3), windows where both lose >1%: "
          f"{nb} of {len(tw)} (<=2) -> {'DIVERSIFYING' if ok else 'NOT DIVERSIFYING'}")


if __name__ == "__main__":
    main()
