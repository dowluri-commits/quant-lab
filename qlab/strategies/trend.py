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
                       min_history: int = 200, universe: pd.DataFrame | None = None) -> pd.DataFrame:
    """Each asset sized to `target_vol` annualised, split across available assets.

    universe: optional boolean point-in-time membership mask (dates x assets).
    """
    rets = px.pct_change(fill_method=None)
    vol = rets.ewm(span=vol_span, min_periods=vol_span).std() * np.sqrt(ppy)
    eligible = px.notna().cumsum() >= min_history
    if universe is not None:
        eligible &= universe.reindex(index=px.index, columns=px.columns).fillna(False).astype(bool)
    n = eligible.sum(axis=1).replace(0, np.nan)
    w = (signal * (target_vol / vol)).div(n, axis=0).where(eligible).fillna(0.0)
    gross = w.abs().sum(axis=1)
    scale = (max_gross / gross).clip(upper=1.0).fillna(1.0)
    return w.mul(scale, axis=0)


def market_regime(daily_px: pd.DataFrame, btc: str = "BTCUSDT", btc_ma: int = 200,
                  breadth_ma: int = 100, min_history: int = 200) -> pd.DataFrame:
    """Per-day market state, using only data up to that day's close.

    bull    : BTC close > its `btc_ma`-day SMA (NaN during warm-up)
    breadth : share of eligible coins above their own `breadth_ma`-day SMA
    """
    b = daily_px[btc]
    sma = b.rolling(btc_ma, min_periods=btc_ma).mean()
    bull = (b > sma).astype(float).where(sma.notna())
    above = daily_px > daily_px.rolling(breadth_ma, min_periods=breadth_ma).mean()
    eligible = (daily_px.notna().cumsum() >= min_history) & daily_px.rolling(breadth_ma).mean().notna()
    breadth = (above & eligible).sum(axis=1) / eligible.sum(axis=1).replace(0, np.nan)
    return pd.DataFrame({"bull": bull, "breadth": breadth})


def regime_scales(regime: pd.DataFrame, breadth_thr: float = 0.5,
                  bear_long_scale: float = 0.5) -> pd.DataFrame:
    """Long/short multipliers. Unknown regime -> cautious (half longs, no shorts)."""
    bull = regime["bull"]
    long_s = np.where(bull == 1, 1.0, bear_long_scale)
    short_ok = (bull == 0) & (regime["breadth"] < breadth_thr)
    return pd.DataFrame({"long": long_s, "short": short_ok.astype(float)}, index=regime.index)


def apply_regime(signal: pd.DataFrame, scales: pd.DataFrame) -> pd.DataFrame:
    s = scales.reindex(signal.index)
    return signal.clip(lower=0).mul(s["long"], axis=0) + signal.clip(upper=0).mul(s["short"], axis=0)


def crypto_trend(daily_px: pd.DataFrame, long_only: bool = False, regime: dict | None = None,
                 **kw) -> pd.DataFrame:
    """H001 (regime=None) or H001b (regime=dict of market_regime/regime_scales kwargs)."""
    sig = tsmom_signal(daily_px, kw.pop("lookbacks", (10, 20, 40, 80, 160)))
    if long_only:
        sig = sig.clip(lower=0)
    if regime is not None:
        r = dict(regime)
        state = market_regime(daily_px, btc_ma=r.pop("btc_ma", 200), breadth_ma=r.pop("breadth_ma", 100))
        sig = apply_regime(sig, regime_scales(state, **r))
    return vol_target_weights(daily_px, sig, **kw)
