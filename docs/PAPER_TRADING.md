# Paper trading: H002 funding carry

A **shadow paper trader**: it reads live Binance public data (funding, mark prices, order
books) and simulates every fill by walking the real order book at that moment. No API keys,
no orders, no money at risk.

Why not the Binance testnet? Testnet prices, funding and liquidity are synthetic. This phase
exists to measure **execution quality and margin behaviour on the real market**, which only
live order books can show. A testnet/live executor plugs in behind the same interface later.

Strategy spec: `research/notes/2026-12-16-h002-stress.md` (H002-S).

## Setup (Windows, macOS or Linux)

Needs Python 3.11+ and an internet connection from a region Binance serves.

```bash
git clone https://github.com/dowluri-commits/quant-lab.git
cd quant-lab
python -m venv .venv
# Windows: .venv\Scripts\activate      macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt

python -m qlab.paper check     # connectivity + universe/signal preview; changes nothing
python -m qlab.paper run       # start the bot (Ctrl+C to stop; safe to restart any time)
```

Edit `configs/paper.toml` to change capital, leverage or thresholds. State lives in
`paper/state.db` (SQLite) and logs in `paper/bot.log`; both are git-ignored.

### Keeping it running
The bot polls every 5 minutes and runs its daily cycle at 00:05 UTC (05:35 IST / 04:05 Dubai).
It resumes cleanly after a restart, and the risk check uses the **mark-price high since the last
check**, so a laptop that sleeps overnight still detects a liquidation that happened meanwhile.
For an unattended setup:

- **macOS/Linux:** `nohup python -m qlab.paper run > /dev/null 2>&1 &`, or run it inside `tmux`.
- **Windows:** Task Scheduler → "At log on" → program `.venv\Scripts\python.exe`,
  arguments `-m qlab.paper run`, start in the repo folder.
- Disable sleep while it runs, or accept that cycles are delayed until the machine wakes.

## Daily routine

```bash
python -m qlab.paper report
```

shows equity, return, drawdown, the P&L split (funding / fees / basis), execution quality per
leg, recent round trips, open pairs with their distance to liquidation, and the current universe.

## What the bot does

| When | Action |
|---|---|
| First run of each month | Universe = top 16 USDT perps by 30-day volume (listed ≥ 200 days; stablecoins, indices and stock/commodity perps excluded) |
| Daily 00:05 UTC | Signal = funding paid in the last 72h, annualised. Enter > 15%, exit < 0%. Exit if a coin leaves the universe or loses its spot hedge |
| Daily 00:05 UTC | Margin top-up to target (1.5× ⇒ margin = 2/3 of perp notional); release margin above 1.5× target |
| Every 5 min | Credit funding to margin; check the mark-price high since the last check against the liquidation price; immediate top-up if mark rose > 40% since the last top-up |
| Cash short for a top-up | Close the lowest-signal pair(s) to free cash (logged as `trim`) |

Sizing: each of 16 slots gets `equity × (1 − 20% reserve) / 16`, split into spot notional and
perp margin. Fees: 0.10% spot, 0.05% perp (taker), plus slippage from the live book.

## Promotion KPIs (paper → live), judged after ≥ 3 months

| KPI | Pass |
|---|---|
| Pair one-way cost (slippage + fees) | ≤ 1.5 × model (18 bps) = 27 bps |
| Entry basis (spot vs perp fill) | average within ±10 bps |
| Liquidations | ≤ 1 per year pace, none unexplained |
| Equity drift vs backtest band | no unexplained P&L (report's basis residual stays small) |
| Uptime | daily cycle missed on < 5% of days |

P&L itself is **not** a KPI. Funding is near its lows in 2025–26, so expect roughly flat results.

## Known simplifications
- Fills are instantaneous book walks: no latency, queue position or partial fills.
- Funding is credited at the rate Binance actually paid (from its funding history), at the
  event's mark price.
- Liquidation is modelled as losing the whole isolated margin when the mark high crosses the
  liquidation price (flat 2% MMR). Real tiers are lower for majors, so this is conservative.
- The universe pre-filters the top 40 by 24h volume before the 30-day ranking (the backtest
  ranked all perps). Coins outside the top 40 by 24h volume rarely make the top 16 by 30-day volume.
