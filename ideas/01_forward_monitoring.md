# 01 - Automatic forward scoring, and a forward test on the point-in-time top 50

**Status:** done 2026-12-24 (frozen_pit.json, freeze 2026-12-24 16:00 UTC; weekly command `python update_forward.py`; see RESEARCH_LOG). **Value:** high. **Cost:** low. **Overfitting risk:** none (no parameter is chosen).

## Question

Do the frozen rules earn money on bars that did not exist when they were frozen?

## Facts at 2026-12-24 (measured)

- Breakout rule frozen 2026-10-25 on 8 coins; needs 100 forward trades. History file: 0 trades at each update
  (last data bar 2026-12-14 12:00).
- The 0 is explained by the market, not by a bug: from the freeze to 2026-12-14 the 8 coins fell 37 % to 46 %;
  the highest zb is 2.13 (ETH, two bars, volume ratio 0.6-0.7, below the 1.5 spike). The rule does not fire in a falling market.
- Normal rate on the 8 coins: 529 trades before 2026-02-28 and 41 from 2026-02-28 to the freeze, about 5 per month.
  *Estimate:* 100 forward trades need about 18-20 months of normal market (mid-2028), more if the decline lasts.
- Sizing rules (frozen 2026-12-23, 50 perps) need 200 trades each; the gate needs 100 kept trades.

## Proposal

1. **One command** (`src/meta_labeling/update_forward.py`, new file) that appends new 4h bars for all needed coins
   (8 coins + 50 perps; polite download), then runs the five `frozen_*.py` scripts and writes one summary line per rule
   (n, mean, verdict) to `results/forward_summary.csv`. Run it weekly (cron or by hand).
2. **Freeze a sixth test: the frozen breakout on the point-in-time top 50 by volume** (exact rule of
   `run_pit_universe.py`: top 50 by mean quote volume of the 180 previous bars, >= 174 bars, monthly). Same rule,
   no new parameter. This universe gave about 2 502 trades over 2020-2026, about 30 per month: *estimate*
   200 forward trades in about 7-8 months of normal market, 2-3 times faster than the 8-coin test, and on the universe
   that matters after the survivorship study.
   Pre-registered verdict (proposal): mean net > 0 and week-block bootstrap 5th pct > 0 and random-entry p < 0.05 at
   n >= 200; reject if n >= 200 and mean <= 0.
3. Record a market-state line with each update (BTC return since freeze, share of bars with BTC > SMA50), so a long
   period with 0 trades is explained at once.

## Files

New: `update_forward.py`, `frozen_pit.py`, `results/frozen_pit.json`, `results/frozen_pit_history.csv`.
Untouched: all existing `frozen_*` files.

## Decision it informs

All of them: whether the breakout is kept, and which sizing rule (if any) is used.
