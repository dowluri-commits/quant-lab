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
- **2026-12-16 (fixed engine):** long-only Sharpe 1.06, MaxDD −17% on the fixed survivor list.
- **2026-12-16 (robustness, H001-R):** on a point-in-time universe, long-only Sharpe **0.45**, MaxDD −22% ≈ BTC Sharpe at a third of its drawdown. Survivorship-inflated before. Status: **parked** as a risk-overlay; alpha claim rejected.
- **Kill if:** Deflated Sharpe < 0.5 after a regime filter, or long-only ≤ buy-and-hold risk-adjusted.

## H001-R: Robustness checks for H001 long-only (registered 2026-12-16, before any run)
- **Result 2026-12-16: NOT PROMOTED.** R1–R5 pass; R6 fails narrowly (10/16); R7 fails decisively (PIT Sharpe 0.45 vs 1.06 on survivors). See `notes/2026-12-16-h001-robustness.md`.
Not new trials (nothing is selected from them), so the H001 family trial count stays 4. Base case:
H001 long-only on the fixed engine (Sharpe 1.06, MaxDD −17%). Pass bar per check:

| # | Check | Pass if |
|---|---|---|
| R1 | Costs ×1.5 and ×2 | ×1.5 Sharpe ≥ 0.80 (×2 is reported only) |
| R2 | Lookbacks ×0.8 and ×1.2; drop each lookback in turn | every variant Sharpe ≥ 0.80 |
| R3 | Rebalance hour 00/06/12/18 UTC | every hour Sharpe ≥ 0.80 |
| R4 | Vol span 15/30/60 days; target vol 20/30/40% | every variant Sharpe ≥ 0.80 |
| R5 | 200 random 8-coin subsets of the 16 | median Sharpe ≥ 0.80 and ≥ 80% of subsets > 0.50 |
| R6 | Per coin: trend vs buy & hold, single asset | trend Sharpe > buy & hold Sharpe on ≥ 2/3 of coins |
| R7 | **Point-in-time universe:** monthly top-16 USDT perps by trailing 30d quote volume, chosen from all 935 ever listed (dead coins included); stablecoins, indices and non-crypto excluded | Sharpe ≥ 0.80, MaxDD ≥ −25%, Sharpe > BTC buy & hold |

**Promote to paper** if R1–R7 all pass. R7 is the decisive check: if it fails, every crypto result here is survivorship-inflated.

## H001d: Trend on point-in-time crypto majors (registered 2026-12-16)
- **Mechanism:** R7 attribution: trend P&L concentrates in coins with persistent capital inflows (BTC, ETH, BNB, SOL, XRP); mid-cap churners whipsaw.
- **Rules:** H001 long-only, universe = monthly PIT top-5 by trailing 30d quote volume (`top_n_by_volume(n=5)`), all else unchanged.
- **Contamination:** idea derived from full-sample R7 attribution (holdout included).
- **Trial count:** H001 family becomes 5.
- **Success (strict):** in-sample (< 2025-07) Sharpe ≥ 0.80 AND > BTC buy & hold over the same window; MaxDD ≥ −25%; top-3/5/8 all > BTC buy & hold Sharpe; then paper trading as the true out-of-sample test.
- **Run addendum (2026-12-16, before running):** same data and engine as R7 (daily 00:00 UTC closes, perp taker costs, funding charged, 0.5% band, PIT membership from all 935 perps). All three conditions are judged on the window from the first trade to 2025-06-30: Sharpe, MaxDD and the top-3/5/8 comparison, each against BTC buy & hold (perp, funding charged) on the same days. DSR with n = 5. Full-sample and holdout (≥ 2025-07) are reported but contaminated.

- **Result (2026-12-16): FAIL on all four conditions.** In-sample (2020-08 → 2025-06) top-5 Sharpe 0.58 (bar 0.80, DSR 0.28) vs BTC buy & hold 0.85; MaxDD −27.4% (bar −25%). Top-3 0.97 beats BTC, but top-5 (0.58) and top-8 (0.48) don't, so the result hinges on one universe size. Holdout: top-5 −1%, top-3 −3% (BTC −60%).
- The volume top-5 is not "the majors": DOGE (853 days, −4.7%) and XRP (1,415 days, −3.0%) were the biggest losers; BTC +26.8%, ETH +17.1%, SOL +12.6% made the money. BNB was in the top 5 for only 306 days.
- **Crypto trend family closed as an alpha source (5 trials).** Long-only trend stays parked as a crash-protection overlay (drawdown ~−27% vs BTC −79%), not as a return engine.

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
- **Status 2026-12-16:** survives the PIT universe → **paper (pending)** at 1.5× short-leg leverage with daily top-up (H002-S); realistic ≈4.6%/yr long-run, regime-dependent (≈0% in 2025–26).

