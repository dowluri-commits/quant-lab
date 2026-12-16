"""Paper bot tests against a fake exchange (no network)."""
from __future__ import annotations

import pytest

from qlab.paper import strategy as strat
from qlab.paper.broker import SimBroker, floor_step, walk
from qlab.paper.config import Config
from qlab.paper.engine import Engine
from qlab.paper.ledger import Ledger
from qlab.paper.market import FundingEvent, SymbolInfo

DAY, HOUR = 86_400_000, 3_600_000
T0 = 1_780_000_000_000  # some time in 2026, 00:10 UTC-ish (only differences matter)


class FakeMarket:
    def __init__(self, prices: dict[str, float], funding_8h: dict[str, float], spread_bps=2.0, depth=1e9):
        self.t = T0
        self.mark = dict(prices)
        self.spot = {s: p for s, p in prices.items()}
        self.funding_8h = dict(funding_8h)
        self.high = {}
        self.spread, self.depth = spread_bps / 1e4, depth

    def now_ms(self):
        return self.t

    def perp_symbols(self):
        return {s: SymbolInfo(s, 0.001, 5.0, T0 - 400 * DAY) for s in self.mark}

    def spot_symbols(self):
        return {s: SymbolInfo(s, 0.0001, 5.0) for s in self.spot}

    def perp_24h_quote_volume(self):
        return {s: 1e9 - i for i, s in enumerate(self.mark)}

    def perp_daily_quote_volume(self, symbol, days):
        return [1e9 - list(self.mark).index(symbol)] * days

    def funding_history(self, symbol, start_ms):
        first = T0 - 10 * DAY
        ev, t = [], first - first % (8 * HOUR)
        while t <= self.t:
            if t >= start_ms:
                ev.append(FundingEvent(t, self.funding_8h[symbol], self.mark[symbol]))
            t += 8 * HOUR
        return ev

    def marks(self):
        return dict(self.mark)

    def spot_mids(self):
        return dict(self.spot)

    def book(self, market, symbol):
        mid = self.spot[symbol] if market == "spot" else self.mark[symbol]
        h = mid * self.spread / 2
        return [(mid - h, self.depth)], [(mid + h, self.depth)]

    def mark_high_since(self, symbol, start_ms):
        return self.high.get(symbol, self.mark[symbol])

    def move(self, symbol, factor):
        self.mark[symbol] *= factor
        self.spot[symbol] *= factor


def make(tmp_path, funding=None, **cfg_kw):
    prices = {"AAAUSDT": 100.0, "BBBUSDT": 10.0, "CCCUSDT": 1.0}
    funding = funding or {"AAAUSDT": 0.0003, "BBBUSDT": 0.0002, "CCCUSDT": 0.00005}  # 33%, 22%, 5.5%/yr
    m = FakeMarket(prices, funding)
    cfg = Config(db_path=str(tmp_path / "s.db"), log_path=str(tmp_path / "b.log"), universe_size=3,
                 n_slots=3, **cfg_kw)
    led = Ledger(cfg.db_path)
    return Engine(cfg, m, led), m, led, cfg


# ---------------------------------------------------------------- pure logic
def test_spot_pair_mapping():
    spots = {"BTCUSDT", "PEPEUSDT"}
    assert strat.spot_pair_for("BTCUSDT", spots).scale == 1
    p = strat.spot_pair_for("1000PEPEUSDT", spots)
    assert (p.spot, p.scale) == ("PEPEUSDT", 1000)
    assert strat.spot_pair_for("XYZUSDT", spots) is None


def test_funding_signal_annualises_window():
    ev = [FundingEvent(T0 - k * 8 * HOUR, 0.0001, 1) for k in range(12)]  # 4 days of 0.01%/8h
    assert strat.funding_signal(ev, T0, 72) == pytest.approx(9 * 0.0001 * 365 / 3)  # 9 events in (T0-72h, T0]
    assert strat.funding_signal(ev[:3], T0, 72) is None  # history shorter than the window


def test_decide_hysteresis_and_slots():
    sig = {"A": 0.30, "B": 0.10, "C": 0.20, "D": -0.01}
    exits, entries = strat.decide({"B", "D"}, sig, {"A", "B", "C", "D"}, 0.15, 0.0, 2)
    assert exits == ["D"]               # B stays (>= exit) although below enter
    assert entries == ["A"]             # only one free slot, best signal first


def test_walk_and_floor_step():
    assert walk([(10, 1), (11, 1)], 1.5) == pytest.approx((10 + 5.5) / 1.5)
    assert walk([(10, 1)], 2) is None
    assert floor_step(1.23456, 0.01) == 1.23


