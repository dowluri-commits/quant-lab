# Roadmap

## Phase 0: foundation (done 2026-12-16)
- [x] Crypto data: 16 liquid pairs, spot + USD-M perp 1h, funding, 2020→
- [~] FX data: 7 majors + XAUUSD, 1h bid/ask, 2019→ (downloader done; history fills incrementally, Dukascopy throttles)
- [x] Vectorised backtester (next-bar, turnover costs, carry), cost presets, DSR
- [x] Baselines for H001–H002 (H003 pending FX data) (see `research/notes/2026-12-16-baselines.md`)

## Phase 1: research depth (next)
- [x] H001 robustness (R1–R7): mechanically robust, but survivorship-inflated → not promoted (2026-12-16)
- [x] Point-in-time crypto universe (`qlab/universe.py`, 935 perps incl. delisted). **Use it for all new crypto tests.**
- [x] H002 carry re-run on the PIT universe: passes, survivorship-neutral (2026-12-16)
- [x] H002 liquidation stress test → 1.5× isolated + daily top-up (2026-12-16)
- [ ] Verify portfolio-margin collateral haircuts on the target venue (upgrade path to 2–3×)
- [ ] Cross-venue funding data (Bybit/OKX) to raise invested days
- [x] H001d trend on PIT top-5: fails (in-sample Sharpe 0.58 vs BTC 0.85); crypto trend closed as alpha, kept as overlay
- [ ] H002 v2: carry on the *excess* over the 10.95%/yr baseline funding; top-K ranking; add Bybit/OKX funding (needs data source reachable from runner)
- [x] H001 v2 regime filter (H001b): rejected
- [x] H003 FX + gold trend: rejected (Sharpe −0.30 after swap proxy; only gold positive) (2026-12-16)
- [x] H007 metals trend on unseen metals: rejected (basket Sharpe −0.04; only silver positive) (2026-12-16)
- [x] FX rates from FRED (`qlab/data/fred.py`) and FX carry (H004): pure carry passes marginally, but is a long-USD bet; carry + trend fails
- [x] Added NZD, NOK, SEK, MXN, ZAR (daily); dollar-neutral FX carry (H004b): fails MaxDD by 0.1 pp (COVID), otherwise passes
- [x] H004c crash-aware sizing: fails (pre-holdout Sharpe 0.33); H004 family closed
- [x] H004d drawdown stop: passes (pre-holdout Sharpe 0.46, MaxDD −14.8%), but the benefit is almost all COVID
- [x] FX carry paper bot (`qlab.paper_fx`, docs/PAPER_TRADING_FX.md): Dukascopy closes + FRED rates, no account needed
- [ ] Run it daily on your machine; in parallel record a demo broker's swap rates for MXN, ZAR, CHF, JPY
- [ ] Broker execution for the FX bot (OANDA/IBKR demo) once a broker is chosen
- [x] X001: crypto funding carry vs FX carry are uncorrelated, including in 6 stress windows (COVID not covered)
- [ ] Intraday FX: London-open breakout (H005) on 1m data, needs `fx --interval 1m` downloads on a faster connection
- [ ] Walk-forward harness: rolling re-fit, parameter-stability heatmaps
- [ ] Portfolio layer: combine strategies by risk budget; correlation monitoring

## Phase 2: paper trading (first candidate: H002 funding carry)
- [ ] Runner on a small always-on VPS (a non-US region; Binance/Bybit APIs geo-block some cloud regions)
- [ ] Crypto: Binance Futures testnet / Bybit testnet via `ccxt` sandbox mode
- [ ] FX: OANDA practice or IBKR paper API
- [ ] Journal every fill: expected vs. realised price → calibrates `costs.py`
- [x] H002 bot (sim mode): 1.5× short leg, daily 00:05 UTC top-up, +40% alarm, mark-high liquidation check, SQLite ledger, report (2026-12-16)
- [ ] Run H002 paper for ≥ 3 months on the user's machine; review KPIs in `docs/PAPER_TRADING.md`
- [ ] Testnet/live executor behind the same broker interface
- [ ] Daily P&L reconciliation and a drift alarm (live Sharpe vs. backtest band)

## Phase 3: live (small)
- [ ] Venue selection and licensing check (DFSA/SCA for FX, VARA for crypto)
- [ ] Start at 10–20% of the target risk, scale with realised Sharpe

## Promotion gates

| Gate | Requirement |
|---|---|
| Backtest → paper | ≥200 trades (or ≥5 yrs daily), Deflated Sharpe ≥ 0.90 with honest trial count, profitable with costs ×1.5, parameter ±20% stays profitable, works on ≥2/3 of related instruments, holdout Sharpe > 0 |
| Paper → live | ≥3 months, realised slippage within 1.5× model, live Sharpe inside backtest 90% band, no unexplained P&L |
| Live scale-up | 6 months live within band; max drawdown < 1.5× backtest max DD |
