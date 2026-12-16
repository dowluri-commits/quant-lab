"""Market data interface + Binance public REST implementation (no API key needed).

Everything the bot reads goes through `Market`, so tests can swap in a fake exchange.
"""
from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from typing import Protocol

import requests

log = logging.getLogger("qlab.paper")

Levels = list[tuple[float, float]]  # [(price, qty)], best first


@dataclass
class SymbolInfo:
    symbol: str
    step: float            # quantity step for market orders
    min_notional: float
    onboard_ms: int = 0    # perps only


@dataclass
class FundingEvent:
    time_ms: int
    rate: float
    mark: float


class Market(Protocol):
    def now_ms(self) -> int: ...
    def perp_symbols(self) -> dict[str, SymbolInfo]: ...
    def spot_symbols(self) -> dict[str, SymbolInfo]: ...
    def perp_24h_quote_volume(self) -> dict[str, float]: ...
    def perp_daily_quote_volume(self, symbol: str, days: int) -> list[float]: ...
    def funding_history(self, symbol: str, start_ms: int) -> list[FundingEvent]: ...
    def marks(self) -> dict[str, float]: ...
    def spot_mids(self) -> dict[str, float]: ...
    def book(self, market: str, symbol: str) -> tuple[Levels, Levels]: ...
    def mark_high_since(self, symbol: str, start_ms: int) -> float | None: ...


class BinancePublic:
    """Binance spot + USD-M futures public endpoints, with retries and gentle pacing."""

    def __init__(self, spot_base: str, futures_base: str, timeout: float = 15.0):
        self.spot, self.fut, self.timeout = spot_base.rstrip("/"), futures_base.rstrip("/"), timeout
        self.s = requests.Session()
        self.s.headers["User-Agent"] = "quant-lab-paper/0.1"

    # -- plumbing
    def _get(self, base: str, path: str, **params):
        delay = 1.0
        for attempt in range(6):
            try:
                r = self.s.get(base + path, params=params, timeout=self.timeout)
            except requests.RequestException as e:
                log.warning("GET %s failed (%s), retry in %.0fs", path, e, delay)
            else:
                if r.status_code in (418, 429):
                    wait = float(r.headers.get("Retry-After", delay * 5))
                    log.warning("rate limited on %s, sleeping %.0fs", path, wait)
                    time.sleep(wait)
                    continue
                if r.status_code == 451:
                    raise RuntimeError("Binance refuses this location (HTTP 451). Run from an allowed region.")
                if r.ok:
                    return r.json()
                log.warning("GET %s -> HTTP %s %s", path, r.status_code, r.text[:200])
            time.sleep(delay)
            delay = min(delay * 2, 30)
        raise RuntimeError(f"giving up on {path}")

    @staticmethod
    def _filters(sym: dict) -> tuple[float, float]:
        step, notional = 0.0, 0.0
        for f in sym.get("filters", []):
            t = f.get("filterType")
            if t == "MARKET_LOT_SIZE" and float(f.get("stepSize", 0)) > 0:
                step = max(step, float(f["stepSize"]))
            elif t == "LOT_SIZE" and step == 0:
                step = float(f["stepSize"])
            elif t in ("MIN_NOTIONAL", "NOTIONAL"):
                notional = float(f.get("notional", f.get("minNotional", 0)))
        return step, notional

    # -- reference data
    def now_ms(self) -> int:
        return int(self._get(self.fut, "/fapi/v1/time")["serverTime"])

    def perp_symbols(self) -> dict[str, SymbolInfo]:
        out = {}
        for s in self._get(self.fut, "/fapi/v1/exchangeInfo")["symbols"]:
            if s.get("contractType") == "PERPETUAL" and s.get("quoteAsset") == "USDT" and s.get("status") == "TRADING":
                step, notional = self._filters(s)
                out[s["symbol"]] = SymbolInfo(s["symbol"], step, notional, int(s.get("onboardDate", 0)))
        return out

    def spot_symbols(self) -> dict[str, SymbolInfo]:
        out = {}
        for s in self._get(self.spot, "/api/v3/exchangeInfo", permissions="SPOT")["symbols"]:
            if s.get("quoteAsset") == "USDT" and s.get("status") == "TRADING":
                step, notional = self._filters(s)
                out[s["symbol"]] = SymbolInfo(s["symbol"], step, notional)
        return out

    def perp_24h_quote_volume(self) -> dict[str, float]:
        return {t["symbol"]: float(t["quoteVolume"]) for t in self._get(self.fut, "/fapi/v1/ticker/24hr")}

    def perp_daily_quote_volume(self, symbol: str, days: int) -> list[float]:
        rows = self._get(self.fut, "/fapi/v1/klines", symbol=symbol, interval="1d", limit=days + 1)
        now = time.time() * 1000
        return [float(r[7]) for r in rows if int(r[6]) < now][-days:]  # closed days only

    def funding_history(self, symbol: str, start_ms: int) -> list[FundingEvent]:
        rows = self._get(self.fut, "/fapi/v1/fundingRate", symbol=symbol, startTime=start_ms, limit=1000)
        return [FundingEvent(int(r["fundingTime"]), float(r["fundingRate"]), float(r.get("markPrice") or 0))
                for r in rows]

    # -- live prices
    def marks(self) -> dict[str, float]:
        return {p["symbol"]: float(p["markPrice"]) for p in self._get(self.fut, "/fapi/v1/premiumIndex")}

    def spot_mids(self) -> dict[str, float]:
        out = {}
        for t in self._get(self.spot, "/api/v3/ticker/bookTicker"):
            b, a = float(t["bidPrice"]), float(t["askPrice"])
            if b > 0 and a > 0:
                out[t["symbol"]] = (a + b) / 2
        return out

    def book(self, market: str, symbol: str) -> tuple[Levels, Levels]:
        if market == "spot":
            d = self._get(self.spot, "/api/v3/depth", symbol=symbol, limit=100)
        else:
            d = self._get(self.fut, "/fapi/v1/depth", symbol=symbol, limit=100)
        conv = lambda side: [(float(p), float(q)) for p, q in d[side]]  # noqa: E731
        return conv("bids"), conv("asks")

    def mark_high_since(self, symbol: str, start_ms: int) -> float | None:
        """Highest mark price since start_ms (1m bars; 1h bars for long gaps)."""
        minutes = (time.time() * 1000 - start_ms) / 60_000
        interval = "1m" if minutes <= 1400 else "1h"
        rows = self._get(self.fut, "/fapi/v1/markPriceKlines", symbol=symbol, interval=interval,
                         startTime=int(start_ms), limit=1500)
        highs = [float(r[2]) for r in rows]
        return max(highs) if highs else None
