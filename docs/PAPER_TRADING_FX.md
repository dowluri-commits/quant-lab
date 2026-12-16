# FX carry paper bot (H004d)

Paper-trades the dollar-neutral FX carry book with the drawdown stop, using **free data and no broker account**:
Dukascopy daily closes (bid/ask at the last minute of each UTC day) and FRED/OECD 3-month rates.
It runs the *same code* as the backtest (`qlab/strategies/fx_carry.py`); a test checks that the bot,
stepping one day at a time, reproduces the backtest on the same data, stop dates included.

## What it does each weekday
After a UTC day closes and Dukascopy publishes its file (usually a few hours later):
1. Marks the book to the close: price move + carry accrual (rate gap ÷ 260) − swap markup.
2. Ranks the 12 currencies (USD, EUR, GBP, JPY, AUD, CAD, CHF, NZD, NOK, SEK, MXN, ZAR) by 3-month rate,
   using each country's print from two months earlier. Long the top 2, short the bottom 2, dollar-neutral, 10% vol.
3. Runs the stop on a "shadow" book (the same strategy without the stop): flat when the shadow is 5% below
   its 20-day high; back in after ≥ 10 trading days once every long currency is above its 20-day average.
4. Trades through a 0.5% no-trade band. Fills at the close **bid/ask** + 0.5 bps commission, logged against
   the backtest's modelled cost.

On first start it replays the strategy over its history so it begins in the stop state the rule is in
(e.g. flat after a recent stop). If the laptop sleeps, it catches up day by day on the next run. A missing close is waited for up to
3 days, then that currency is held unchanged for the day.

## Run it
```bash
pip install -r requirements.txt
python -m qlab.paper_fx check     # data + rates reachable, today's target book; saves nothing
python -m qlab.paper_fx cycle     # first time: downloads ~400 days of history (slow, cached), then processes new closes
python -m qlab.paper_fx run       # leave running: polls hourly
python -m qlab.paper_fx report    # equity, P&L split, stop state, holdings, execution cost vs model
```
Settings: `configs/paper_fx.toml`. State: `paper/fx_state.db` (SQLite). Log: `paper/fx_bot.log`.
Needs `datafeed.dukascopy.com` and `fred.stlouisfed.org`.

Simplest schedule: run `cycle` once a day (e.g. 06:00 Dubai time, 02:00 UTC) from cron or Task Scheduler,
instead of leaving `run` open.

## Verified so far
- **Synthetic data:** the bot, stepping day by day, reproduces the vectorised backtest (300 days: −5.94% vs
  −5.96%, daily correlation 0.99999, identical stop dates). Tests: `tests/test_paper_fx.py`.
- **Real data replay** (`python scripts/replay_fx_bot.py`): Sep–Nov 2026 on downloaded Dukascopy closes and real
  FRED rates: bot −11.55% vs backtest −11.63%, daily correlation 1.0000; close-of-day costs 1.63 bps vs 2.02 modelled.
- **Not yet verified:** the live Dukascopy fetch of each new day. Dukascopy rate-limited the cloud sandbox
  this was built in, so the first `check` on your machine is the live test.

## What this paper phase can and can't tell you
- **Can:** that the pipeline works forward in time on data it has never seen; real daily close spreads vs
  the model; how often the stop fires; an out-of-sample track record.
- **Can't:** your broker's real **swap rates**, which decide whether this strategy works at all (at a 1%/yr
  markup the base strategy's Sharpe falls to ~0.3). Fills are at Dukascopy's close, not your broker's.
- **So, in parallel:** open a demo at the broker you'd use (one offering near-interbank swaps on MXN, ZAR,
  CHF, JPY) and record its swap rates for the 4 held currencies once a week. Set `swap_markup` in the config
  to the markup you observe. Connecting a broker for real fills is the next phase.

## How to judge it (after ≥ 3 months)
- Execution cost within 1.5× the model (report: "cost bps vs model").
- Live equity tracks the backtest of the same period (rerun `research/h004d_fx_carry_stop.py` on fresh data).
- Every stop/re-entry explained by the rule, none by data errors.
Expect small numbers: ~5%/yr at ~10% vol means a 3-month result within one standard deviation spans roughly −4% to +6%.
