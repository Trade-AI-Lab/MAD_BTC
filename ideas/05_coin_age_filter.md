# 05 - Coin age since listing as a condition

**Status:** closed 2026-12-25 (run_coin_age.py, pre-registered in commit ea8b398): step-2 trigger failed (T1, T2, T3 all false); young coins do better, not worse; nothing frozen. See RESEARCH_LOG. **Value:** medium. **Cost:** low.
**Overfitting risk:** high if judged on the 2020-2026 trades.

## Question

Is the gap between the earlier coin list (+3.2 %/trade) and coins never used before (+0.1 %) explained by coin
maturity? Newly listed perps often have pump-and-dump dynamics, which would make a breakout less informative.

## Why it is risky

The OLD-NEW comparison (+3.18 pts, 90 % [+1.15, +4.91], p 0.008) was made **after** seeing the result. The earlier list
was chosen by hand in 2026 among coins that did well, so "OLD" mixes age, size and selection. Any age threshold found
on these trades would be fitted to them.

## Proposal

1. Descriptive only, on the existing PIT trades: mean per trade by coin age at entry (< 6, 6-12, 12-24, > 24 months
   since first perp bar), and age vs OLD/NEW overlap. No verdict, labelled post hoc.
2. If, and only if, the pattern is monotone: **freeze** one rule chosen a priori (exclude coins listed less than
   12 months; 12 is fixed now, before step 1) and score it in the forward test of idea 01 against the unfiltered
   PIT rule. Verdict only from forward trades.

## Files

New: `run_coin_age.py` (descriptive), later `frozen_pit_age.py` if step 2 happens.
