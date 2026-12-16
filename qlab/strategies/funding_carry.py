"""H002: perp funding carry (cash-and-carry): long spot + short perp when funding is rich.

Mechanism: structural demand for leveraged long exposure makes perp funding
positive most of the time. A delta-neutral holder of the short perp leg is
paid that premium. Risks: funding flips negative, spot/perp basis gaps,
exchange/counterparty risk, and liquidation of the short leg in a squeeze if
under-margined.

Each "asset" here is a pair:  r_pair = r_spot - r_perp, carry received = funding.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def pair_returns(spot: pd.DataFrame, perp: pd.DataFrame) -> pd.DataFrame:
    common = spot.columns.intersection(perp.columns)
    return spot[common].pct_change(fill_method=None) - perp[common].pct_change(fill_method=None)


def carry_signal(funding: pd.DataFrame, window_h: int = 72) -> pd.DataFrame:
    """Trailing realised funding, annualised (only already-paid funding: no look-ahead)."""
    return funding.rolling(window_h, min_periods=window_h).sum() * (365 * 24 / window_h)


def hysteresis(signal: pd.DataFrame, enter: float, exit: float) -> pd.DataFrame:
    """1 when in position. Enter when signal > enter, leave when signal < exit."""
    s = signal.to_numpy()
    out = np.zeros_like(s)
    state = np.zeros(s.shape[1])
    for i in range(len(s)):
        row = s[i]
        state = np.where(np.isnan(row), 0.0,
                         np.where(state == 1, (row >= exit).astype(float), (row > enter).astype(float)))
        out[i] = state
    return pd.DataFrame(out, index=signal.index, columns=signal.columns)


def carry_weights(funding: pd.DataFrame, enter: float = 0.15, exit: float = 0.0,
                  window_h: int = 72, capital_per_leg: float = 0.75,
                  n_slots: int | None = None) -> pd.DataFrame:
    """
    Fixed capital slots: each pair gets 1/n_slots of equity; notional per leg is
    `capital_per_leg` of that slot (spot leg fully paid, rest posted as perp margin
    => ~3x margin on the short at 0.75). Idle slots sit in cash (earning 0 here).
    """
    sig = carry_signal(funding, window_h)
    on = hysteresis(sig, enter, exit)
    n = n_slots or funding.shape[1]
    return on * capital_per_leg / n
