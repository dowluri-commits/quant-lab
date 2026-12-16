# H001d: long-only trend on the point-in-time top-5 crypto (2026-12-16)

**Verdict: FAIL on all four pre-registered conditions.** Restricting trend to the biggest coins does not rescue it. The crypto trend family is closed as a source of alpha after 5 trials.

## Setup
H001 long-only trend (5 lookbacks, vol-targeted, daily 00:00 UTC, perp taker costs + funding, 0.5% band). Universe = each month's top-5 USDT perps by trailing 30-day volume, chosen from all 935 ever listed. Judged in-sample: first trade 2020-08-01 to 2025-06-30.

## Results

| | IS Sharpe | IS CAGR | IS Max DD | Full Sharpe | Holdout return |
|---|---|---|---|---|---|
| **Top-5 (deciding)** | **0.58** | +7% | **−27.4%** | 0.46 | −1% |
| Top-3 | 0.97 | +14% | −28% | 0.76 | −3% |
| Top-8 | 0.48 | +5% | −28% | 0.41 | +1% |
| BTC buy & hold | 0.85 | +39% | −79% | 0.48 | −60% |

Bar: IS Sharpe ≥ 0.80 ✗, > BTC ✗, MaxDD ≥ −25% ✗, top-3/5/8 all > BTC ✗ (only top-3).

By year (top-5): 2020 +8%, 2021 +17%, 2022 −9%, 2023 +8%, 2024 +13%, 2025 −2%, 2026 −1%.

## Why
- **"Top-5 by volume" isn't "the majors".** The hypothesis came from R7's winners (BTC, ETH, BNB, SOL, XRP), but the volume ranking also pulls in DOGE (853 days, −4.7% of P&L), XRP (1,415 days, −3.0%), and a rotating cast of momentary hype coins (PEPE, ZEC, SUI, HYPE…). BNB was in the top 5 for only 306 days.
- **The profit is BTC (+26.8%), ETH (+17.1%) and SOL (+12.6%).** That's three coins, which is why top-3 looks good and top-5/8 don't. Choosing "top-3" now would be fitting the universe to the answer.
- **Risk-adjusted, it doesn't beat holding BTC** in-sample (0.58 vs 0.85). Its value is the drawdown: −27% vs −79%, and −1% vs −60% in the holdout.

## What stays
- Long-only trend remains a **crash-protection overlay**, not a return engine: roughly BTC-like risk-adjusted returns with a third of the drawdown.
- Not run, and not recommended: hand-picking BTC/ETH/SOL. It's the same result viewed with hindsight.
