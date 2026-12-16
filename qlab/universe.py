"""Point-in-time universe selection (survivorship-free).

Membership on day t uses only data up to t: trailing quote volume ranks,
re-selected on the first bar of each month and held until the next.
Delisted coins drop out naturally when their price series ends.
"""
from __future__ import annotations

import re

import pandas as pd

# Not crypto beta: stablecoins, wrapped fiat, index/dominance contracts, commodities, equities.
EXCLUDE_PATTERNS = [
    r"^(USDC|BUSD|TUSD|FDUSD|USDP|DAI|PAX|USDE|EUR|GBP|AUD|TRY|BRL)USDT$",
    r"DOM", r"^DEFIUSDT$", r"^FOOTBALLUSDT$", r"^BLUEBIRDUSDT$",
    r"^(XAU|XAG|PAXG|XAUT)USDT$",
    # Binance "TradFi" perps (equities, ETFs, commodities), listed from 2025
    r"^(NVDA|QQQ|SOXL|SNDK|MU|CL|BZ|TSLA|AAPL|MSTR|COIN|SPY|AMZN|GOOGL|META|MSFT|HOOD|CRCL|NG"
    r"|AMD|INTC|PLTR|ORCL|NFLX|BABA|AVGO|TSM|SMCI|ARM|IWM|DIA|GLD|SLV|USO|UVXY|TQQQ|SQQQ)USDT$",
]


def is_excluded(sym: str, extra: list[str] | None = None) -> bool:
    return any(re.search(p, sym) for p in EXCLUDE_PATTERNS + (extra or []))


def top_n_by_volume(quote_volume: pd.DataFrame, n: int = 16, lookback: int = 30,
                    min_days: int = 200, freq: str = "MS") -> pd.DataFrame:
    """Boolean membership (dates x symbols). Re-ranked at the first bar of each period."""
    qv = quote_volume[[c for c in quote_volume.columns if not is_excluded(c)]]
    avg = qv.rolling(lookback, min_periods=lookback).mean()
    age = qv.notna().cumsum()
    score = avg.where(age >= min_days)

    period = qv.index.tz_localize(None).to_period("M" if freq == "MS" else freq)
    first_bar = ~pd.Series(period, index=qv.index).duplicated()
    picks = pd.DataFrame(False, index=qv.index, columns=qv.columns)
    for t in qv.index[first_bar.to_numpy()]:
        top = score.loc[t].dropna().nlargest(n).index
        picks.loc[t, top] = True
    member = picks.where(first_bar, axis=0).ffill().fillna(False).astype(bool)
    return member & qv.notna()  # a delisted coin leaves immediately
