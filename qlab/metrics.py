"""Performance statistics, including the Deflated Sharpe Ratio (Bailey & Lopez de Prado, 2014)."""
from __future__ import annotations

import math

import numpy as np
import pandas as pd
from scipy import stats


def periods_per_year(idx: pd.DatetimeIndex, calendar_days: float = 365.0) -> float:
    """Infer bars/year from median spacing. Crypto: 365 days. FX: pass ~260 days of trading."""
    step = pd.Series(idx).diff().median()
    return calendar_days * pd.Timedelta("1D") / step


def summary(r: pd.Series, ppy: float | None = None, n_trials: int = 1) -> dict:
    r = r.dropna()
    ppy = ppy or periods_per_year(r.index)
    eq = (1 + r).cumprod()
    years = len(r) / ppy
    cagr = eq.iloc[-1] ** (1 / years) - 1 if years > 0 and eq.iloc[-1] > 0 else float("nan")
    vol = r.std() * math.sqrt(ppy)
    sharpe = r.mean() / r.std() * math.sqrt(ppy) if r.std() > 0 else float("nan")
    downside = r[r < 0].std() * math.sqrt(ppy)
    dd = eq / eq.cummax() - 1
    return {
        "CAGR": cagr,
        "Vol": vol,
        "Sharpe": sharpe,
        "Sortino": r.mean() * ppy / downside if downside > 0 else float("nan"),
        "MaxDD": dd.min(),
        "Calmar": cagr / abs(dd.min()) if dd.min() < 0 else float("nan"),
        "Years": years,
        "DSR": deflated_sharpe(r, n_trials, ppy) if n_trials > 1 else probabilistic_sharpe(r, 0.0),
    }


def probabilistic_sharpe(r: pd.Series, sr_benchmark: float = 0.0) -> float:
    """P(true per-period Sharpe > benchmark), adjusting for skew/kurtosis and sample length."""
    r = r.dropna()
    n = len(r)
    if n < 3 or r.std() == 0:
        return float("nan")
    sr = r.mean() / r.std()
    sk, ku = stats.skew(r), stats.kurtosis(r, fisher=False)
    denom = math.sqrt(max(1 - sk * sr + (ku - 1) / 4 * sr**2, 1e-12))
    return float(stats.norm.cdf((sr - sr_benchmark) * math.sqrt(n - 1) / denom))


def deflated_sharpe(r: pd.Series, n_trials: int, ppy: float, sr_var_annual: float = 0.5) -> float:
    """PSR against the max Sharpe expected from `n_trials` independent useless strategies.

    sr_var_annual: cross-trial variance of annualised Sharpe (0.5 is a conservative default;
    replace it with the real variance across your logged trials).
    """
    emc = 0.5772156649
    sd = math.sqrt(sr_var_annual / ppy)  # per-period
    z1 = stats.norm.ppf(1 - 1 / n_trials)
    z2 = stats.norm.ppf(1 - 1 / (n_trials * math.e))
    sr0 = sd * ((1 - emc) * z1 + emc * z2)
    return probabilistic_sharpe(r, sr0)


def by_year(r: pd.Series) -> pd.Series:
    return r.groupby(r.index.year).apply(lambda x: (1 + x).prod() - 1)


def fmt(d: dict) -> str:
    pct = {"CAGR", "Vol", "MaxDD"}
    return "  ".join(f"{k} {v:6.1%}" if k in pct else f"{k} {v:5.2f}" for k, v in d.items())
