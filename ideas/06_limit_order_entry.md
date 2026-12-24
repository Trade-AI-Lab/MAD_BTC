# 06 - Entry by limit order instead of market order

**Status:** done 2026-12-25 (run_limit_entry.py, pre-registered in commit 5b786f7 before the run): no clear difference; skipping missed signals hurts (adverse selection). See RESEARCH_LOG. **Value:** medium-high. **Cost:** medium. **Overfitting risk:** low if the offset is fixed in advance.

## Question

Can the cost of entry be cut without losing the best trades?

## Why (measured, `run_exec_cost.py`, 1 659 trades, 50 perps, 2022-2026)

- Base Sharpe 1.06 (+2.03 %/trade after 0.1 %/side). Spread (Corwin-Schultz, likely overstated) 0.11 % entry,
  0.06 % exit; 5-min VWAP vs 4h open +0.07 % (p90 +0.6 %). Spread + 5-min fill -> Sharpe 0.94.
- With modelled impact: $100k per trade 0.79-0.87, $1M 0.48-0.71. Costs are the largest measured effect on the result.
- Binance perp fees: taker about 0.05 %, maker about 0.02 % (to verify for the account tier); the study uses 0.1 %/side.

## Risk

Adverse selection: a limit order below the open fills when the price goes down and misses the strongest breakouts,
which are the trades that make the mean. The test must count missed trades as missed, not as filled at the open.

## Method (proposal, to pre-register)

- 1-minute klines already cached (`data/exec1m/exec1m.pkl`: first 30 minutes of every entry and exit bar).
- Rule fixed before the run: limit at open - 0.5 x (CS half-spread), valid 30 minutes; if not filled, market order at
  minute 30 (variant A) or skip the trade (variant B). Two variants, both reported.
- Criteria: mean net per **signal** (missed trades count 0 in B) above the market-order baseline with week-block
  5th pct of the difference > 0; fill rate and mean of filled vs missed trades reported.
- Limit of the data: 1-minute bars give no queue position; a fill is assumed when the low touches the limit price minus
  one tick (optimistic), and a strict version (low below the limit) is reported too.

## Files

New: `run_limit_entry.py`, `results/limit_entry.json`.
