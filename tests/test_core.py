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


def test_hysteresis():
    s = pd.DataFrame({"A": [0.1, 0.2, 0.1, -0.1, 0.1, np.nan]})
    assert hysteresis(s, enter=0.15, exit=0.0)["A"].tolist() == [0, 1, 1, 0, 0, 0]


def test_dukascopy_parser_ocLh_order():
    rec = struct.pack(">5if", 60, 110000, 110010, 109990, 110020, 5.0)  # t, O, C, L, H, vol
    df = parse_candles(lzma.compress(rec, format=lzma.FORMAT_ALONE), date(2024, 1, 2), 1e5)
    row = df.iloc[0]
    assert df.index[0] == pd.Timestamp("2024-01-02 00:01", tz="UTC")
    assert (row.open, row.high, row.low, row.close) == pytest.approx((1.1, 1.1002, 1.0999, 1.1001))
