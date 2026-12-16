"""Replay the FX paper bot over already-downloaded closes and compare it with the H004d backtest.

    python scripts/replay_fx_bot.py [BOOT_END]   # default 2026-08-31: bootstrap up to that day, then step day by day

Uses data/fx (run update_data.py first) and FRED rates; no live Dukascopy requests.
"""
import sys, tempfile, pathlib, logging
ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / 'research'))
from datetime import timedelta
import numpy as np, pandas as pd
from qlab.config import DATA_DIR
from qlab.data import store
from qlab.paper_fx.config import FxConfig
from qlab.paper_fx.engine import FxEngine
from qlab.paper_fx.ledger import FxLedger
from qlab.paper_fx.source import Dukascopy
from qlab.strategies import fx_carry as fc
import h004b_fx_carry_xs as b

# real closes per trading day (UTC date), bid/ask at the last bar of the day
cols = {}
for c, (pair, _) in fc.PAIRS.items():
    f = DATA_DIR / "fx" / "1d" / f"{pair}.parquet"
    if f.exists():
        d = pd.read_parquet(f); d = d[d.index.dayofweek < 5]
        bid, ask = d.bid_close, d.ask_close
    else:
        h = store.load_fx(pair, "1h")
        g = h.resample("1D", label="right", closed="right")
        bid, ask = g.bid_close.last(), g.ask_close.last()
        bid.index = ask.index = bid.index - pd.Timedelta("1D")
        keep = bid.index.dayofweek < 5; bid, ask = bid[keep], ask[keep]
    for s, v in (("bid", bid), ("ask", ask)):
        v = v.dropna(); v.index = v.index.tz_localize(None).date if v.index.tz is not None else v.index.date
        cols[(pair, s)] = v
closes = pd.DataFrame(cols).sort_index()

class Replay(Dukascopy):
    def __init__(self): super().__init__(rate_max_age_h=1e9); self.t = None
    def today(self): return self.t
    def history(self, s, e): return closes[[s <= x <= e for x in closes.index]]
    def day_close(self, day):
        if day not in closes.index: return {}
        r = closes.loc[day]
        return {p: (r[(p, "bid")], r[(p, "ask")]) for p, _ in fc.PAIRS.values() if np.isfinite(r[(p, "bid")])}

logging.basicConfig(level=logging.WARNING)
src = Replay(); boot_end = pd.Timestamp(sys.argv[1] if len(sys.argv) > 1 else "2026-08-31").date()
cfg = FxConfig(db_path=str(pathlib.Path(tempfile.mkdtemp()) / "r.db"), history_days=400, max_wait_days=0)
src.t = boot_end + timedelta(days=1)
led = FxLedger(cfg.db_path); eng = FxEngine(cfg, src, led); eng.bootstrap()
days = [d for d in closes.index if d > boot_end]
for d in days:
    src.t = d + timedelta(days=1); eng.process_day(d)
from qlab.paper_fx.report import report
print(report(cfg, led))
dd = led.daily()
bot = pd.concat([pd.Series([cfg.capital_usd]), dd.equity]).pct_change().iloc[1:].to_numpy()
# backtest over the same days: H004d deciding variant, starting flat at the same date
vals, cost = b.load(); rets = vals.pct_change(fill_method=None); rates = b.usable_rates(vals.index)
carry = rates[list(fc.PAIRS)].sub(rates["USD"], axis=0)
W = fc.weights(rates, rets); W[W.index <= pd.Timestamp(boot_end, tz="UTC") + pd.Timedelta("1D")] = 0
sh, *_ = fc.backtest(W, rets, carry, cost); mask, _ = fc.gate(sh, W, vals)
net, *_ = fc.backtest(W.mul(mask, axis=0), rets, carry, cost)
idx = pd.DatetimeIndex([pd.Timestamp(x, tz="UTC") + pd.Timedelta("1D") for x in dd.day])
net = net.reindex(idx)
print(f"\nReplay {dd.day.iloc[0]}..{dd.day.iloc[-1]} ({len(dd)} days): bot {np.prod(1+bot)-1:+.2%}, backtest {np.prod(1+net.fillna(0))-1:+.2%}, "
      f"daily corr {np.corrcoef(bot, net.fillna(0))[0,1]:.4f}, missing backtest days {net.isna().sum()}")
