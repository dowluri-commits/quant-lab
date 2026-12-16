"""Command line for the H004d FX carry paper bot.

    python -m qlab.paper_fx check     # data + rates reachable, today's target book; saves nothing
    python -m qlab.paper_fx run       # bootstrap history, then process each new close (polls hourly)
    python -m qlab.paper_fx cycle     # bootstrap if needed and process any pending closes now
    python -m qlab.paper_fx report    # performance, stop state, holdings, cost vs model
"""
from __future__ import annotations

import argparse
import logging
import sys
from datetime import timedelta
from pathlib import Path

import pandas as pd

from qlab.paper_fx.config import FxConfig
from qlab.paper_fx.engine import CCYS, FxEngine, half_spread_bps, usd_values
from qlab.paper_fx.ledger import FxLedger
from qlab.paper_fx.report import report
from qlab.paper_fx.source import Dukascopy
from qlab.strategies import fx_carry as fc


def setup_logging(path: str) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    fmt = logging.Formatter("%(asctime)s %(levelname)s %(message)s", "%Y-%m-%d %H:%M:%S")
    root = logging.getLogger("qlab.paper_fx")
    root.setLevel(logging.INFO)
    for h in (logging.FileHandler(path), logging.StreamHandler(sys.stdout)):
        h.setFormatter(fmt)
        root.addHandler(h)


def check(cfg: FxConfig, src: Dukascopy) -> None:
    today = src.today()
    day = today - timedelta(days=1)
    while day.weekday() >= 5:
        day -= timedelta(days=1)
    cl = src.day_close(day)
    print(f"Dukascopy: {len(cl)}/{len(fc.PAIRS)} pairs have a close for {day}"
          + (f" (missing: {' '.join(p for p, _ in fc.PAIRS.values() if p not in cl)})" if len(cl) < len(fc.PAIRS) else ""))
    frame = pd.DataFrame({(p, s): [v[i]] for p, v in cl.items() for i, s in enumerate(("bid", "ask"))}, index=[day])
    hs = half_spread_bps(frame).iloc[0]
    print("Half-spread at the close (bps): " + "  ".join(f"{c} {v:.1f}" for c, v in hs.dropna().items()))
    monthly = src.rates_monthly()
    eng = FxEngine(cfg, src, None)  # only for _rates_at
    rates = eng._rates_at(day)
    print("Usable 3M rates (%/yr): " + "  ".join(f"{c} {v:.2f}" for c, v in rates.sort_values().items()))
    print("Latest FRED print per country: " + "  ".join(f"{cc} {s.index[-1]:%Y-%m}" for cc, s in monthly.items()))
    print("Fetching ~90 days of history for today's target book (cached after the first run)...")
    hist = src.history(day - timedelta(days=95), day)
    vals = usd_values(hist)
    tgt = fc.target_weights(rates, vals.pct_change(fill_method=None).reindex(columns=CCYS), cfg.k,
                            cfg.target_vol, cfg.max_gross, cfg.vol_look)
    if tgt is None:
        print("Not enough history for a target book.")
    else:
        print("Target book (before the stop rule): " + "  ".join(f"{c} {w:+.3f}" for c, w in tgt[tgt != 0].items())
              + f"  | gross {tgt.abs().sum():.2f}x, net USD {tgt.sum():+.3f}")
    print("OK. Nothing was traded or saved.")


def main() -> None:
    ap = argparse.ArgumentParser(prog="python -m qlab.paper_fx")
    ap.add_argument("command", choices=["check", "run", "cycle", "report"])
    ap.add_argument("--config", default="configs/paper_fx.toml" if Path("configs/paper_fx.toml").exists() else None)
    a = ap.parse_args()
    cfg = FxConfig.load(a.config)
    if cfg.mode != "sim":
        sys.exit("Only mode = 'sim' is implemented. Broker execution is a later phase.")
    src = Dukascopy()
    if a.command == "check":
        check(cfg, src)
        return
    setup_logging(cfg.log_path)
    led = FxLedger(cfg.db_path)
    if a.command == "report":
        print(report(cfg, led))
        return
    eng = FxEngine(cfg, src, led)
    if a.command == "run":
        eng.run_forever()
    else:
        eng.bootstrap()
        print(f"processed {eng.catch_up()} day(s)")
        print(report(cfg, led))


if __name__ == "__main__":
    main()
