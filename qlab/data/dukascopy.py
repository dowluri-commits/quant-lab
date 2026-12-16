"""Dukascopy historical FX/metals downloader (free, ECN bid/ask).

Two granularities, both true bid AND ask (spread is measured, not assumed):
  * download_hourly: monthly files of 1h candles  -> research on 1h+ bars
  * download:        daily files of 1m candles    -> intraday research
Files hold seconds-from-period-start (month or day) in the time field.

File format (after LZMA): 24-byte big-endian records
    int32 seconds-from-midnight-UTC, int32 open, int32 CLOSE, int32 low, int32 high, float32 volume
Note the O-C-L-H order. URL month is 0-based.

Dukascopy throttles aggressively (HTTP 429): keep workers low.
"""
from __future__ import annotations

import lzma
import struct
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from qlab.config import DATA_DIR, FX_CARRY_EXTRA, FX_UNIVERSE, METALS, RAW_DIR

DIVISOR = {**FX_UNIVERSE, **FX_CARRY_EXTRA, **METALS}

BASE = "https://datafeed.dukascopy.com/datafeed"
_session = requests.Session()
_session.headers["User-Agent"] = "Mozilla/5.0 (research downloader)"
PAUSE_S = 1.0  # politeness delay between requests; Dukascopy resets connections when hammered


def parse_candles(blob: bytes, day: date, divisor: float) -> pd.DataFrame:
    if not blob:
        return pd.DataFrame()
    raw = lzma.decompress(blob)
    arr = np.frombuffer(raw, dtype=np.dtype([("t", ">i4"), ("o", ">i4"), ("c", ">i4"),
                                             ("l", ">i4"), ("h", ">i4"), ("v", ">f4")]))
    base = pd.Timestamp(day, tz="UTC")
    df = pd.DataFrame({
        "open": arr["o"] / divisor, "high": arr["h"] / divisor,
        "low": arr["l"] / divisor, "close": arr["c"] / divisor,
        "volume": arr["v"].astype(float),
    }, index=base + pd.to_timedelta(arr["t"].astype(np.int64), unit="s"))
    return df


def _fetch_day(symbol: str, day: date, side: str, tries: int = 8) -> bytes:
    dest = RAW_DIR / "dukascopy" / symbol / f"{day:%Y}" / f"{day:%m%d}_{side}.bi5"
    if dest.exists():
        return dest.read_bytes()
    url = f"{BASE}/{symbol}/{day.year}/{day.month - 1:02d}/{day.day:02d}/{side}_candles_min_1.bi5"
    delay = 2.0
    for _ in range(tries):
        try:
            r = _session.get(url, timeout=30)
        except requests.RequestException:
            time.sleep(delay)
            delay *= 2
            continue
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(delay)
            delay = min(delay * 2, 60)
            continue
        if r.status_code == 404:
            return b""
        r.raise_for_status()
        if day < date.today() - timedelta(days=1):  # never cache an incomplete day
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(r.content)
        return r.content
    raise RuntimeError(f"gave up on {url}")


def download(symbol: str, start: str, end: date | None = None, workers: int = 3) -> pd.DataFrame:
    """1-minute bid/ask candles. Columns: bid_*, ask_*, mid_close, spread (price units)."""
    divisor = DIVISOR[symbol]
    end = end or date.today() - timedelta(days=1)
    days = [d.date() for d in pd.date_range(start, end, freq="D") if d.weekday() != 5]  # Sat: market shut

    def one(day: date) -> pd.DataFrame | None:
        b = parse_candles(_fetch_day(symbol, day, "BID"), day, divisor)
        a = parse_candles(_fetch_day(symbol, day, "ASK"), day, divisor)
        if b.empty or a.empty:
            return None
        df = b.add_prefix("bid_").join(a.add_prefix("ask_"), how="inner")
        # Dukascopy pads no-trade minutes with flat zero-volume candles: drop them.
        return df[(df.bid_volume > 0) | (df.ask_volume > 0)]

    with ThreadPoolExecutor(workers) as ex:
        frames = [f for f in ex.map(one, days) if f is not None and not f.empty]
    if not frames:
        return pd.DataFrame()
    df = pd.concat(frames).sort_index()
    df["mid_close"] = (df.bid_close + df.ask_close) / 2
    df["spread"] = df.ask_close - df.bid_close
    df.index.name = "ts"
    return df


def _fetch_month(symbol: str, month: pd.Period, side: str) -> bytes:
    dest = RAW_DIR / "dukascopy_h1" / symbol / f"{month}_{side}.bi5"
    if dest.exists():
        return dest.read_bytes()
    url = f"{BASE}/{symbol}/{month.year}/{month.month - 1:02d}/{side}_candles_hour_1.bi5"
    delay = 5.0
    for _ in range(6):
        try:
            r = _session.get(url, timeout=60)
        except requests.RequestException:
            time.sleep(delay)
            delay *= 2
            continue
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(delay)
            delay = min(delay * 2, 60)
            continue
        if r.status_code == 404:
            return b""
        r.raise_for_status()
        if month < pd.Period(date.today(), "M"):  # never cache the running month
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(r.content)
        time.sleep(PAUSE_S)
        return r.content
    print(f"    WARNING: gave up on {symbol} {month} {side}; leaving a gap (re-run later to fill)")
    return b""


