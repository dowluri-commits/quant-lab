"""Execution cost presets (one-way, in basis points of notional).

Calibrate these against paper-trading fills; the gap between assumed and
realised cost is one of the most important numbers this lab tracks.
Fee schedules change: re-check venue pages before going live.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class CostModel:
    name: str
    fee_bps: float        # exchange/broker commission per side
    slippage_bps: float   # impact + latency beyond the quoted touch
    half_spread_bps: float = 0.0  # use 0 when spread is taken from bid/ask data

    @property
    def one_way_bps(self) -> float:
        return self.fee_bps + self.slippage_bps + self.half_spread_bps


# Crypto: Binance VIP0 taker. Perp 5 bps, spot 10 bps (7.5 with BNB discount).
BINANCE_PERP_TAKER = CostModel("binance_perp_taker", 5.0, 1.0, 0.5)
BINANCE_PERP_MAKER = CostModel("binance_perp_maker", 2.0, 0.0, 0.0)
BINANCE_SPOT_TAKER = CostModel("binance_spot_taker", 10.0, 1.0, 0.5)

# FX via a prime-style broker (IBKR-like ~0.2 bps commission); spread from Dukascopy data.
FX_ECN = CostModel("fx_ecn", 0.2, 0.3, 0.0)
# Retail market-maker style account: no commission, widened spread on top of raw.
FX_RETAIL = CostModel("fx_retail", 0.0, 0.5, 0.6)
