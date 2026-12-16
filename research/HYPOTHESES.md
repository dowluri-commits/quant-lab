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
- **Kill if:** Deflated Sharpe < 0.5 after a regime filter, or long-only ≤ buy-and-hold risk-adjusted.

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