## H002-R: Funding carry on the point-in-time universe (registered 2026-12-16, before any run)
- **Result 2026-12-16: PASSES all 5 bars** (PIT taker: CAGR 7.0%, daily Sharpe 6.18, MaxDD −0.5%). Daily-vs-hourly validation failed as written (Sharpe at different sampling frequencies) and passes like-for-like (+16%). Promote to paper with conditions: see `notes/2026-12-16-h002-pit.md`.
- **Universe:** monthly PIT top-16 USDT perps by trailing 30d quote volume (same as H001-R R7: 935 perps incl. dead, TradFi excluded), and a Binance **spot** pair must exist with data that day (otherwise the trade is impossible).
- **Rules:** H002 unchanged (enter > 15%/yr trailing 3-day realised funding, exit < 0%, 1/16 fixed slot, 0.75 notional per leg, taker costs on both legs). Leaving the universe or delisting forces an exit.
- **Resolution:** daily bars (00:00 UTC) instead of hourly, to keep the 144-coin download small. Validated first on the fixed 16: daily must give Sharpe within ±25% and CAGR within 2 pp of the hourly result (2.85 / 6.8%).
- **Not trials:** taker vs maker reported, nothing selected; H002 family trial count stays 4.
- **Pass (promote to paper):** full-sample Sharpe ≥ 1.5; MaxDD ≥ −10%; CAGR ≥ 4% (cash-yield hurdle on stablecoins); holdout return ≥ 0; ≤ 50% of P&L from any single coin.
- **Diagnostics:** worst single-day pair loss (basis blowout), P&L from coins that later died, share of days invested.

## H002-S: Short-leg liquidation stress test (registered 2026-12-16, before any run)
- **Result 2026-12-16:** decision rule picks **1.5×** isolated with daily top-up (0.8 liq/yr, CAGR 4.6%, Sharpe 3.5, MaxDD −1.7%). The 3× H002-R book drops to ≈0% CAGR after liquidations. No-top-up fails at every leverage. Portfolio margin at 3× ≈ 5.9% if the assumed haircuts hold. See `notes/2026-12-16-h002-stress.md`.
- **Question:** how much leverage can the short perp leg run before liquidations eat the carry?
- **Setup:** H002-R PIT book (taker). Each held pair-day, the short's adverse excursion = day high ÷ reference − 1, using (a) **mark-price** highs (what Binance liquidates on) and (b) last-price highs (conservative wicks).
- **Margin policies:**
  - *Isolated, daily top-up*: margin reset to target at each 00:00 UTC; reference = prior close.
  - *Isolated, no top-up* (worst case): reference = entry price; margin erodes as price rises; resets after a liquidation.
  - *Portfolio/unified margin*: spot leg is collateral at haircut h (BTC/ETH 0.95, others 0.80, **assumed**; check venue tables before live). Liquidation when price multiple x > (1 + m) / (1 − h + mmr).
- **Liquidation threshold (isolated):** excursion > m − mmr, with m = 1/leverage, mmr = 2% (conservative across tiers).
- **Cost per liquidation event:** notional × [(high − close)/reference (unhedged retrace to the close re-hedge) + mmr + 1.25% liquidation fee] + perp re-entry taker cost.
- **Capital:** a slot holds spot N plus margin m·N, so N = slot / (1 + m); returns scale with N (current book: N = 0.75 at 3×).
- **Grid:** short-leg leverage 1×, 1.5×, 2×, 3×, 5×.
- **Decision rule (pre-committed):** paper-trade at the **highest leverage** whose mark-price, daily-top-up case has ≤ 1 liquidation per year across the book AND net CAGR ≥ 4% AND MaxDD ≥ −5%. Last-price and no-top-up cases are reported as stress, not used to pick.