# ---------------------------------------------------------------- engine
def test_daily_cycle_opens_rich_funding_pairs(tmp_path):
    eng, m, led, cfg = make(tmp_path)
    eng.daily_cycle(m.t)
    pos = led.positions()
    assert set(pos) == {"AAAUSDT", "BBBUSDT"}            # CCC 5.5%/yr < 15% entry
    p = pos["AAAUSDT"]
    assert p.margin == pytest.approx(cfg.margin_frac * p.qty * p.perp_entry)
    eq = eng.equity(m.marks(), m.spot_mids())
    assert cfg.capital_usdt * 0.995 < eq < cfg.capital_usdt   # only fees + half-spread lost


def test_hedged_price_move_leaves_equity_flat(tmp_path):
    eng, m, led, cfg = make(tmp_path)
    eng.daily_cycle(m.t)
    before = eng.equity(m.marks(), m.spot_mids())
    m.move("AAAUSDT", 1.30)
    m.move("BBBUSDT", 0.70)
    assert eng.equity(m.marks(), m.spot_mids()) == pytest.approx(before, rel=1e-3)


def test_funding_credited_once(tmp_path):
    eng, m, led, cfg = make(tmp_path)
    eng.daily_cycle(m.t)
    m.t += DAY
    eng.accrue_funding(m.t, force=True)
    eng.accrue_funding(m.t, force=True)  # idempotent
    n, total = led.db.execute("SELECT COUNT(*), SUM(amount) FROM funding").fetchone()
    p = led.positions()["AAAUSDT"]
    assert n == 6  # 3 payments/day x 2 pairs
    assert total > 0
    paid_aaa = led.db.execute("SELECT SUM(amount) FROM funding WHERE perp='AAAUSDT'").fetchone()[0]
    assert paid_aaa == pytest.approx(3 * 0.0003 * p.qty * 100.0)


def test_alarm_top_up(tmp_path):
    eng, m, led, cfg = make(tmp_path)
    eng.daily_cycle(m.t)
    cash0 = eng.cash
    m.move("AAAUSDT", 1.45)                  # +45% < liquidation (~+63% at 1.5x)
    m.t += HOUR
    eng.check_risk(m.t)
    p = led.positions()["AAAUSDT"]
    assert p.margin_balance(m.mark["AAAUSDT"]) == pytest.approx(cfg.margin_frac * p.qty * m.mark["AAAUSDT"])
    assert eng.cash < cash0
    assert led.db.execute("SELECT COUNT(*) FROM events WHERE kind='topup'").fetchone()[0] == 1


def test_liquidation_on_intraday_mark_high(tmp_path):
    eng, m, led, cfg = make(tmp_path)
    eng.daily_cycle(m.t)
    p = led.positions()["AAAUSDT"]
    m.high["AAAUSDT"] = p.liq_price(cfg.mmr) * 1.01   # wick through liquidation, close back at entry
    m.t += HOUR
    eng.check_risk(m.t)
    assert "AAAUSDT" not in led.positions()
    assert led.db.execute("SELECT COUNT(*) FROM events WHERE kind='liquidation'").fetchone()[0] == 1
    net = led.db.execute("SELECT net FROM round_trips WHERE perp='AAAUSDT'").fetchone()[0]
    assert net == pytest.approx(-p.margin, rel=0.02)   # margin lost, spot back at entry


def test_exit_when_funding_turns_negative(tmp_path):
    eng, m, led, cfg = make(tmp_path)
    eng.daily_cycle(m.t)
    m.funding_8h["BBBUSDT"] = -0.0001
    m.t += 4 * DAY
    eng.daily_cycle(m.t)
    assert "BBBUSDT" not in led.positions() and "AAAUSDT" in led.positions()


def test_accounting_identity_full_round_trip(tmp_path):
    """Cash after everything is closed - capital == sum of round-trip net P&L."""
    eng, m, led, cfg = make(tmp_path)
    eng.daily_cycle(m.t)
    m.t += 2 * DAY
    eng.accrue_funding(m.t, force=True)
    m.move("AAAUSDT", 1.2)
    m.spot["BBBUSDT"] *= 1.001                            # small basis move
    eng.check_risk(m.t)                                   # may top up / release
    for s in list(led.positions()):
        eng.close(s, "test", m.t)
    nets = led.db.execute("SELECT SUM(net) FROM round_trips").fetchone()[0]
    assert eng.cash - cfg.capital_usdt == pytest.approx(nets, abs=1e-6)


def test_resume_from_disk(tmp_path):
    eng, m, led, cfg = make(tmp_path)
    eng.daily_cycle(m.t)
    cash = eng.cash
    led.db.close()
    led2 = Ledger(cfg.db_path)
    eng2 = Engine(cfg, m, led2)
    assert set(led2.positions()) == {"AAAUSDT", "BBBUSDT"}
    assert eng2.cash == pytest.approx(cash)
    assert not eng2.cycle_due(m.t + HOUR)                # already cycled today


def test_example_config_loads():
    cfg = Config.load("configs/paper.toml")
    assert cfg.leverage == 1.5 and cfg.margin_frac == pytest.approx(2 / 3)
