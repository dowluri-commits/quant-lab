"""Universe and path configuration. Edit here, not inside modules."""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = Path(os.environ.get("QLAB_DATA", ROOT / "data"))
RAW_DIR = DATA_DIR / "raw"

# Liquid USDT pairs that trade both spot and USD-M perpetual on Binance.
CRYPTO_UNIVERSE = [
    "BTCUSDT", "ETHUSDT", "BNBUSDT", "SOLUSDT", "XRPUSDT", "DOGEUSDT",
    "ADAUSDT", "AVAXUSDT", "LINKUSDT", "LTCUSDT", "DOTUSDT", "TRXUSDT",
    "BCHUSDT", "ETCUSDT", "ATOMUSDT", "NEARUSDT",
]

# Dukascopy instrument -> price divisor (raw integer / divisor = price).
FX_UNIVERSE = {
    "EURUSD": 1e5, "GBPUSD": 1e5, "USDJPY": 1e3, "AUDUSD": 1e5,
    "USDCAD": 1e5, "USDCHF": 1e5, "NZDUSD": 1e5, "XAUUSD": 1e3,
}

# Extra currencies for the FX carry cross-section (H004b). NZDUSD is also in FX_UNIVERSE.
FX_CARRY_EXTRA = {"NZDUSD": 1e5, "USDNOK": 1e5, "USDSEK": 1e5, "USDMXN": 1e5, "USDZAR": 1e5}

# Metals beyond gold (H007). Dukascopy: XAG is spot; XPT/XPD are commodity CFDs ("CMD").
METALS = {"XAGUSD": 1e3, "XPTCMDUSD": 1e3, "XPDCMDUSD": 1e3}

CRYPTO_START = "2020-01"   # perps for most alts are liquid from ~2020
FX_START = "2019-01-01"
