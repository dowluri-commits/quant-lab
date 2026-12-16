# 2026-12-16 · First baselines (H001, H002; H003 pending FX data)

> **Correction (later the same day):** the H001 trend rows below came from an engine with a no-trade band
> that was too wide (positions rarely closed). Corrected numbers are in `2026-12-16-h001b-regime.md` and
> `results/baselines.csv`: long/short Sharpe 0.65, MaxDD −29%; **long-only Sharpe 1.06, MaxDD −17%**,
> holdout +2%/yr. Carry (H002) did not use the band and is unchanged.

Data: Binance spot + USD-M perps, 1h, 16 pairs, 2020-01 → 2026-12-15.
In-sample < 2025-07-01 ≤ holdout. Parameters are pre-registered defaults, not tuned.
Reproduce: `python research/run_baselines.py` → `research/results/baselines.csv`.

## Results

| Strategy | CAGR | Vol | Sharpe | MaxDD | DSR | IS Sharpe | Holdout Sharpe | Cost drag/yr |
|---|---|---|---|---|---|---|---|---|
| BTC perp buy & hold | 16.3% | 60% | 0.56 | -79% | — | 0.89 | -1.17 | 0.0% (funding -11.5%/yr) |
| H001 trend long/short | 9.4% | 14% | 0.72 | -25% | 0.48 | 0.59 | 1.13 | 0.7% |
| H001 trend long-only | 10.7% | 12% | 0.94 | -16% | 0.70 | 1.19 | -0.34 | 0.2% |
| H002 carry 15/0 taker | 6.8% | 2.3% | 2.85 | -4.3% | 0.99 | 3.20 | 1.53 | 0.4% |
| H002 carry 15/0 maker | 7.1% | 2.3% | 2.94 | -4.2% | 1.00 | 3.30 | 1.96 | 0.2% |
| H002 carry 25/5 taker | 6.2% | 2.3% | 2.61 | -4.2% | 0.99 | 2.94 | n/a (flat) | 0.4% |

Year by year:
- Trend L/S: 2020 +13, 2021 +24, 2022 +6, 2023 −5, 2024 +10, 2025 −1, 2026 +22
- Trend long-only: 2020 +21, 2021 +34, 2022 −8, 2023 +17, 2024 +23, 2025 −2, 2026 −3
- Carry 15/0: 2020 +12, 2021 +28, 2022 0, 2023 +3, 2024 +7, 2025 0, 2026 0

Funding yield paid by longs (median across the 16 pairs, % of notional per year):
2020 16.8 · 2021 37.6 · 2022 −4.3 · 2023 7.4 · 2024 13.2 · 2025 2.8 · 2026 1.6

## Read-out

**H001 trend.** Neither variant passes the gate (DSR ≥ 0.90) yet.
- Long-only is the better risk asset: Sharpe 0.94, MaxDD −16% vs −79% for BTC. In the 2025–26 holdout BTC lost ~47%/yr and long-only lost ~3%. As a *crash-avoidance overlay* it already works.
- The short side helped in real bear markets (2022, 2026) and bled in chop (2023, 2025). That is the classic profile, and it points to a regime filter rather than dropping shorts.

**H002 carry.** The highest-quality return stream (Sharpe ~2.9, MaxDD −4%), but almost all P&L came from 2020–21 and 2024. Funding has compressed to ~2% in 2025–26, probably because ETF and synthetic-dollar products made the basis trade crowded. The strategy correctly sat out (holdout ≈ flat, no losses). Costs are not the problem (≤ 0.4%/yr). Opportunity is.

## Known biases (fix before trusting any number)
1. **Survivorship:** the universe is today's large caps. LUNA, FTT and other collapsed names are absent, which flatters long exposure. Fix: point-in-time universe from historical top-N by volume.
2. **Single venue:** Binance only. Carry opportunities differ across Bybit/OKX/Deribit.
3. **Fills:** hourly close-to-close at taker cost. Fine for daily trend. For carry, the two legs fill at slightly different prices: add a per-trade basis slippage.
4. **Carry margin risk not simulated:** a 0.75 notional short at ~3× margin can face liquidation in a squeeze (e.g. a +50% alt candle). Add mark-price stress and a margin buffer rule.
5. **Trial counting:** DSR uses n=4 with a default cross-trial variance. Keep counting honestly from here.

## Next tests (pre-register in HYPOTHESES.md first)
1. **H001b regime filter:** allow shorts only when BTC < 200d MA *and* < 50% of the universe is above its 100d MA. Allow longs at full size only when BTC > 200d MA.
2. **H002b excess carry:** enter on funding above the 10.95%/yr default (baseline) + round-trip cost amortised over the expected hold. Rank and take the top-K pairs, put idle cash in a USDT yield proxy, and add Bybit funding.
3. **Portfolio:** 70% carry risk + 30% trend long-only, risk-budgeted. The two streams should be close to uncorrelated: measure it.
