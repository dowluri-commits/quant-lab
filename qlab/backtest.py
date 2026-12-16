"""Vectorised portfolio backtester.

Convention (no look-ahead by construction):
  * `weights` row t = target exposure decided with information up to bar t's close.
  * It earns the return of bar t+1:  pnl[t+1] = w[t] * r[t+1].
  * Turnover |w[t] - w[t-1]| is charged at bar t.
  * Carry (e.g. perp funding paid by longs) is charged as  -w[t] * carry[t+1].
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass
class Result:
    returns: pd.Series      # net portfolio return per bar
    gross: pd.Series        # before costs and carry
    costs: pd.Series        # trading costs per bar (positive number = drag)
    carry: pd.Series        # carry P&L per bar (funding/swap), signed
    weights: pd.DataFrame   # held weights (after any rebalance buffer)
    turnover: pd.Series     # sum |dw| per bar

    @property
    def equity(self) -> pd.Series:
        return (1 + self.returns).cumprod()


def run(weights: pd.DataFrame, returns: pd.DataFrame, cost_bps: float | pd.Series | dict,
        carry: pd.DataFrame | None = None, buffer: float = 0.0) -> Result:
    """
    weights : target exposure per asset (fraction of equity), aligned to `returns`.
    returns : simple returns per bar.
    cost_bps: one-way cost per unit turnover, scalar or per-asset.
    carry   : per-bar rate paid by a LONG position (e.g. funding); shorts receive it.
    buffer  : no-trade band; positions only change when |target - held| > buffer.
              Exits (target 0) and sign flips always trade. Size it relative to a typical
              per-asset weight (e.g. ~20% of it), not as a flat number.
    """
    weights = weights.reindex(returns.index).ffill().fillna(0.0)
    returns = returns.fillna(0.0)
    if buffer > 0:
        weights = _apply_buffer(weights, buffer)

    held = weights.shift(1).fillna(0.0)
    gross = (held * returns).sum(axis=1)

    carry_pnl = pd.Series(0.0, index=returns.index)
    if carry is not None:
        carry = carry.reindex(returns.index).fillna(0.0)
        carry_pnl = -(held * carry[held.columns]).sum(axis=1)

    dw = weights.diff().abs()
    dw.iloc[0] = weights.iloc[0].abs()
    if isinstance(cost_bps, dict):
        cost_bps = pd.Series(cost_bps)
    cost_vec = (cost_bps.reindex(weights.columns) if isinstance(cost_bps, pd.Series)
                else pd.Series(cost_bps, index=weights.columns))
    costs = (dw * cost_vec / 1e4).sum(axis=1)

    net = gross + carry_pnl - costs
    return Result(net, gross, costs, carry_pnl, weights, dw.sum(axis=1))


def _apply_buffer(target: pd.DataFrame, band: float) -> pd.DataFrame:
    t = target.to_numpy()
    out = np.zeros_like(t)
    cur = np.zeros(t.shape[1])
    for i in range(len(t)):
        move = ((np.abs(t[i] - cur) > band)
                | ((t[i] == 0) & (cur != 0))              # always honour exits
                | (np.sign(t[i]) * np.sign(cur) < 0))     # always honour flips
        cur = np.where(move, t[i], cur)
        out[i] = cur
    return pd.DataFrame(out, index=target.index, columns=target.columns)