## H003: FX + gold time-series trend
- **Status:** rejected 2026-12-16. Sharpe −0.30 after the 1% swap proxy (−0.12 at 0% swap), holdout −3.5%. All 6 FX pairs are negative; only gold is positive. See `notes/2026-12-16-h003-fx-trend.md`.
- **Mechanism:** slow central-bank cycles and macro flows trend; gold trends on real-rate and reserve-flow cycles.
- **Rules:** daily at 21:00 UTC mid; same ensemble signal as H001; 10% annual vol per asset ÷ N; gross cap 4×; cost = half median spread + 0.5 bps. **Swap not modelled yet.**
- **Variants tried:** 1
- **Kill if:** Sharpe < 0.3 after swap costs.
- **Run addendum (registered 2026-12-16, before the run):**
  - **Instruments:** 7, not 8. NZDUSD's download was cut off. Month-long gaps: USDJPY 2021-04, AUDUSD 2022-09, USDCAD 2019-01 (starts Feb 2019), USDCHF 2025-09. Gap days get no signal (weight 0), and the move across a gap is not earned. Note for the record: XAUUSD is gold, so this tests an FX + gold book.
  - **Swap:** no swap/rollover history is available, so a decision needs a swap-cost proxy: the net result after a flat **1%/yr on gross exposure** (a retail-markup-plus-adverse-carry assumption). Also reported: 0%, 0.5% and 2%. The 0.5% and 2% rows are not used to decide.
  - **Also reported (not deciding):** costs ×2; per-instrument contribution; holdout.
  - **Pass bar:** Sharpe ≥ 0.3 after the 1% swap proxy AND holdout return ≥ 0. A pass only earns H003 a proper swap-modelled re-test (policy-rate data), not paper trading.

## H007: Gold / precious-metals trend (registered 2026-12-16) — REJECTED 2026-12-16
- **Result:** basket Sharpe −0.04 after the 1% swap proxy; only silver positive alone (+0.24; Pt −0.39, Pd −0.16). Holdout +19% came from the 2025 metals mania alone. See `notes/2026-12-16-h007-metals-trend.md`.
- **Mechanism:** gold trends on slow real-rate and central-bank reserve flows, unlike G10 FX, which mean-reverts within ranges.
- **Contamination:** the idea came from H003's per-instrument split. Gold's own history is already seen (solo Sharpe +0.80). The test must use **unseen** instruments: XAGUSD, XPTUSD, XPDUSD (Dukascopy), same rules as H003, 1% swap proxy.
- **Success:** the metals ex-gold basket has Sharpe ≥ 0.3 after swap, and ≥ 2 of 3 metals positive on their own. Then paper.
- **Run addendum (registered 2026-12-16, before download):** Dukascopy names are XAGUSD (spot silver), **XPTCMDUSD and XPDCMDUSD** (commodity CFDs on platinum and palladium; XPTUSD/XPDUSD do not exist). Price ÷ 1000. Same H003 machinery: last hourly mid at or before 21:00 UTC, 10/20/40/80/160 ensemble, 10% vol per instrument ÷ N, gross cap 4×, cost = half measured spread + 0.5 bps, **1%/yr swap proxy deciding**. Data check before the backtest: flag any single-day move > 15% (possible futures-roll artefact); if found, report it and treat as a data question, not a result. Holdout (≥ 2025-07) is reported, but there is no separate holdout bar beyond the success criteria above. Trial count: 1.
- **Data deviation (registered before download):** Dukascopy hourly downloads were too slow (~30 s/file, ~5 h). Daily bars instead: yearly day-candle files for 2019–2025, plus 2026 monthly hourly files aggregated to the same days. **Daily close = 00:00 UTC (end of the UTC day), not 21:00 UTC as in H003.** Zero-volume (weekend/holiday) days are dropped. Cost = half the median end-of-day bid/ask spread + 0.5 bps (midnight spreads are wider than intraday, which makes it conservative). Everything else unchanged.

