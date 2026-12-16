"""FRED (St. Louis Fed) series via the public fredgraph CSV endpoint (no API key).

OECD short rates used for FX carry: IR3TIB01{CC}M156N (3-month interbank) and
IRSTCI01{CC}M156N (immediate/overnight), monthly averages in % per year.
"""
from __future__ import annotations

import io
import time

import pandas as pd
import requests

from qlab.config import DATA_DIR

URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id={}"
CACHE = DATA_DIR / "rates" / "fred"


def series(series_id: str, refresh: bool = False) -> pd.Series:
    """Monthly series indexed by month start, cached as CSV under data/rates/fred."""
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / f"{series_id}.csv"
    if refresh or not f.exists():
        for attempt in range(4):
            try:
                r = requests.get(URL.format(series_id), timeout=60)
                r.raise_for_status()
                break
            except requests.RequestException:
                if attempt == 3:
                    raise
                time.sleep(2 ** attempt)
        f.write_text(r.text)
    df = pd.read_csv(io.StringIO(f.read_text()))
    s = pd.to_numeric(df.iloc[:, 1], errors="coerce")
    s.index = pd.to_datetime(df.iloc[:, 0])
    return s.dropna().rename(series_id)


def short_rate(cc: str, refresh: bool = False) -> tuple[pd.Series, pd.Series]:
    """3M interbank rate for country `cc`, spliced with the immediate rate for months the 3M
    series is missing. Returns (rate in % p.a., source label per month: '3m' | 'immediate')."""
    r3 = series(f"IR3TIB01{cc}M156N", refresh)
    ri = series(f"IRSTCI01{cc}M156N", refresh)
    idx = r3.index.union(ri.index)
    rate = r3.reindex(idx).combine_first(ri.reindex(idx))
    src = pd.Series("3m", index=idx).where(r3.reindex(idx).notna(), "immediate")
    return rate, src


def usable_daily(monthly: pd.Series, days: pd.DatetimeIndex, lag_months: int = 2) -> pd.Series:
    """Point-in-time: month M's average is usable from the first day of month M+lag_months.
    Forward-filled onto `days` (stale values after the last print stay in force)."""
    avail = monthly.copy()
    avail.index = avail.index + pd.DateOffset(months=lag_months)
    if days.tz is not None and avail.index.tz is None:
        avail.index = avail.index.tz_localize(days.tz)  # mixed tz-naive/aware unions misorder silently
    out = avail.reindex(avail.index.union(days)).ffill().reindex(days)
    return out
