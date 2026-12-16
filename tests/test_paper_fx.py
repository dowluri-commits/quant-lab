"""FX carry paper bot vs the research backtest, on synthetic data (no network)."""
from __future__ import annotations

from datetime import date, timedelta

import numpy as np
import pandas as pd
import pytest

from qlab.data import fred
from qlab.paper_fx.config import FxConfig
from qlab.paper_fx.engine import FxEngine, usd_values
from qlab.paper_fx.ledger import FxLedger
from qlab.strategies import fx_carry as fc

RATES = {"US": 4.0, "EZ": 2.0, "GB": 3.5, "JP": 0.3, "AU": 4.5, "CA": 3.0, "CH": 0.0,
         "NZ": 3.8, "NO": 4.2, "SE": 2.5, "MX": 9.0, "ZA": 7.5}
SPREAD_BPS = 1.0        # constant full spread -> actual cost == modelled cost


class FakeSource:
    def __init__(self, n_days=330, seed=1, crash_at=None, missing=None):
        rng = np.random.default_rng(seed)
        self.days = [d.date() for d in pd.bdate_range("2025-01-01", periods=n_days)]
        lvl = {}
        for c, (pair, direct) in fc.PAIRS.items():
            r = rng.normal(0.0001, 0.006, n_days)
            if crash_at is not None and c in ("MXN", "ZAR"):
                r[crash_at:crash_at + 6] -= 0.03          # long currencies sell off for 6 days
            usd = 1.0 * np.exp(np.cumsum(r))
            lvl[pair] = usd if direct else 1 / usd
        self.mid = pd.DataFrame(lvl, index=self.days)
        self.missing = missing or {}
        self.t = self.days[0]

    def today(self):
        return self.t

    def day_close(self, day):
        if day not in self.mid.index:
            return {}
        h = SPREAD_BPS / 2 / 1e4
        return {p: (m * (1 - h), m * (1 + h)) for p, m in self.mid.loc[day].items()
                if p not in self.missing.get(day, ())}

    def history(self, start, end):
        cols = {}
        h = SPREAD_BPS / 2 / 1e4
        sel = self.mid[(self.mid.index >= start) & (self.mid.index <= end)]
        for p in sel.columns:
            cols[(p, "bid")], cols[(p, "ask")] = sel[p] * (1 - h), sel[p] * (1 + h)
        return pd.DataFrame(cols)

    def rates_monthly(self):
        idx = pd.date_range("2023-01-01", "2027-01-01", freq="MS")
        return {cc: pd.Series(v, index=idx) for cc, v in RATES.items()}


def run_bot(src, tmp_path, boot_days=30, stop_after=None, cfg=None, name="s.db"):
    cfg = cfg or FxConfig(db_path=str(tmp_path / name), commission_bps=0.5, history_days=10_000)
    src.t = src.days[boot_days - 1] + timedelta(days=1)
    src_hist = src.history
    src.history = lambda s, e: src_hist(src.days[0], src.days[boot_days - 1])
    led = FxLedger(cfg.db_path)
    eng = FxEngine(cfg, src, led)
    eng.bootstrap()
    src.history = src_hist
    for i, d in enumerate(src.days[boot_days:]):
        if stop_after is not None and i >= stop_after:
            break
        src.t = d + timedelta(days=1)
        assert eng.process_day(d)
    return eng, led, cfg


def backtest_reference(src, cfg):
    h = SPREAD_BPS / 2 / 1e4
    closes = src.history(src.days[0], src.days[-1])
    vals = usd_values(closes)
    vals.index = pd.DatetimeIndex([pd.Timestamp(d, tz="UTC") + pd.Timedelta("1D") for d in vals.index])
    rets = vals.pct_change(fill_method=None)
    m = src.rates_monthly()
    rates = pd.DataFrame({c: fred.usable_daily(m[cc], vals.index) for c, cc in fc.RATE_CC.items()})
    carry = rates[list(fc.PAIRS)].sub(rates["USD"], axis=0)
    cost = pd.Series(SPREAD_BPS / 2 + cfg.commission_bps, index=list(fc.PAIRS))
    W = fc.weights(rates, rets)
    shadow, *_ = fc.backtest(W, rets, carry, cost, cfg.swap_markup)
    mask, stops = fc.gate(shadow, W, vals)
    net, *_ = fc.backtest(W.mul(mask, axis=0), rets, carry, cost, cfg.swap_markup)
    return net, shadow, stops


def bot_returns(led, cfg):
    d = led.daily()
    eq = pd.concat([pd.Series([cfg.capital_usd]), d.equity]).reset_index(drop=True)
    seq = pd.concat([pd.Series([cfg.capital_usd]), d.shadow_equity]).reset_index(drop=True)
    idx = pd.DatetimeIndex([pd.Timestamp(x, tz="UTC") + pd.Timedelta("1D") for x in d.day])
    return (pd.Series(eq.pct_change().iloc[1:].to_numpy(), index=idx),
            pd.Series(seq.pct_change().iloc[1:].to_numpy(), index=idx), d)


