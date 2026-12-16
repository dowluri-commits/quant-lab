"""Market data for the FX paper bot: daily closes (bid/ask at the last minute of the UTC day) and rates."""
from __future__ import annotations

import logging
import time
from datetime import date, timedelta
from typing import Protocol

import pandas as pd

from qlab.data import dukascopy, fred
from qlab.strategies.fx_carry import PAIRS, RATE_CC

log = logging.getLogger("qlab.paper_fx")


class FxSource(Protocol):
    def today(self) -> date: ...
    def history(self, start: date, end: date) -> pd.DataFrame: ...       # index: day, columns: (pair, bid|ask)
    def day_close(self, day: date) -> dict[str, tuple[float, float]]: ... # pair -> (bid, ask); missing pairs absent
    def rates_monthly(self) -> dict[str, pd.Series]: ...                 # rate country code -> monthly % p.a.


def _weekdays(start: date, end: date) -> list[date]:
    return [d.date() for d in pd.date_range(start, end, freq="D") if d.weekday() < 5]


class Dukascopy:
    """Free, no account. A day's 1-minute file appears some hours after the UTC day ends."""

    def __init__(self, rate_max_age_h: float = 20.0):
        self.rate_max_age_h = rate_max_age_h

    def today(self) -> date:
        return pd.Timestamp.now(tz="UTC").date()

    def day_close(self, day: date) -> dict[str, tuple[float, float]]:
        out = {}
        for pair, _ in PAIRS.values():
            div = dukascopy.DIVISOR[pair]
            try:   # throttling or a file not published yet: treat as missing, the engine retries later
                b = dukascopy.parse_candles(dukascopy._fetch_day(pair, day, "BID", tries=3), day, div)
                a = dukascopy.parse_candles(dukascopy._fetch_day(pair, day, "ASK", tries=3), day, div)
            except Exception as e:  # noqa: BLE001
                log.warning("%s %s: %s", pair, day, e)
                continue
            finally:
                time.sleep(dukascopy.PAUSE_S)
            if b.empty or a.empty:
                continue
            df = b.add_prefix("bid_").join(a.add_prefix("ask_"), how="inner")
            df = df[(df.bid_volume > 0) | (df.ask_volume > 0)]
            if len(df):
                out[pair] = (float(df.bid_close.iloc[-1]), float(df.ask_close.iloc[-1]))
        return out

    def history(self, start: date, end: date) -> pd.DataFrame:
        """Complete years/months from Dukascopy's bulk files, the rest day by day."""
        cols = {}
        for pair, _ in PAIRS.values():
            d = dukascopy.download_daily(pair, start.year)
            if not d.empty:
                d.index = d.index.tz_localize(None).date if d.index.tz is not None else d.index.date
                cols[(pair, "bid")], cols[(pair, "ask")] = d.bid_close, d.ask_close
        hist = pd.DataFrame(cols)
        hist = hist[[start <= x <= end and x.weekday() < 5 for x in hist.index]]
        have = set(hist.index)
        for day in _weekdays(start, end):
            if day not in have and day >= (hist.index.max() if len(hist) else start):
                c = self.day_close(day)
                for pair, (b, a) in c.items():
                    hist.loc[day, (pair, "bid")], hist.loc[day, (pair, "ask")] = b, a
        return hist.sort_index()

    def rates_monthly(self) -> dict[str, pd.Series]:
        out = {}
        for cc in RATE_CC.values():
            f = fred.CACHE / f"IR3TIB01{cc}M156N.csv"
            stale = not f.exists() or (time.time() - f.stat().st_mtime) / 3600 > self.rate_max_age_h
            out[cc] = fred.short_rate(cc, refresh=stale)[0]
        return out
