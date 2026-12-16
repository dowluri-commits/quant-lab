# quant-lab

Research and paper-trading lab for **FX, metals and crypto** strategies, built to
compound over years: every idea is logged, tested with realistic costs, and
graduates to paper and then live trading only through fixed gates.

Trading context: Dubai-based, global venues (DFSA/SCA-regulated FX brokers,
VARA-licensed or global crypto venues). No personal tax drag, so the binding
constraints are spread, fees, funding and leverage caps.

## Layout

```
qlab/
  config.py              universes, data paths
  data/binance_vision.py crypto: spot + USD-M perp klines, funding (data.binance.vision archives)
  data/dukascopy.py      FX/gold: bid/ask candles, 1h (monthly files) or 1m (daily files)
  data/store.py          loaders: crypto_panel, funding_panel, load_fx
  costs.py               venue cost presets (fees, slippage, spread)
  backtest.py            vectorised engine: next-bar execution, turnover costs, carry/funding
  metrics.py             Sharpe/Sortino/MaxDD, Probabilistic & Deflated Sharpe
  strategies/            one module per hypothesis family
  universe.py            point-in-time universe (survivorship-free)
  paper/                 H002 paper bot: engine, simulated broker, SQLite ledger, report, CLI
research/
  HYPOTHESES.md          pre-registered hypothesis log (write BEFORE testing)
  run_baselines.py       reproducible baseline runs
  notes/                 dated research notes
  results/               small CSV outputs (tracked)
docs/ROADMAP.md          phases and promotion gates
tests/                   engine and parser tests
```

## Paper trading

The first strategy in paper trading is **H002 funding carry** (1.5× short leg, daily margin top-up).
It runs on your own machine with live Binance public data and simulated fills: see
[`docs/PAPER_TRADING.md`](docs/PAPER_TRADING.md).

The second is **H004d dollar-neutral FX carry** with its drawdown stop, on free Dukascopy closes and FRED rates
(no broker account): see [`docs/PAPER_TRADING_FX.md`](docs/PAPER_TRADING_FX.md) and `python -m qlab.paper_fx check`.

```bash
python -m qlab.paper check    # connectivity + preview
python -m qlab.paper run      # start the bot
python -m qlab.paper report   # P&L and execution quality
```

## Quick start

```bash
pip install -r requirements.txt
python scripts/update_data.py crypto      # ~3 min, 16 pairs, 2020→, 1h spot+perp+funding
python scripts/update_data.py fx          # 8 FX/gold pairs, 2019→, 1h bid/ask (slow: Dukascopy throttles)
python -m pytest -q
python research/run_baselines.py
```

Data lands in `data/` (git-ignored, re-downloadable; raw archives cached so updates are incremental).
Set `QLAB_DATA=/some/disk` to keep it elsewhere.

## Conventions (do not break these)

* All timestamps **UTC**, bars indexed by **close** time.
* `weights[t]` is decided with data up to bar `t` and earns bar `t+1`'s return.
* Perp funding: positive rate = longs pay. Carry is passed to the engine as "rate paid by a long".
* Costs are one-way bps per unit of turnover. FX spread comes from the actual bid/ask data.
* Annualise crypto on 365 days, FX on ~260.
* Data from `HOLDOUT_START` (currently 2025-07-01) is **never** used to choose parameters.

## Research process

1. Add a hypothesis to `research/HYPOTHESES.md`: mechanism, rules, parameters, kill criteria.
2. Test it on in-sample data; count every variant you try (`n_trials` feeds the Deflated Sharpe).
3. Look at the holdout once. Write a dated note in `research/notes/`.
4. Promote only through the gates in `docs/ROADMAP.md`.
