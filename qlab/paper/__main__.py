"""Command line for the H002 paper bot.

    python -m qlab.paper run     [--config configs/paper.toml]   # long-running loop
    python -m qlab.paper cycle                                     # one daily cycle now
    python -m qlab.paper monitor                                   # one risk/funding pass now
    python -m qlab.paper report                                    # P&L + execution quality
    python -m qlab.paper check                                     # connectivity + universe preview, no state change
"""
from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

from qlab.paper.config import Config
from qlab.paper.engine import Engine
from qlab.paper.ledger import Ledger
from qlab.paper.market import BinancePublic
from qlab.paper.report import report


def setup_logging(path: str) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    fmt = logging.Formatter("%(asctime)s %(levelname)s %(message)s", "%Y-%m-%d %H:%M:%S")
    root = logging.getLogger("qlab.paper")
    root.setLevel(logging.INFO)
    for h in (logging.FileHandler(path), logging.StreamHandler(sys.stdout)):
        h.setFormatter(fmt)
        root.addHandler(h)


def check(cfg: Config, m: BinancePublic) -> None:
    from qlab.paper import strategy as strat
    now = m.now_ms()
    perps, spots = m.perp_symbols(), m.spot_symbols()
    print(f"Binance reachable. {len(perps)} USDT perps, {len(spots)} USDT spot pairs.")
    vol24 = m.perp_24h_quote_volume()
    cands = strat.universe_candidates(perps, vol24, now, cfg.min_listing_days, cfg.universe_candidates)
    print(f"Top {min(10, len(cands))} candidates by 24h volume: {' '.join(cands[:10])}")
    for s in cands[:5]:
        ev = m.funding_history(s, now - (cfg.signal_window_h + 24) * 3_600_000)
        sig = strat.funding_signal(ev, now, cfg.signal_window_h)
        pair = strat.spot_pair_for(s, set(spots))
        print(f"  {s:14s} signal {sig if sig is None else f'{sig:+.1%}'} · spot hedge {pair.spot if pair else 'NONE'}")
    print("OK. Nothing was traded or saved.")


def main() -> None:
    ap = argparse.ArgumentParser(prog="python -m qlab.paper")
    ap.add_argument("command", choices=["run", "cycle", "monitor", "report", "check"])
    ap.add_argument("--config", default="configs/paper.toml" if Path("configs/paper.toml").exists() else None)
    a = ap.parse_args()
    cfg = Config.load(a.config)
    if cfg.mode != "sim":
        sys.exit("Only mode = 'sim' is implemented. Live/testnet execution is a later phase.")
    market = BinancePublic(cfg.spot_base, cfg.futures_base)
    if a.command == "check":
        check(cfg, market)
        return
    setup_logging(cfg.log_path)
    led = Ledger(cfg.db_path)
    if a.command == "report":
        try:
            marks = market.marks()
        except Exception:
            marks = None
        print(report(cfg, led, marks))
        return
    eng = Engine(cfg, market, led)
    now = market.now_ms()
    if a.command == "run":
        eng.run_forever()
    elif a.command == "cycle":
        eng.daily_cycle(now)
    elif a.command == "monitor":
        eng.monitor(now)


if __name__ == "__main__":
    main()
