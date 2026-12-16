"""Bulk downloader for Binance public archives (data.binance.vision).

Uses the static archive rather than the REST API: it is complete, free,
not rate-limited, and reachable from regions where api.binance.com is not.

Layout produced:
    data/raw/binance/<market>/<kind>/<symbol>/...zip      (cached archives)
    data/crypto/<market>/<interval>/<symbol>.parquet       (klines, UTC, indexed by bar CLOSE time)
    data/crypto/funding/<symbol>.parquet                   (funding events)
"""
from __future__ import annotations

import io
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path

import pandas as pd
import requests

from qlab.config import DATA_DIR, RAW_DIR

BASE = "https://data.binance.vision/data"
MARKET_PATH = {"spot": "spot", "um": "futures/um"}
KLINE_COLS = ["open_time", "open", "high", "low", "close", "volume", "close_time",
              "quote_volume", "trades", "taker_buy_volume", "taker_buy_quote_volume", "ignore"]
INTERVAL_DELTA = {"1m": "1min", "5m": "5min", "15m": "15min", "1h": "1h", "4h": "4h", "1d": "1D"}

_session = requests.Session()


def _months(start: str, end: date) -> list[str]:
    """Complete calendar months from start (YYYY-MM) up to the month before `end`."""
    out, cur = [], pd.Period(start, "M")
    last = pd.Period(end, "M") - 1
    while cur <= last:
        out.append(str(cur))
        cur += 1
    return out


def _fetch(url: str, dest: Path, refresh: bool = False) -> Path | None:
    if dest.exists() and not refresh:
        return dest if dest.stat().st_size > 0 else None
    for attempt in range(4):
        try:
            r = _session.get(url, timeout=60)
        except requests.RequestException:
            continue
        if r.status_code == 404:
            return None  # symbol not listed yet in that period
        if r.ok:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(r.content)
            return dest
    raise RuntimeError(f"failed to fetch {url}")


def _read_zip_csv(path: Path, names: list[str] | None) -> pd.DataFrame:
    with zipfile.ZipFile(path) as z:
        raw = z.read(z.namelist()[0])
    first = raw.split(b"\n", 1)[0]
    has_header = not first[:1].isdigit()
    df = pd.read_csv(io.BytesIO(raw), header=0 if has_header else None)
    if names is not None:  # header spellings vary across years ("count" vs "trades"): go positional
        df.columns = names[: len(df.columns)]
    return df


