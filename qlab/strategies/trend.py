"""H001: time-series momentum (trend) with volatility targeting.

Mechanism: flows in crypto/FX are pro-cyclical (leverage, retail chasing,
slow-moving macro capital), so returns are positively autocorrelated at
1-6 month horizons. An ensemble of lookbacks avoids betting the edge on one
parameter.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def to_daily(close: pd.DataFrame, hour_utc: int = 0) -> pd.DataFrame:
    """Sample hourly closes at a fixed UTC hour (bar close time)."""
    return close[close.index.hour == hour_utc]


def tsmom_signal(px: pd.DataFrame, lookbacks=(10, 20, 40, 80, 160)) -> pd.DataFrame:
    """Average sign of trailing log returns over several lookbacks: value in [-1, 1]."""
    lp = np.log(px)
    sig = sum(np.sign(lp - lp.shift(L)) for L in lookbacks) / len(lookbacks)
    return sig.where(px.notna())


def vol_target_weights(px: pd.DataFrame, signal: pd.DataFrame, target_vol: float = 0.30,
                       vol_span: int = 30, ppy: float = 365, max_gross: float = 2.0,
                       min_history: int = 200) -> pd.DataFrame:
    """Each asset sized to `target_vol` annualised, split across available assets."""
    rets = px.pct_change(fill_method=None)
    vol = rets.ewm(span=vol_span, min_periods=vol_span).std() * np.sqrt(ppy)
    eligible = px.notna().cumsum() >= min_history
    n = eligible.sum(axis=1).replace(0, np.nan)
    w = (signal * (target_vol / vol)).div(n, axis=0).where(eligible).fillna(0.0)
    gross = w.abs().sum(axis=1)
    scale = (max_gross / gross).clip(upper=1.0).fillna(1.0)
    return w.mul(scale, axis=0)


def crypto_trend(daily_px: pd.DataFrame, long_only: bool = False, **kw) -> pd.DataFrame:
    sig = tsmom_signal(daily_px, kw.pop("lookbacks", (10, 20, 40, 80, 160)))
    if long_only:
        sig = sig.clip(lower=0)
    return vol_target_weights(daily_px, sig, **kw)
