# 2026-12-16 · H007: metals trend on unseen metals — REJECTED

Pre-registered (incl. instrument and data addenda): `research/HYPOTHESES.md` (H007).
Reproduce: `python scripts/update_data.py fx --interval 1d --symbols XAGUSD XPTCMDUSD XPDCMDUSD`
then `python research/h007_metals_trend.py` → `research/results/h007_*.csv`.

## Setup
Silver (XAGUSD, spot), platinum and palladium (XPTCMDUSD / XPDCMDUSD, Dukascopy commodity CFDs). Daily
bars on UTC days (yearly day-candle files for 2019–2025 plus 2026 monthly hourly files), Mon–Fri. Same
rules as H003: 10/20/40/80/160 ensemble, 10% vol per metal ÷ N, gross cap 4×, cost = half the median
end-of-day spread + 0.5 bps (silver 6.9 bps, platinum/palladium ~13.9 bps one-way), 1%/yr swap proxy.
**Platinum and palladium history only starts in 2021-11 / 2021-07** (Dukascopy), so for 2019–2021 the
basket is effectively silver alone.

## Results

| Variant | CAGR | Vol | Sharpe | MaxDD | Holdout |
|---|---|---|---|---|---|
| No swap | −0.3% | 7.0% | −0.01 | −29% | +19.6% |
| **Swap 1%/yr (deciding)** | **−0.5%** | 7.0% | **−0.04** | **−29%** | **+19.4%** |
| Swap 2%/yr | −0.7% | 7.0% | −0.07 | −30% | +19.1% |
| Costs ×2, swap 1% | −1.9% | 7.0% | −0.25 | −35% | +17.8% |

Year by year (deciding): 2019 −3 · 2020 +7 · 2021 −5 · 2022 −3 · 2023 −6 · 2024 −8 · 2025 +13 · 2026 +3

Each metal alone (1% swap): **silver +0.24**, palladium −0.16, platinum −0.39.

**Verdict: rejected.** The basket Sharpe of −0.04 misses the 0.3 bar, and only 1 of 3 metals is positive alone (2 required).

## Data check
Nine daily moves above 15%, all on dates shared across metals: 2022-03-15 (palladium −15%, the Russia-spike
unwind), 2025-12-30 (Pt −16%, Pd −19%), 2026-01-31 (Ag −27%, Pt −18%, Pd −17%), 2026-02-06 (Ag −25%,
Pt −15%), 2026-02-07 (Ag +16%). Cross-metal, same-day moves after the 2025 run (silver +160%, platinum
+137% that year) are market events, not futures-roll artefacts, which would appear in one instrument at a time.

## Read-out
1. **The gold result from H003 does not generalise to other precious metals.** The strong holdout (+19%)
   is one regime, the 2025 metals mania. The trend book lost money in 5 of the 6 prior years (2020 was the only gain).
2. Platinum and palladium behave like industrial commodities: long range-bound or declining stretches with
   violent reversals. Silver sits in between (weakly positive).
3. **Gold-only trend stays unproven.** It cannot be tested cleanly on gold's own history, which has been
   seen. The honest path is to treat it as a paper-trading idea with a small allocation, or drop it.

## Caveats
- Shorter platinum/palladium history (about 5 years), and CFD instruments rather than spot.
- End-of-day spreads at 00:00 UTC are rollover-wide, so costs are conservative. But even before any costs
  the book's Sharpe is only +0.20 (CAGR +1.1%), and with costs halved plus the swap proxy it is +0.07.
  Cheaper execution would not lift it to the +0.3 bar.
- Daily close at 00:00 UTC rather than H003's 21:00 UTC (logged deviation).