## H004: FX carry, with and without a trend filter (registered 2026-12-16, before any rate data was fetched)
- **Mechanism:** interest-rate differential risk premium (forward-rate bias); the trend filter avoids carry crashes (e.g. JPY unwinds).
- **Rates:** FRED/OECD 3-month interbank rates, monthly (`IR3TIB01{US,EZ,GB,JP,AU,CA,CH}M156N`). Fallback if a series has no data for any month from 2025-07 on: the immediate rate `IRSTCI01{CC}M156N`, else forward-fill and flag it. **No look-ahead:** month M's average becomes usable only from the first trading day of month M+2 (OECD publication lag).
- **Instruments:** the 6 USD pairs with data (EURUSD, GBPUSD, USDJPY, AUDUSD, USDCAD, USDCHF). Gold and NZD excluded.
- **Carry per pair** (long the pair): r_base − r_quote, e.g. EURUSD = r_EZ − r_US, USDJPY = r_US − r_JP.
- **Variant A, pure carry:** position = sign(carry) if |carry| ≥ 0.25%, else 0; each pair at 10% vol ÷ N (H003 sizing, gross cap 4×, 0.5% band).
- **Variant B, carry + trend:** as A, but hold only when the H003 ensemble trend signal has the same sign (> 0 for longs, < 0 for shorts), scaled by |trend|; otherwise flat.
- **P&L:** daily price return (last mid at or before 21:00 UTC) + carry accrual (position × carry ÷ 260 per weekday) − trading costs (H003 costs) − **broker swap markup 0.5%/yr on gross exposure** (deciding). 1%/yr is reported.
- **Trial count:** 2 (A, B). DSR with n = 2.
- **Pass (per variant):** Sharpe ≥ 0.4 after the 0.5% markup; holdout (≥ 2025-07) return ≥ 0; MaxDD ≥ −20%; no single pair > 60% of gross P&L (carry must not be one JPY bet in disguise).
- **Known regime caveat:** rates sat near zero in 2019–21 for EUR/JPY/CHF, so most carry signal is from 2022 on. Year-by-year results are reported.

- **Result (2026-12-16):** A (pure carry) **passes on the letter, marginally**: Sharpe 0.41 after 0.5% markup (bar 0.40), DSR 0.54, holdout +8.1%, MaxDD −8.9%, USDJPY 47% of positive P&L. B (carry + trend) **fails**: Sharpe 0.05, holdout −0.7%, USDJPY 69%.
- **Caveats found after the run (not used to change the verdict):** A is net long USD on 100% of days and has 0.90 correlation to an equal-weight long-USD basket, so in this sample it is mostly a dollar bet from one Fed hiking cycle. Sensitivity: markup 1% → 0.32, costs ×2 → 0.38, 3-month rate lag → 0.32, carry threshold 0/0.5/1% → 0.47/0.39/0.33. Not robust enough to paper trade as-is; the real test of carry is H004b.
- **Bug fixed before the reported run:** monthly rates (tz-naive) unioned with UTC days misordered silently, freezing every differential at its latest value. Fixed in `qlab/data/fred.py` with a test.

## H004b: Dollar-neutral FX carry (registered 2026-12-16, after seeing H004)
- **Mechanism:** same rate-differential premium, with the dollar bet removed, so the test isolates carry from USD direction.
- **Rule:** each day rank the 7 currencies (USD, EUR, GBP, JPY, AUD, CAD, CHF) by usable 3M rate; long the top 2, short the bottom 2, equal risk (10% vol), expressed through the USD pairs so USD exposure nets to ~0. Same costs, lag and 0.5% markup as H004.
- **Status of evidence:** designed after seeing H004's dollar beta, so the holdout is not clean for it. Bar: Sharpe ≥ 0.4 on pre-2025-07 data AND holdout ≥ 0; then paper trading is its out-of-sample test. Adding NZD (and more currencies: NOK, SEK, MXN, ZAR) via the FX downloader is the main upgrade; 7 currencies is a thin cross-section.

