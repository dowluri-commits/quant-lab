"""FX carry paper-bot configuration (TOML). Defaults = the H004d spec."""
from __future__ import annotations

import tomllib
from dataclasses import dataclass, fields
from pathlib import Path


@dataclass
class FxConfig:
    mode: str = "sim"                 # "sim": Dukascopy daily closes, simulated fills at close bid/ask
    capital_usd: float = 10_000.0

    # Book (H004b)
    k: int = 2                        # long top-k, short bottom-k currencies by rate
    target_vol: float = 0.10
    max_gross: float = 4.0
    vol_look: int = 60
    buffer: float = 0.005
    rate_lag_months: int = 2          # OECD month M usable from month M+2

    # Drawdown stop (H004d)
    stop: float = 0.05
    stop_look: int = 20
    cooldown: int = 10
    reentry_sma: int = 20

    # Costs
    commission_bps: float = 0.5       # per side, on USD notional
    swap_markup: float = 0.005        # broker markup on gross notional, per year
    max_wait_days: int = 3            # wait this long for a missing close before carrying on without it

    # Scheduling / files
    poll_minutes: int = 60
    history_days: int = 400
    db_path: str = "paper/fx_state.db"
    log_path: str = "paper/fx_bot.log"

    @classmethod
    def load(cls, path: str | Path | None) -> "FxConfig":
        if path is None:
            return cls()
        data = tomllib.loads(Path(path).read_text())
        flat = {}
        for v in data.values():
            if isinstance(v, dict):
                flat.update(v)
        flat.update({k: v for k, v in data.items() if not isinstance(v, dict)})
        unknown = set(flat) - {f.name for f in fields(cls)}
        if unknown:
            raise ValueError(f"unknown config keys: {sorted(unknown)}")
        return cls(**flat)
