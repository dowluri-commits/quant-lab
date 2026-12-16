"""Paper-trading configuration (TOML). Defaults = the H002-S spec."""
from __future__ import annotations

import tomllib
from dataclasses import dataclass, fields
from pathlib import Path


@dataclass
class Config:
    # Account
    mode: str = "sim"                 # "sim": live public data, simulated fills. No keys, no orders.
    capital_usdt: float = 10_000.0
    reserve_frac: float = 0.20        # cash kept unallocated for margin top-ups

    # Universe (point-in-time, re-ranked monthly)
    universe_size: int = 16
    universe_candidates: int = 40     # pre-filter by 24h volume before the 30-day ranking
    min_listing_days: int = 200
    n_slots: int = 16

    # Signal (H002): trailing realised funding, annualised, with hysteresis
    signal_window_h: int = 72
    enter_ann: float = 0.15
    exit_ann: float = 0.0
    max_spot_perp_gap: float = 0.10  # only hedge when spot and perp are the same instrument

    # Risk (H002-S)
    leverage: float = 1.5             # short perp leg; margin = notional / leverage
    topup_alarm: float = 0.40         # top up immediately if mark rises this much since last top-up
    release_excess_above: float = 1.5 # release margin above this multiple of target at the daily cycle
    mmr: float = 0.02                 # maintenance margin rate used for the liquidation check

    # Costs (taker, VIP0). Slippage comes from walking the live order book.
    fee_spot: float = 0.0010
    fee_perp: float = 0.0005
    model_pair_cost_bps: float = 18.0 # one-way pair cost assumed by the backtest (H002-R)

    # Scheduling
    poll_seconds: int = 300
    daily_cycle_utc: str = "00:05"

    # Files and endpoints
    db_path: str = "paper/state.db"
    log_path: str = "paper/bot.log"
    spot_base: str = "https://api.binance.com"
    futures_base: str = "https://fapi.binance.com"

    @property
    def margin_frac(self) -> float:
        return 1.0 / self.leverage

    @classmethod
    def load(cls, path: str | Path | None) -> "Config":
        if path is None:
            return cls()
        data = tomllib.loads(Path(path).read_text())
        flat = {}
        for v in data.values():
            if isinstance(v, dict):
                flat.update(v)
        flat.update({k: v for k, v in data.items() if not isinstance(v, dict)})
        known = {f.name for f in fields(cls)}
        unknown = set(flat) - known
        if unknown:
            raise ValueError(f"unknown config keys: {sorted(unknown)}")
        return cls(**flat)
