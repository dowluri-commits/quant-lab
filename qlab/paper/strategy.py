"""Pure decision logic for H002 funding carry (no I/O: easy to test, identical in sim and live)."""
from __future__ import annotations

from dataclasses import dataclass

from qlab.universe import is_excluded

DAY_MS = 86_400_000


@dataclass
class Pair:
    perp: str
    spot: str
    scale: float   # spot units per perp unit (1000 for "1000PEPEUSDT" -> "PEPEUSDT")


def spot_pair_for(perp: str, spot_symbols: set[str]) -> Pair | None:
    if perp in spot_symbols:
        return Pair(perp, perp, 1.0)
    for prefix, k in (("1000000", 1e6), ("1000", 1e3)):
        if perp.startswith(prefix) and perp[len(prefix):] in spot_symbols:
            return Pair(perp, perp[len(prefix):], k)
    return None


def universe_candidates(perps: dict, vol24: dict[str, float], now_ms: int, min_listing_days: int,
                        n_candidates: int) -> list[str]:
    ok = [s for s, info in perps.items()
          if not is_excluded(s) and info.onboard_ms and now_ms - info.onboard_ms >= min_listing_days * DAY_MS]
    return sorted(ok, key=lambda s: vol24.get(s, 0.0), reverse=True)[:n_candidates]


def rank_universe(avg30: dict[str, float], n: int) -> list[str]:
    return [s for s, _ in sorted(avg30.items(), key=lambda kv: kv[1], reverse=True)[:n]]


def funding_signal(events, now_ms: int, window_h: int) -> float | None:
    """Sum of funding paid in (now - window, now], annualised. None if history is too short."""
    start = now_ms - window_h * 3_600_000
    inside = [e.rate for e in events if start < e.time_ms <= now_ms]
    if not events or min(e.time_ms for e in events) > start + 12 * 3_600_000:
        return None  # not enough history to cover the window
    return sum(inside) * (365 * 24 / window_h)


def decide(held: set[str], signals: dict[str, float | None], tradeable: set[str],
           enter: float, exit_: float, n_slots: int) -> tuple[list[str], list[str]]:
    """Hysteresis: hold while signal >= exit; enter when signal > enter, best first, up to n_slots."""
    exits = sorted(s for s in held
                   if s not in tradeable or signals.get(s) is None or signals[s] < exit_)
    staying = held - set(exits)
    room = max(n_slots - len(staying), 0)
    cands = [(signals[s], s) for s in tradeable - held if signals.get(s) is not None and signals[s] > enter]
    entries = [s for _, s in sorted(cands, reverse=True)[:room]]
    return exits, entries
