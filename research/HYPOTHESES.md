# Hypothesis log

Write the entry **before** running the test. Never delete entries: failed ideas
are data, and the trial count feeds the Deflated Sharpe Ratio.

Status: `open` → `testing` → `rejected` | `parked` | `paper` | `live`

---

## H001: Crypto time-series trend (vol-targeted)
- **Status:** testing (baseline run 2026-12-16)
- **Mechanism:** leverage cycles and retail flow make crypto returns autocorrelated over 1–6 months.
- **Rules:** daily at 00:00 UTC on 16 Binance USD-M perps; signal = mean sign of log return over 10/20/40/80/160 days; each asset sized to 30% annual vol ÷ N; gross cap 2×; 2% no-trade band; taker costs; funding charged.
- **Variants tried:** long/short, long-only (trial count: 2)
- **2026-12-16 (fixed engine):** long-only Sharpe 1.06, MaxDD −17%, DSR 0.79 (n=4) / 0.88 (n=3), holdout +2%/yr vs BTC −47%/yr. Leading trend candidate; next: robustness (costs ×1.5, lookback ±20%, point-in-time universe).
- **Kill if:** Deflated Sharpe < 0.5 after a regime filter, or long-only ≤ buy-and-hold risk-adjusted.

## H001b: Crypto trend + market-regime filter
- **Status:** rejected 2026-12-16 (failed "beat both H001 variants"; long-only dominates; see `notes/2026-12-16-h001b-regime.md`)
- **Mechanism:** the H001 short side earns in real bear markets (2022, 2026) and bleeds in chop (2023, 2025). Crypto drawdowns are market-wide, so a market-level regime (BTC trend + breadth) should separate "real bear" from "chop" better than each coin's own signal.
- **Rules:** H001 long/short, unchanged, except that the per-asset signal is scaled before vol targeting:
  - `bull` = BTC daily close > its 200-day SMA
  - `breadth` = share of eligible coins whose close > their own 100-day SMA
  - long side × 1.0 if bull, else × 0.5
  - short side × 1.0 only if (not bull) AND breadth < 50%, else × 0
  - Regime unknown (warm-up) → longs × 0.5, shorts × 0
- **Pre-committed parameters:** 200d / 100d / 50% / 0.5. A stability grid (BTC MA 150/200/250 × breadth 40/50/60%) is reported but NOT used to pick parameters.
- **Trial count:** H001 family now 3 (L/S, long-only, regime).
- **Success:** beats both H001 variants on full-sample Sharpe AND MaxDD; holdout Sharpe > 0; ≥ 7/9 grid cells have Sharpe above H001 L/S (0.72).
- **Kill if:** the grid is unstable (result depends on one cell) or the gain comes from a single year.

## H001c: Crash-short sleeve (open, registered 2026-12-16, not yet run)
- **Mechanism:** H001b diagnostics: shorts earn only in deep, established bears (BTC > 20% below a *falling* 200d SMA) and lose at regime turns. Run shorts as a separate sleeve added to H001 long-only, not inside the core.
- **Rules:** H001 long-only core unchanged. Sleeve: short an asset only if its ensemble signal ≤ −0.6 (≥ 4 of 5 lookbacks negative) AND BTC's 200d SMA is falling (SMA today < SMA 20 days ago). Sleeve risk budget = 50% of the core's per-asset vol target.
- **Contamination:** the gating idea came from full-sample diagnostics that include the holdout. The holdout is NOT a clean test for H001c.
- **Trial count:** H001 family becomes 4.
- **Success (stricter because of contamination):** in-sample (< 2025-07) DSR ≥ 0.90 for core + sleeve; core + sleeve beats long-only alone on in-sample Sharpe AND MaxDD; sleeve gross P&L ≥ 0 in ≥ 4 of 6 in-sample years; ≥ 7/9 grid cells (slope window 10/20/40 × threshold −0.4/−0.6/−0.8) beat long-only. A pass goes straight to paper trading as the true out-of-sample test.

## H002: Perp funding carry (long spot / short perp)
- **Status:** testing (baseline run 2026-12-16)
- **Mechanism:** structural demand for leveraged longs keeps perp funding positive; the hedged short collects it.
- **Rules:** hourly; signal = trailing 72h realised funding annualised; enter > 15%, exit < 0% (hysteresis); fixed 1/16 capital slot per pair, 0.75 notional per leg; costs both legs.
- **Variants tried:** enter/exit 15/0 and 25/5, taker and maker (trial count: 4)
- **Kill if:** net return < cash yield on USDT/USDC over a full cycle.

## H003: FX + gold time-series trend
- **Status:** testing (baseline run 2026-12-16)
- **Mechanism:** slow central-bank cycles and macro flows trend; gold trends on real-rate and reserve-flow cycles.
- **Rules:** daily at 21:00 UTC mid; same ensemble signal as H001; 10% annual vol per asset ÷ N; gross cap 4×; cost = half median spread + 0.5 bps. **Swap not modelled yet.**
- **Variants tried:** 1
- **Kill if:** Sharpe < 0.3 after swap costs.

## H004: FX carry with trend filter (open)
- **Mechanism:** interest-rate differential risk premium; the trend filter avoids carry crashes (e.g. JPY unwinds).
- **Needs:** policy-rate / swap-point history.

## H005: London-open breakout, GBPUSD/EURUSD (open)
- **Mechanism:** liquidity arriving at 07:00–08:00 UTC resolves the Asia range directionally.
- **Needs:** 1m bid/ask data; test entry on the Asia-range break with ATR stops; costs from real spread at 07:00 UTC.

## H006: Crypto weekend / Asia-session mean reversion (open)
- **Mechanism:** thin liquidity causes overshoots that revert when Europe/US return.
- **Needs:** maker-only fills; 5m–15m bars.