def download_hourly(symbol: str, start: str, workers: int = 1) -> pd.DataFrame:
    """1-hour bid/ask candles from monthly files (~30x fewer requests than 1m). Indexed by open time."""
    divisor = DIVISOR[symbol]
    # Monthly files are only published once the month is complete.
    months = list(pd.period_range(pd.Period(start, "M"), pd.Period(date.today(), "M") - 1, freq="M"))

    def one(m: pd.Period) -> pd.DataFrame | None:
        day0 = m.start_time.date()
        b = parse_candles(_fetch_month(symbol, m, "BID"), day0, divisor)
        a = parse_candles(_fetch_month(symbol, m, "ASK"), day0, divisor)
        if b.empty or a.empty:
            return None
        df = b.add_prefix("bid_").join(a.add_prefix("ask_"), how="inner")
        return df[(df.bid_volume > 0) | (df.ask_volume > 0)]

    with ThreadPoolExecutor(workers) as ex:
        frames = [f for f in ex.map(one, months) if f is not None and not f.empty]
    if not frames:
        return pd.DataFrame()
    df = pd.concat(frames).sort_index()
    df["mid_close"] = (df.bid_close + df.ask_close) / 2
    df["spread"] = df.ask_close - df.bid_close
    df.index.name = "ts"
    return df


def _fetch_year(symbol: str, year: int, side: str) -> bytes:
    dest = RAW_DIR / "dukascopy_d1" / symbol / f"{year}_{side}.bi5"
    if dest.exists():
        return dest.read_bytes()
    url = f"{BASE}/{symbol}/{year}/{side}_candles_day_1.bi5"
    delay = 5.0
    for _ in range(8):
        try:
            r = _session.get(url, timeout=60)
        except requests.RequestException:
            time.sleep(delay)
            delay = min(delay * 2, 60)
            continue
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(delay)
            delay = min(delay * 2, 60)
            continue
        if r.status_code == 404:
            return b""
        r.raise_for_status()
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(r.content)
        time.sleep(PAUSE_S)
        return r.content
    print(f"    WARNING: gave up on {symbol} {year} {side} (daily); leaving a gap")
    return b""


def download_daily(symbol: str, start_year: int) -> pd.DataFrame:
    """Daily bid/ask candles on UTC days (index = day start, 00:00 UTC).

    Complete years come from one yearly day-candle file per side (published after year end);
    the running year is rebuilt from monthly hourly files.
    """
    divisor = DIVISOR[symbol]
    this_year = date.today().year
    frames = []
    for y in range(start_year, this_year):
        b = parse_candles(_fetch_year(symbol, y, "BID"), date(y, 1, 1), divisor)
        a = parse_candles(_fetch_year(symbol, y, "ASK"), date(y, 1, 1), divisor)
        if not b.empty and not a.empty:
            frames.append(b.add_prefix("bid_").join(a.add_prefix("ask_"), how="inner"))
    months = pd.period_range(pd.Period(f"{this_year}-01", "M"), pd.Period(date.today(), "M") - 1, freq="M")
    hourly = []
    for m in months:
        b = parse_candles(_fetch_month(symbol, m, "BID"), m.start_time.date(), divisor)
        a = parse_candles(_fetch_month(symbol, m, "ASK"), m.start_time.date(), divisor)
        if not b.empty and not a.empty:
            hourly.append(b.add_prefix("bid_").join(a.add_prefix("ask_"), how="inner"))
    if hourly:
        h = pd.concat(hourly)
        h = h[(h.bid_volume > 0) | (h.ask_volume > 0)]
        g = h.resample("1D")
        d = pd.DataFrame({f"{sd}_{f}": getattr(g[f"{sd}_{f}"], agg)()
                          for sd in ("bid", "ask")
                          for f, agg in (("open", "first"), ("high", "max"), ("low", "min"),
                                         ("close", "last"), ("volume", "sum"))})
        frames.append(d)
    if not frames:
        return pd.DataFrame()
    df = pd.concat(frames).sort_index()
    df = df[(df.bid_volume > 0) | (df.ask_volume > 0)].dropna(subset=["bid_close", "ask_close"])
    df["mid_close"] = (df.bid_close + df.ask_close) / 2
    df["spread"] = df.ask_close - df.bid_close
    df.index.name = "ts"
    return df[~df.index.duplicated(keep="last")]


def update(symbols: list[str], start: str, freq: str = "1h") -> None:
    for s in symbols:
        t0 = time.time()
        if freq == "1d":
            df = download_daily(s, pd.Timestamp(start).year)
        else:
            df = download_hourly(s, start) if freq == "1h" else download(s, start)
        if df.empty:
            print(f"  {s}: no data")
            continue
        out = DATA_DIR / "fx" / freq / f"{s}.parquet"
        out.parent.mkdir(parents=True, exist_ok=True)
        df.to_parquet(out)
        med_bps = (df.spread / df.mid_close).median() * 1e4
        print(f"  {s}: {len(df):,} {freq} bars {df.index[0]:%Y-%m-%d} -> {df.index[-1]:%Y-%m-%d}, "
              f"median spread {med_bps:.2f} bps ({time.time() - t0:.0f}s)")
