"""Plain-text report: performance, stop state, holdings, and execution cost vs the backtest's model."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from qlab.paper_fx.config import FxConfig
from qlab.paper_fx.ledger import FxLedger
from qlab.strategies import fx_carry as fc


def report(cfg: FxConfig, led: FxLedger) -> str:
    d, f = led.daily(), led.fills()
    out = [f"FX carry paper bot (H004d) | started after {led.get('started_day')} | last close {led.get('last_day')}"]
    if d.empty:
        return "\n".join(out + ["No trading days processed yet."])
    eq = pd.concat([pd.Series([cfg.capital_usd]), d.equity]).reset_index(drop=True)
    r = eq.pct_change().dropna()
    dd = (eq / eq.cummax() - 1).min()
    out.append(f"Days {len(d)} | equity {eq.iloc[-1]:,.2f} ({eq.iloc[-1] / cfg.capital_usd - 1:+.2%}) | "
               f"max drawdown {dd:.2%}" + (f" | ann. vol {r.std() * np.sqrt(fc.PPY):.1%}, Sharpe "
                                             f"{r.mean() / r.std() * np.sqrt(fc.PPY):.2f}" if len(r) >= 20 and r.std() > 0 else ""))
    out.append(f"P&L: price {d.price_pnl.sum():+,.2f} | carry {d.carry_pnl.sum():+,.2f} | swap markup "
               f"{-d.markup.sum():+,.2f} | trading costs {-d.costs.sum():+,.2f}")
    st = led.get("stop")
    state = "IN the market" if st["inn"] else f"FLAT for {st['days_since_stop']} days"
    out.append(f"Stop: {state} | stops so far "
               f"{led.get('stops')} | shadow (no-stop) equity {d.shadow_equity.iloc[-1]:,.2f}")
    last = json.loads(d.detail.iloc[-1])
    w = pd.Series(last["weights"], dtype=float)
    if len(w):
        rates = pd.Series(last["rates"])
        out.append("Holdings (weight of equity, + = long the currency vs USD; rate vs USD):")
        for c, x in w.sort_values().items():
            pair, direct = fc.PAIRS[c]
            out.append(f"  {c} {x:+.3f}  ({'long' if (x > 0) == direct else 'short'} {pair}, "
                       f"{abs(x) * d.equity.iloc[-1]:,.0f} USD; carry {rates[c] - rates['USD']:+.2f}%/yr)")
    else:
        out.append("Holdings: none")
    if not f.empty:
        notional = f.usd_notional.abs().sum()
        out.append(f"Execution: {len(f)} fills, {notional:,.0f} USD traded | cost {f.cost_usd.sum() / notional * 1e4:.2f} bps "
                   f"vs model {f.model_cost_usd.sum() / notional * 1e4:.2f} bps")
        by = f.groupby("ccy").apply(lambda g: g.cost_usd.sum() / g.usd_notional.abs().sum() * 1e4, include_groups=False)
        out.append("  cost bps by currency: " + "  ".join(f"{c} {v:.1f}" for c, v in by.items()))
    if (d.event != "").any():
        out.append("Stop events: " + ", ".join(f"{r.day} {r.event}" for r in d[d.event != ""].itertuples()))
    return "\n".join(out)