- **Run addendum (2026-12-16, before running; data downloaded, no returns looked at):**
  - **Universe:** 12 currencies: USD, EUR, GBP, JPY, AUD, CAD, CHF, NZD, NOK, SEK, MXN, ZAR. NZDUSD has a data gap in July 2026 (Dukascopy refused the file twice); those days are treated as missing.
  - **Common clock:** every pair's daily close is the last mid of the UTC day (00:00 UTC label). The original 6 are rebuilt from their hourly data; the 5 new ones come from Dukascopy's daily files. Each currency's price is its USD value (XXXUSD, or 1/USDXXX).
  - **Rates:** 3M interbank, usable from month M+2 (as H004). All 5 new countries have complete 3M series through 2026-11.
  - **Book:** rank the 12 by usable rate. Long the top 2, short the bottom 2. Non-USD legs sized by inverse 60-day vol, then each side rescaled to equal gross notional, so net USD exposure is 0. If USD lands in the top or bottom 2, its leg is simply absent. Whole book scaled to 10% vol using the trailing 60-day covariance; gross cap 4×; 0.5% no-trade band.
  - **P&L:** currency return + (r_ccy − r_USD)/260 per weekday − costs (median half-spread at the daily close + 0.5 bps) − 0.5%/yr markup on gross (deciding).
  - **Trial count:** 3 for the H004 family (A, B, this). DSR with n = 3.
  - **Pass:** Sharpe ≥ 0.4 on data before 2025-07-01 AND holdout ≥ 0 AND MaxDD ≥ −20%.
  - **Reported, not deciding:** markup 1%, costs ×2, top/bottom 3, correlation to the long-USD basket and to H004-A.

- **Result (2026-12-16): FAIL on MaxDD by 0.1 pp.** Sharpe before the holdout 0.42 (bar 0.40), DSR 0.32 (n = 3), holdout +17.6%, MaxDD −20.1% (bar −20%). Full-sample Sharpe 0.54, CAGR +5%, vol 11%.
- The drawdown is COVID: peak 2020-02-20, trough 2020-04-04, recovered 2022-04-09. The book ran 2.7× gross into the crash because 60-day vol was low; the next-worst drawdown (2025-04, tariff shock) was −16.8%.
- Earned almost entirely from carry (+57% gross) with price −2%: long MXN + ZAR, short CHF + JPY (and EUR in 2019–22) nearly the whole time. Net USD exposure 0.002, correlation −0.23 to the long-USD basket and +0.06 to H004-A. So it is a different return stream, but a near-fixed EM-vs-funders position: risk-on beta, not a rotating cross-section.
- Sensitivity (not deciding): markup 1% → pre-holdout 0.33; costs ×2 → 0.40; top/bottom 3 → 0.17.

## H004c: Dollar-neutral FX carry with crash-aware sizing (registered 2026-12-16, after seeing H004b; not run)
- **Why:** H004b failed only on the COVID drawdown, caused by sizing on a 60-day vol that was low going into the crash.
- **Change (one, fixed in advance):** size on max(60-day vol, 250-day vol) and cap gross at 2×. Everything else as H004b.
- **Evidence status:** designed after seeing H004b's drawdown, so no backtest can confirm it; the bar is pre-holdout Sharpe ≥ 0.4 and MaxDD ≥ −20%, then paper trading is the out-of-sample test. Trial count 4 for the H004 family.

- **Run addendum (2026-12-16, before running):** "size on max(60, 250-day vol)" applies twice: the inverse-vol leg weights and the book's 10% vol scaling (book vol = max of the 60-day and 250-day covariance estimates). Gross cap 2×. Deciding: 0.5% markup. Pass = Sharpe before 2025-07-01 ≥ 0.4 AND MaxDD ≥ −20% (whole sample). Holdout reported; it is not clean for H004c.

- **Result (2026-12-16): FAIL.** Sharpe before the holdout 0.33 (bar 0.40), MaxDD −18.7% (passes), holdout +8%, full-sample Sharpe 0.40. Gross going into COVID fell from 2.72× to 2.00×, which barely changed the drawdown: the crash was faster than any vol estimate. Same-window H004b scores 0.36 before the holdout, so H004b's 0.42 leaned on its extra 2019 months. **H004 family closed** (4 trials): FX carry here is a real but thin premium (Sharpe ~0.3–0.5) whose crash risk can't be sized away.

## H004d: Dollar-neutral FX carry with a drawdown stop (registered 2026-12-16, after seeing the COVID path; before running)
- **Why:** H004b's COVID loss built over six weeks (−8% by day 7, −20% at the bottom); the user's view is that a trader could have stepped aside. This turns that into a rule.
- **Base:** H004b exactly (12 currencies, long top 2 / short bottom 2 by rate, dollar-neutral, 10% vol on 60-day cov, gross cap 4×, 0.5% markup).
- **Stop:** the "shadow" book = H004b's returns, whether or not we are in. At each daily close, if shadow equity is ≥ 5% below its highest close of the last 20 trading days (but never counting days before the latest re-entry), go flat from the next day.
- **Re-entry:** at a close at least 10 trading days after the stop, if every currency the book would be long that day is above its 20-day average (in USD terms). Positions are rebuilt in full at that close; exits and re-entries pay normal one-way costs.
- **Trial count:** 5 for the H004 family. DSR with n = 5.
- **Pass:** Sharpe before 2025-07-01 ≥ 0.4 AND MaxDD ≥ −15% AND holdout ≥ 0. Because the rule was designed after seeing COVID, a pass means "worth paper trading", not "proven".
- **Reported, not deciding:** stop at 4% / 6%; cooldown 5 / 20 days; number of stops; return lost after stops vs avoided.

