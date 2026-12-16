"""Loaders for the local parquet store. Every series is UTC, indexed by bar close time."""
from __future__ import annotations

import pandas as pd

from qlab.config import DATA_DIR


def load_crypto(symbol: str, market: str = "um", interval: str = "1h") -> pd.DataFrame:
    return pd.read_parquet(DATA_DIR / "crypto" / market / interval / f"{symbol}.parquet")


def load_funding(symbol: str) -> pd.DataFrame:
    return pd.read_parquet(DATA_DIR / "crypto" / "funding" / f"{symbol}.parquet")


def crypto_panel(symbols: list[str], market: str = "um", interval: str = "1h",
                 field: str = "close") -> pd.DataFrame:
    return pd.DataFrame({s: load_crypto(s, market, interval)[field] for s in symbols})


def funding_panel(symbols: list[str], index: pd.DatetimeIndex) -> pd.DataFrame:
    """Funding paid per bar: each event is assigned to the bar whose close is at/after it."""
    out = {}
    for s in symbols:
        f = load_funding(s)["rate"]
        pos = index.searchsorted(f.index, side="left")
        ok = pos < len(index)
        out[s] = pd.Series(f.values[ok], index=index[pos[ok]]).groupby(level=0).sum()
    return pd.DataFrame(out).reindex(index).fillna(0.0)


def load_fx(symbol: str, freq: str = "1h") -> pd.DataFrame:
    """FX bid/ask bars labelled by CLOSE time. Built from 1h files (or 1m when freq='1m')."""
    src = "1m" if freq == "1m" else "1h"
    df = pd.read_parquet(DATA_DIR / "fx" / src / f"{symbol}.parquet")
    df.index = df.index + pd.Timedelta(src.replace("m", "min"))  # files are open-time labelled
    if freq == src:
        return df
    r = df.resample(freq, label="right", closed="right")
    out = pd.DataFrame({
        "bid_open": r.bid_open.first(), "bid_high": r.bid_high.max(),
        "bid_low": r.bid_low.min(), "bid_close": r.bid_close.last(),
        "ask_open": r.ask_open.first(), "ask_high": r.ask_high.max(),
        "ask_low": r.ask_low.min(), "ask_close": r.ask_close.last(),
        "volume": r.bid_volume.sum() + r.ask_volume.sum(),
    }).dropna(subset=["bid_close"])
    out["mid_close"] = (out.bid_close + out.ask_close) / 2
    out["spread"] = out.ask_close - out.bid_close
    return out