def _to_utc(ts: pd.Series) -> pd.DatetimeIndex:
    ts = ts.astype("int64")
    # Spot archives switched to microsecond timestamps in 2025.
    ts = ts.where(ts < 10**14, ts // 1000)
    return pd.to_datetime(ts, unit="ms", utc=True)


def download_klines(symbol: str, market: str = "um", interval: str = "1h",
                    start: str = "2020-01", workers: int = 8, kind: str = "klines") -> pd.DataFrame:
    """Download and parse klines; returns OHLCV indexed by bar close time (UTC).

    kind: "klines" (last price) or, for market="um", "markPriceKlines" / "indexPriceKlines".
    """
    today = date.today()
    mp = MARKET_PATH[market]
    jobs = []
    for m in _months(start, today):
        fn = f"{symbol}-{interval}-{m}.zip"
        jobs.append((f"{BASE}/{mp}/monthly/{kind}/{symbol}/{interval}/{fn}",
                     RAW_DIR / "binance" / market / kind / symbol / interval / fn, False))
    # Current partial month from daily archives (published with ~1 day lag).
    d = today.replace(day=1)
    while d < today - timedelta(days=1):
        fn = f"{symbol}-{interval}-{d.isoformat()}.zip"
        jobs.append((f"{BASE}/{mp}/daily/{kind}/{symbol}/{interval}/{fn}",
                     RAW_DIR / "binance" / market / f"{kind}_daily" / symbol / interval / fn, False))
        d += timedelta(days=1)

    with ThreadPoolExecutor(workers) as ex:
        paths = [p for p in ex.map(lambda j: _fetch(*j), jobs) if p is not None]
    if not paths:
        return pd.DataFrame()
    frames = [_read_zip_csv(p, KLINE_COLS) for p in paths]
    df = pd.concat(frames, ignore_index=True)
    df.index = _to_utc(df["open_time"]) + pd.Timedelta(INTERVAL_DELTA[interval])
    df.index.name = "ts"
    keep = ["open", "high", "low", "close", "volume", "quote_volume", "trades", "taker_buy_volume"]
    df = df[keep].apply(pd.to_numeric, errors="coerce")
    df = df[~df.index.duplicated(keep="last")].sort_index()
    return df


def download_funding(symbol: str, start: str = "2020-01", workers: int = 8) -> pd.DataFrame:
    """Funding-rate events for a USD-M perp. Column `rate` = rate paid at `ts` (long pays if > 0)."""
    jobs = []
    for m in _months(start, date.today()):
        fn = f"{symbol}-fundingRate-{m}.zip"
        jobs.append((f"{BASE}/futures/um/monthly/fundingRate/{symbol}/{fn}",
                     RAW_DIR / "binance" / "um" / "fundingRate" / symbol / fn, False))
    with ThreadPoolExecutor(workers) as ex:
        paths = [p for p in ex.map(lambda j: _fetch(*j), jobs) if p is not None]
    if not paths:
        return pd.DataFrame()
    df = pd.concat([_read_zip_csv(p, ["calc_time", "funding_interval_hours", "last_funding_rate"])
                    for p in paths], ignore_index=True)
    out = pd.DataFrame({
        "rate": df["last_funding_rate"].astype(float).values,
        "interval_h": df["funding_interval_hours"].astype(float).values,
    }, index=_to_utc(df["calc_time"]).dt.floor("min"))
    out.index.name = "ts"
    return out[~out.index.duplicated(keep="last")].sort_index()


def list_symbols(market: str = "um", quote: str = "USDT") -> list[str]:
    """Every symbol that ever had archived klines, delisted ones included (survivorship-free)."""
    import re
    url = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
    prefix = f"data/{MARKET_PATH[market]}/monthly/klines/"
    out, marker = [], ""
    while True:
        r = _session.get(url, params={"delimiter": "/", "prefix": prefix, "marker": marker}, timeout=60)
        r.raise_for_status()
        out += re.findall(rf"<Prefix>{re.escape(prefix)}([^/]+)/</Prefix>", r.text)
        if "<IsTruncated>true" not in r.text:
            break
        marker = re.findall(r"<NextMarker>([^<]+)</NextMarker>", r.text)[0]
    return sorted(s for s in out if s.endswith(quote))


def update_daily_universe(market: str = "um", start: str = "2020-01", workers: int = 32) -> None:
    """1d klines for every symbol ever listed: input for point-in-time universe selection."""
    syms = list_symbols(market)
    print(f"  {len(syms)} {market} symbols ever listed")
    out_dir = DATA_DIR / "crypto" / market / "1d"
    out_dir.mkdir(parents=True, exist_ok=True)

    def one(s: str) -> int:
        df = download_klines(s, market, "1d", start, workers=4)
        if not df.empty:
            df.to_parquet(out_dir / f"{s}.parquet")
        return len(df)

    with ThreadPoolExecutor(max(1, workers // 4)) as ex:
        n = list(ex.map(one, syms))
    print(f"  saved {sum(1 for x in n if x)} symbols with data since {start}")


def update(symbols: list[str], interval: str = "1h", start: str = "2020-01") -> None:
    for s in symbols:
        for market in ("spot", "um"):
            df = download_klines(s, market, interval, start)
            if df.empty:
                print(f"  {s} {market}: no data")
                continue
            out = DATA_DIR / "crypto" / market / interval / f"{s}.parquet"
            out.parent.mkdir(parents=True, exist_ok=True)
            df.to_parquet(out)
            print(f"  {s} {market} {interval}: {len(df):,} bars {df.index[0]:%Y-%m-%d} -> {df.index[-1]:%Y-%m-%d}")
        f = download_funding(s, start)
        if not f.empty:
            out = DATA_DIR / "crypto" / "funding" / f"{s}.parquet"
            out.parent.mkdir(parents=True, exist_ok=True)
            f.to_parquet(out)
            print(f"  {s} funding: {len(f):,} events")