def test_bot_matches_backtest_including_stop(tmp_path):
    src = FakeSource(crash_at=200)
    eng, led, cfg = run_bot(src, tmp_path)
    live, shadow, d = bot_returns(led, cfg)
    net, bshadow, bstops = backtest_reference(src, cfg)
    net, bshadow = net.reindex(live.index), bshadow.reindex(live.index)
    assert len(bstops) >= 1, "synthetic crash should trigger the stop"
    bot_stops = [pd.Timestamp(x, tz="UTC") + pd.Timedelta("1D") for x in d.day[d.event == "stop"]]
    assert bot_stops == [s for s in bstops if s >= live.index[0]]
    assert np.corrcoef(live, net)[0, 1] > 0.995
    assert np.corrcoef(shadow, bshadow)[0, 1] > 0.995
    assert abs((1 + live).prod() - (1 + net).prod()) < 0.005   # only difference: weights drift between rebalances
    assert (d.in_market == 0).any() and d.in_market.iloc[-1] in (0, 1)


def test_accounting_identity(tmp_path):
    src = FakeSource(crash_at=150)
    eng, led, cfg = run_bot(src, tmp_path)
    d = led.daily()
    explained = (d.price_pnl + d.carry_pnl - d.markup - d.costs).sum()
    assert d.equity.iloc[-1] - cfg.capital_usd == pytest.approx(explained, abs=1e-6)
    f = led.fills()
    assert f.cost_usd.sum() == pytest.approx(d.costs.sum(), abs=1e-6)
    assert f.cost_usd.sum() == pytest.approx(f.model_cost_usd.sum(), rel=1e-9)   # constant spread


def test_net_usd_and_side_mapping(tmp_path):
    src = FakeSource()
    eng, led, cfg = run_bot(src, tmp_path)
    pos = pd.Series(led.get("live_pos"))
    if pos.abs().sum() > 0:
        assert abs(pos.sum()) / pos.abs().sum() < 0.05          # dollar-neutral up to drift
        assert pos["MXN"] > 0 and pos["CHF"] < 0                # highest / lowest rate currencies
    f = led.fills()
    mxn_open = f[(f.ccy == "MXN") & (f.usd_notional > 0)].iloc[0]
    assert mxn_open.pair == "USDMXN" and mxn_open.side == "SELL"   # long MXN = sell USDMXN at the bid
    chf_open = f[(f.ccy == "CHF") & (f.usd_notional < 0)].iloc[0]
    assert chf_open.side == "BUY"                                  # short CHF = buy USDCHF at the ask


def test_resume_gives_same_result(tmp_path):
    a = FakeSource(seed=3, crash_at=180)
    _, led_a, _ = run_bot(a, tmp_path, name="a.db")
    b = FakeSource(seed=3, crash_at=180)
    _, led_b, cfg = run_bot(b, tmp_path, stop_after=120, name="b.db")
    led_b.db.close()
    led2 = FxLedger(cfg.db_path)
    eng2 = FxEngine(cfg, b, led2)
    eng2.bootstrap()   # no-op on an existing ledger
    for d in b.days[30 + 120:]:
        b.t = d + timedelta(days=1)
        assert eng2.process_day(d)
    assert led2.get("equity") == pytest.approx(led_a.get("equity"), rel=1e-12)


def test_missing_close_waits_then_carries_on(tmp_path):
    src = FakeSource(n_days=120)
    gap_day = src.days[100]
    src.missing = {gap_day: ("USDZAR",)}
    eng, led, cfg = run_bot(src, tmp_path, stop_after=70)       # processes up to days[99]
    src.t = gap_day + timedelta(days=1)
    assert eng.process_day(gap_day) is False                    # waits
    assert led.get("last_day") == str(src.days[99])
    src.t = gap_day + timedelta(days=5)
    assert eng.process_day(gap_day) is True                     # gives up waiting
    d = led.daily()
    assert "USDZAR" in d.detail.iloc[-1]


def test_fresh_bot_starts_in_the_rules_stop_state(tmp_path):
    """Crash inside the bootstrap history: a bot started right after it must begin FLAT, like the backtest."""
    src = FakeSource(n_days=330, crash_at=200)
    cfg = FxConfig(db_path=str(tmp_path / "w.db"), commission_bps=0.5, history_days=10_000)
    ref_net, ref_shadow, stops = backtest_reference(src, cfg)
    first_stop_i = [i for i, d in enumerate(src.days) if pd.Timestamp(d, tz="UTC") + pd.Timedelta("1D") == stops[0]][0]
    boot = first_stop_i + 3                         # start the bot 2 days after the stop fired
    eng, led, _ = run_bot(src, tmp_path, boot_days=boot, stop_after=0, cfg=cfg)
    st = led.get("stop")
    assert st["inn"] is False and st["days_since_stop"] == 2
    src.t = src.days[boot] + timedelta(days=1)
    eng.process_day(src.days[boot])
    assert led.daily().in_market.iloc[-1] == 0 and pd.Series(led.get("live_pos")).abs().sum() == 0
