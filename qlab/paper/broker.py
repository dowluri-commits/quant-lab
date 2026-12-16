"""Simulated execution: market orders filled by walking the live order book.

The fill price is what a real taker order of that size would have paid at that moment
(ignoring latency and queue effects), so slippage vs mid is measured, not assumed.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from qlab.paper.market import Levels, Market


@dataclass
class Fill:
    market: str        # "spot" | "perp"
    symbol: str
    side: str          # "buy" | "sell"
    qty: float
    vwap: float
    mid: float
    fee: float         # in USDT
    ts_ms: int

    @property
    def notional(self) -> float:
        return self.qty * self.vwap

    @property
    def slippage_bps(self) -> float:
        sign = 1 if self.side == "buy" else -1
        return sign * (self.vwap / self.mid - 1) * 1e4


def floor_step(qty: float, step: float) -> float:
    if step <= 0:
        return qty
    n = math.floor(qty / step + 1e-9)
    decimals = max(0, -int(math.floor(math.log10(step)))) if step < 1 else 0
    return round(n * step, decimals)


def walk(levels: Levels, qty: float) -> float | None:
    """VWAP for `qty` against `levels` (best first); None if the visible book is too thin."""
    left, cost = qty, 0.0
    for price, size in levels:
        take = min(left, size)
        cost += take * price
        left -= take
        if left <= 1e-12:
            return cost / qty
    return None


class SimBroker:
    def __init__(self, market: Market, fee_spot: float, fee_perp: float):
        self.m, self.fee = market, {"spot": fee_spot, "perp": fee_perp}

    def market_order(self, market: str, symbol: str, side: str, qty: float) -> Fill | None:
        bids, asks = self.m.book("spot" if market == "spot" else "perp", symbol)
        if not bids or not asks:
            return None
        mid = (bids[0][0] + asks[0][0]) / 2
        vwap = walk(asks if side == "buy" else bids, qty)
        if vwap is None:
            return None
        return Fill(market, symbol, side, qty, vwap, mid, qty * vwap * self.fee[market], self.m.now_ms())
