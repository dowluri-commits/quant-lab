# H004d: dollar-neutral FX carry with a drawdown stop (2026-12-16)

**Verdict: PASS on the pre-registered bar, but the benefit comes almost entirely from COVID.** Eligible for paper trading as the FX sleeve; treat the stop as crash insurance with a known cost.

## Rule
H004b (12 currencies, long top 2 / short bottom 2 by rate, dollar-neutral, 10% vol, 0.5% markup) plus:
- **Stop:** go flat when the book is ≥ 5% below its highest close of the last 20 trading days (never counting days before the latest re-entry).
- **Re-entry:** ≥ 10 trading days later, and only if every currency the book would be long is above its 20-day average.

## Results (Mar 2019 – Nov 2026)

| Variant | Sharpe pre-holdout | Sharpe (all) | CAGR | Max DD | Holdout | Stops | Time flat |
|---|---|---|---|---|---|---|---|
| **Stop 5%, cooldown 10 (deciding)** | **0.46** | 0.59 | +5% | **−14.8%** | **+16.8%** | 12 | 10% |
| Stop 4% | 0.37 | 0.56 | +5% | −17% | +20% | 18 | 16% |
| Stop 6% | 0.53 | 0.64 | +6% | −17% | +17% | 7 | 6% |
| Cooldown 5 | 0.37 | 0.51 | +5% | −15% | +17% | 13 | 9% |
| Cooldown 20 | 0.56 | 0.66 | +6% | −13% | +17% | 11 | 13% |
| No stop (H004b) | 0.42 | 0.54 | +5% | −20% | +18% | 0 | 0% |

Bar: Sharpe pre-holdout ≥ 0.4, MaxDD ≥ −15%, holdout ≥ 0. DSR 0.17 with 5 trials in the family.

## Where the benefit comes from

| Stop | Re-entry | Book return while flat |
|---|---|---|
| 2020-02-28 | 2020-04-30 | **−12.4%** (avoided) |
| 2025-04-05 | 2025-04-22 | −2.2% (avoided) |
| 2024-07-31 | 2024-08-16 | −0.6% (avoided) |
| 9 other stops | | +0.0% to +4.1% each (missed) |

- Losses avoided 15.2%, gains missed 15.1%: **net zero over the whole sample**.
- **COVID alone** avoided 12.4%: the stop fired on 28 Feb 2020 with the book down ~6.6%, and the rule kept it out until 30 April. In the tariff shock it fired on 5 April, after the first leg, and was flat half of the month.
- **Every other time** it cost money: the other 11 stops avoided 2.8% and missed 15.1%, about 1.6%/yr of insurance premium.
- Sensitivity is mixed: wider stop / longer cooldown pass, tighter stop / shorter cooldown fail. A tighter stop fires on ordinary dips and pays the premium more often.

## How to read it
The stop is not an edge; it's insurance against a slow-building carry crash like COVID, paid for in normal years. That is a reasonable trade for a strategy whose main risk is exactly that kind of crash, but one event can't prove it works. Your read on COVID was right in that the loss built over weeks and a simple rule could get out. It was wrong only if the expectation is that stops also help in normal times; here they don't.

## Next
Paper-trade the FX sleeve with this rule alongside crypto funding carry. Precondition: a broker with near-interbank swaps on MXN, ZAR, CHF and JPY.