- **Result (2026-12-16): PASS on the letter, but it is a one-event rule.** Sharpe before the holdout 0.46 (bar 0.40), MaxDD −14.8% (bar −15%), holdout +16.8%; full-sample Sharpe 0.59 vs 0.54 unstopped. DSR 0.17 (n = 5).
- 12 stops in 7.7 years, flat 10% of the time. Losses avoided while flat 15.2%, gains missed 15.1%: net zero. COVID alone avoided 12.4% (flat 84% of 20 Feb – 10 Apr 2020); the other 11 stops avoided 2.8% and missed 15.1%. Outside COVID the stop is a ~1.6%/yr insurance premium.
- Neighbours: stop 6% → 0.53, cooldown 20 → 0.56 (pass); stop 4% → 0.37, cooldown 5 → 0.37 (fail). 3 of 5 settings pass.
- **Decision:** eligible for paper trading as the FX sleeve, with the stop treated as crash insurance with a known cost, not as alpha. Paper trading and the next real crash are its out-of-sample test.

## X001: Stress correlation, crypto funding carry (H002) vs dollar-neutral FX carry (registered 2026-12-16, before running)
- **Question:** do the two carry streams lose together in crises? If they do, combining them diversifies less than their normal-times correlation suggests.
- **Series:** H002 at the paper spec (1.5× short leg, isolated margin, daily top-up, mark-price liquidations), daily returns; FX carry = H004c if it passes, else H004b (deciding variant). Crypto weekend returns are summed into the following Monday; both on weekdays labelled by close.
- **Measures:** correlation of daily and weekly (Fri) returns over the overlap; correlation on days when either stream is in its worst 10%; each stream's return and their 50/50 risk-parity combination in fixed stress windows: COVID 2020-02-20..2020-04-03, crypto crash 2021-05-10..2021-06-30, Terra 2022-05-05..2022-06-30, FTX 2022-11-01..2022-11-30, yen-carry unwind 2024-07-25..2024-08-09, tariff shock 2025-04-01..2025-04-30, crypto liquidation cascade 2025-10-09..2025-10-17.
- **Read-out (decided in advance):** "diversifying" if weekly correlation < 0.3 AND the tail correlation < 0.3 AND in no more than 2 of the 7 windows do both lose more than 1% each.

- **Result (2026-12-16): DIVERSIFYING by the pre-set rule, with one big gap.** Overlap 2020-08-03..2026-11-30 (H002's point-in-time universe needs 200 days of history, so **COVID is not covered**; 6 of the 7 windows ran). Correlation daily +0.00, weekly +0.00, tail −0.13; no window where both lost >1%.
- Why: crypto funding carry is flat on 42% of days and was flat (0.0%) through Terra, FTX and the 2025 tariff shock, because funding goes negative in crashes and the strategy exits. FX carry lost 1.8–4.7% in those windows. The "diversification" is mostly crypto carry sitting in cash when FX carry is hurting.
- 50/50 risk parity (inverse 250-day vol): Sharpe 2.44, CAGR 4.9%, vol 1.9%, MaxDD −1.7%. By risk weights this is ~85–90% crypto carry; the FX sleeve contributes the years crypto funding was dead (2022–25).

## H005: London-open breakout, GBPUSD/EURUSD (open)
- **Mechanism:** liquidity arriving at 07:00–08:00 UTC resolves the Asia range directionally.
- **Needs:** 1m bid/ask data; test entry on the Asia-range break with ATR stops; costs from real spread at 07:00 UTC.

## H006: Crypto weekend / Asia-session mean reversion (open)
- **Mechanism:** thin liquidity causes overshoots that revert when Europe/US return.
- **Needs:** maker-only fills; 5m–15m bars.
