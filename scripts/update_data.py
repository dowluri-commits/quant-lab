"""Incremental data update. Raw archives are cached, so re-runs only fetch what is new.

    python scripts/update_data.py crypto            # 1h spot + perp + funding, full universe
    python scripts/update_data.py crypto --interval 1m --symbols BTCUSDT ETHUSDT
    python scripts/update_data.py fx                 # 1h bid/ask, all FX_UNIVERSE (monthly files)
    python scripts/update_data.py fx --interval 1m --symbols EURUSD --start 2024-01-01
    python scripts/update_data.py fx --interval 1d --symbols XAGUSD XPTCMDUSD XPDCMDUSD   # yearly day files: fast
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from qlab import config  # noqa: E402
from qlab.data import binance_vision, dukascopy  # noqa: E402


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("what", choices=["crypto", "fx", "all"])
    p.add_argument("--symbols", nargs="*")
    p.add_argument("--interval", default="1h")
    p.add_argument("--start")
    a = p.parse_args()

    if a.what in ("crypto", "all"):
        print("crypto (data.binance.vision)")
        binance_vision.update(a.symbols or config.CRYPTO_UNIVERSE, a.interval,
                              a.start or config.CRYPTO_START)
    if a.what in ("fx", "all"):
        print("fx (dukascopy)")
        fx_freq = a.interval if a.interval in ("1h", "1m", "1d") else "1h"
        dukascopy.update(a.symbols or list(config.FX_UNIVERSE), a.start or config.FX_START, fx_freq)


if __name__ == "__main__":
    main()
