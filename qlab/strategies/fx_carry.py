"""Dollar-neutral FX carry (H004b) with the H004d drawdown stop.

Shared by the research backtests (research/h004b_*, h004d_*) and the paper bot (qlab.paper_fx),
so both run exactly the same rules. Weights are fractions of equity in each currency vs USD
(+ = long the currency, - = short); USD itself never carries a weight.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

PPY = 260
# currency -> (Dukascopy pair, True if the pair is XXXUSD, i.e. price = USD value of 1 unit)
PAIRS = {"EUR": ("EURUSD", True), "GBP": ("GBPUSD", True), "JPY": ("USDJPY", False),
         "AUD": ("AUDUSD", True), "CAD": ("USDCAD", False), "CHF": ("USDCHF", False),
         "NZD": ("NZDUSD", True), "NOK": ("USDNOK", False), "SEK": ("USDSEK", False),
         "MXN": ("USDMXN", False), "ZAR": ("USDZAR", False)}
RATE_CC = {"USD": "US", "EUR": "EZ", "GBP": "GB", "JPY": "JP", "AUD": "AU", "CAD": "CA", "CHF": "CH",
           "NZD": "NZ", "NOK": "NO", "SEK": "SE", "MXN": "MX", "ZAR": "ZA"}


def usd_value(pair_mid: float, direct: bool) -> float:
    return pair_mid if direct else 1.0 / pair_mid


def target_weights(rates_t: pd.Series, rets_hist: pd.DataFrame, k: int = 2, target_vol: float = 0.10,
                   max_gross: float = 4.0, look: int = 60, long_look: int | None = None) -> pd.Series | None:
    """Weights decided at the last row of rets_hist. None = no position possible (not enough data).

    rates_t: usable rate (% p.a.) per currency incl. USD. rets_hist: daily currency returns vs USD,
    oldest first, ending at the decision day.
    """
    ccys = list(rets_hist.columns)

    def vol_over(L):
        win = rets_hist.iloc[-L:]
        v = win.std() * np.sqrt(PPY)
        return v.where((win.notna().sum() == L) & (len(win) == L))

    vol = vol_over(look)
    if long_look:
        vol = np.maximum(vol, vol_over(long_look))
    rt = rates_t.dropna()
    avail = [c for c in rt.index if c == "USD" or (c in ccys and np.isfinite(vol.get(c, np.nan)))]
    if len(avail) < 2 * k + 1:
        return None
    rk = rt[avail].sort_values()
    lo, hi = [c for c in rk.index[:k] if c != "USD"], [c for c in rk.index[-k:] if c != "USD"]
    if not hi or not lo:
        return None
    w = pd.Series(0.0, index=ccys)
    for side, names in ((1, hi), (-1, lo)):
        iv = 1 / vol[names]
        w[names] = side * iv / iv.sum() * 0.5          # each side = 0.5 gross notional -> net USD 0
    pv = 0.0
    for L in (look, long_look) if long_look else (look,):
        win = rets_hist.iloc[-L:]
        if len(win) < L:
            return None
        cov = win[ccys].fillna(0).cov().values * PPY
        pv = max(pv, float(np.sqrt(w.values @ cov @ w.values)))
    if pv > 0:
        w *= min(target_vol / pv, max_gross / w.abs().sum())
    return w


def weights(rates: pd.DataFrame, rets: pd.DataFrame, k: int = 2, target_vol: float = 0.10,
            max_gross: float = 4.0, look: int = 60, long_look: int | None = None) -> pd.DataFrame:
    """Backtest form: target weights for every day (0 where no position is possible)."""
    W = pd.DataFrame(0.0, index=rets.index, columns=rets.columns)
    for i, t in enumerate(rets.index):
        w = target_weights(rates.loc[t], rets.iloc[:i + 1], k, target_vol, max_gross, look, long_look)
        if w is not None:
            W.loc[t] = w
    return W


def buffer_step(cur: pd.Series, tgt: pd.Series, buffer: float = 0.005) -> pd.Series:
    """No-trade band; exits and sign flips always trade."""
    chg = (tgt - cur).abs() > buffer
    chg |= (tgt == 0) & (cur != 0)
    chg |= np.sign(tgt) != np.sign(cur)
    return cur.where(~chg, tgt)


def backtest(W, rets, carry, cost_bps, markup=0.005, cost_mult=1.0, buffer=0.005):
    """Daily P&L: price + carry - costs - markup. Weights decided at t earn t+1."""
    held = pd.DataFrame(0.0, index=W.index, columns=W.columns)
    cur = pd.Series(0.0, index=W.columns)
    for t in W.index:
        cur = buffer_step(cur, W.loc[t], buffer)
        held.loc[t] = cur
    pos = held.shift(1).fillna(0)
    price = (pos * rets.fillna(0)).sum(axis=1)
    carry_pnl = (pos * carry.fillna(0) / 100 / PPY).sum(axis=1)
    turn = held.diff().abs().fillna(held.abs())
    tc = (turn * cost_bps * cost_mult / 1e4).sum(axis=1)
    mk = pos.abs().sum(axis=1) * markup / PPY
    return price + carry_pnl - tc - mk, held, price, carry_pnl


@dataclass
class StopState:
    """H004d drawdown stop. Counters are in trading days (closes)."""
    inn: bool = True
    days_since_stop: int = 0
    days_since_reentry: int = 10**9     # "never re-entered" = no floor on the lookback

    def to_dict(self):
        return {"inn": self.inn, "days_since_stop": self.days_since_stop,
                "days_since_reentry": self.days_since_reentry}


def stop_step(st: StopState, shadow_eq: list[float] | np.ndarray, longs_above_ma: bool,
              stop: float = 0.05, cooldown: int = 10, look: int = 20) -> tuple[StopState, str | None]:
    """Advance the stop by one close. shadow_eq ends at today's close. Returns (state, event)."""
    st = StopState(st.inn, st.days_since_stop + 1, st.days_since_reentry + 1)
    if st.inn:
        n = min(look, st.days_since_reentry + 1)
        ref = max(shadow_eq[-n:])
        if shadow_eq[-1] / ref - 1 <= -stop:
            return StopState(False, 0, st.days_since_reentry), "stop"
    elif st.days_since_stop >= cooldown and longs_above_ma:
        return StopState(True, st.days_since_stop, 0), "reentry"
    return st, None


def gate(shadow: pd.Series, W: pd.DataFrame, vals: pd.DataFrame, stop=0.05, cooldown=10, look=20, sma=20):
    """Backtest form of the stop: 1 = in the market for weights decided at that close."""
    ma = vals.rolling(sma, min_periods=sma).mean()
    eq = (1 + shadow.fillna(0)).cumprod().to_numpy()
    mask, stops, st = pd.Series(1.0, index=W.index), [], StopState(days_since_reentry=0)
    for i, t in enumerate(W.index):
        longs = W.columns[W.loc[t] > 0]
        above = len(longs) > 0 and bool((vals.loc[t, longs] > ma.loc[t, longs]).all())
        st, ev = stop_step(st, eq[:i + 1], above, stop, cooldown, look)
        if ev == "stop":
            stops.append(t)
        mask.iloc[i] = 1.0 if st.inn else 0.0
    return mask, stops
