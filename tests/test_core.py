import lzma
import struct
from datetime import date

import numpy as np
import pandas as pd
import pytest

from qlab import backtest
from qlab.data.dukascopy import parse_candles
from qlab.strategies.funding_carry import hysteresis


def _idx(n):
    return pd.date_range("2024-01-01", periods=n, freq="D", tz="UTC")


def test_weights_earn_next_bar_return_only():
    idx = _idx(4)
    r = pd.DataFrame({"A": [0.0, 0.10, -0.05, 0.02]}, index=idx)
    w = pd.DataFrame({"A": [1.0, 1.0, 0.0, 0.0]}, index=idx)
    res = backtest.run(w, r, cost_bps=0)
    # w[0] earns r[1], w[1] earns r[2], w[2]=0 earns nothing.
    assert res.returns.tolist() == pytest.approx([0.0, 0.10, -0.05, 0.0])


def test_costs_charged_on_turnover():
    idx = _idx(3)
    r = pd.DataFrame({"A": [0.0, 0.0, 0.0]}, index=idx)
    w = pd.DataFrame({"A": [1.0, -1.0, -1.0]}, index=idx)
    res = backtest.run(w, r, cost_bps=10)
    assert res.costs.tolist() == pytest.approx([0.001, 0.002, 0.0])


def test_carry_paid_by_longs_received_by_shorts():
    idx = _idx(3)
    r = pd.DataFrame({"A": [0.0] * 3, "B": [0.0] * 3}, index=idx)
    w = pd.DataFrame({"A": [1.0] * 3, "B": [-1.0] * 3}, index=idx)
    c = pd.DataFrame({"A": [0.0, 0.001, 0.001], "B": [0.0, 0.001, 0.001]}, index=idx)
    res = backtest.run(w, r, cost_bps=0, carry=c)
    assert res.carry.tolist() == pytest.approx([0.0, 0.0, 0.0])  # long pays, short receives
    res = backtest.run(w[["A"]], r[["A"]], cost_bps=0, carry=c[["A"]])
    assert res.carry.tolist() == pytest.approx([0.0, -0.001, -0.001])


def test_buffer_suppresses_small_changes():
    idx = _idx(4)
    w = pd.DataFrame({"A": [0.50, 0.52, 0.48, 0.70]}, index=idx)
    out = backtest._apply_buffer(w, 0.05)
    assert out["A"].tolist() == pytest.approx([0.50, 0.50, 0.50, 0.70])


def test_buffer_always_honours_exits_and_flips():
    idx = _idx(4)
    # held 0.03 -> small change ignored -> exit to 0 honoured even though |dw| > band anyway
    w = pd.DataFrame({"A": [0.03, 0.025, 0.01, 0.0]}, index=idx)
    assert backtest._apply_buffer(w, 0.05)["A"].tolist() == pytest.approx([0.0, 0.0, 0.0, 0.0])
    w = pd.DataFrame({"A": [0.06, 0.05, 0.01, 0.0]}, index=idx)  # exit (0.01 -> 0) inside band
    assert backtest._apply_buffer(w, 0.05)["A"].tolist() == pytest.approx([0.06, 0.06, 0.06, 0.0])
    w = pd.DataFrame({"A": [0.06, 0.06, -0.01, -0.01]}, index=idx)  # small flip still trades
    assert backtest._apply_buffer(w, 0.05)["A"].tolist() == pytest.approx([0.06, 0.06, -0.01, -0.01])


def test_hysteresis():
    s = pd.DataFrame({"A": [0.1, 0.2, 0.1, -0.1, 0.1, np.nan]})
    assert hysteresis(s, enter=0.15, exit=0.0)["A"].tolist() == [0, 1, 1, 0, 0, 0]


def test_regime_scaling_rules():
    from qlab.strategies.trend import apply_regime, regime_scales
    idx = _idx(4)
    regime = pd.DataFrame({"bull": [1.0, 0.0, 0.0, np.nan], "breadth": [0.7, 0.6, 0.3, 0.2]}, index=idx)
    s = regime_scales(regime)
    assert s["long"].tolist() == [1.0, 0.5, 0.5, 0.5]   # warm-up treated as cautious
    assert s["short"].tolist() == [0.0, 0.0, 1.0, 0.0]  # shorts only in bear + weak breadth
    sig = pd.DataFrame({"A": [0.6, 0.6, -0.4, -0.4]}, index=idx)
    assert apply_regime(sig, s)["A"].tolist() == pytest.approx([0.6, 0.3, -0.4, 0.0])


def test_regime_has_no_lookahead():
    from qlab.strategies.trend import market_regime
    rng = np.random.default_rng(0)
    px = pd.DataFrame(np.exp(np.cumsum(rng.normal(0, 0.03, (400, 3)), axis=0)),
                      index=_idx(400), columns=["BTCUSDT", "B", "C"])
    full = market_regime(px)
    cut = market_regime(px.iloc[:300])
    pd.testing.assert_frame_equal(full.iloc[:300], cut)  # future data must not change the past


def test_dukascopy_parser_ocLh_order():
    rec = struct.pack(">5if", 60, 110000, 110010, 109990, 110020, 5.0)  # t, O, C, L, H, vol
    df = parse_candles(lzma.compress(rec, format=lzma.FORMAT_ALONE), date(2024, 1, 2), 1e5)
    row = df.iloc[0]
    assert df.index[0] == pd.Timestamp("2024-01-02 00:01", tz="UTC")
    assert (row.open, row.high, row.low, row.close) == pytest.approx((1.1, 1.1002, 1.0999, 1.1001))


def test_fred_usable_daily_lag_and_tz():
    import pandas as pd
    from qlab.data.fred import usable_daily
    m = pd.Series([1.0, 2.0, 3.0], index=pd.to_datetime(["2024-01-01", "2024-02-01", "2024-03-01"]))
    days = pd.date_range("2024-02-15", "2024-05-15", freq="D", tz="UTC")
    u = usable_daily(m, days, lag_months=2)
    assert pd.isna(u["2024-02-20"])                  # January's average not yet published
    assert u["2024-03-01"] == 1.0 and u["2024-03-31"] == 1.0
    assert u["2024-04-10"] == 2.0 and u["2024-05-15"] == 3.0
