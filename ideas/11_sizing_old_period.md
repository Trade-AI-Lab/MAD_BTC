# 11 - Frozen sizing rule 1 on the 2017-2019 trades (period out-of-sample)

**Status:** done 2026-12-25 (pre-registered in f940600, code ff048cb): C1 ranking **rejected** (Spearman -0.05, AUC 0.48), C2 gain **rejected** (g1 -0.22 point); in 2018-2019 the order is reversed (rho -0.10). See RESEARCH_LOG.
**Value:** medium. **Cost:** low (trades and bars already on disk). **Overfitting risk:** none (no refit, criteria fixed before the run).

## Question

Idea 10 showed that the frozen sizing model (rule 1, `results/frozen_size.json`) ranks the trades of coins it never saw, but at the
same dates as its training trades (2020-2026). Does it rank the breakout trades of a period never used, 2017-01 to 2019-08,
on Bitfinex, Coinbase and Bitstamp (idea 03)?

## Population

- A (main): the 373 trades of idea 03 (`results/old_venues_trades.csv`, 33 coins), recomputed and checked equal.
- B (secondary, not a criterion): the 197 Binance spot trades 2018-01 to 2019-08 (`results/spot_old_trades.csv`). Not independent of A
  (190 trades of A are on coins of B during B's period); never pooled with A.

## Criteria (copied from the script header)

- C1 (main, ranking): Spearman rho of p and the trade return on A. **Confirmed** if rho > 0, week-block bootstrap 5th percentile > 0
  and shuffle p < 0.05 (2 000 permutations of p); **rejected** if rho <= 0; **inconclusive** otherwise.
- C2 (money gain): g1 = sum((w1 - mean w1) x ret) / n, week-block bootstrap and weight shuffle as in idea 10; same three outcomes.
- More than 10 % of A trades with a missing feature: both verdicts inconclusive (coverage). Seed 20261229.

## Power (estimate, written before the run)

n = 373, sd of A returns 24.6 points. C1: SE(rho) 0.052-0.062; P(detect rho 0.124) 0.64-0.77, P(detect 0.08) 0.36-0.46.
C2: expected g1 0.34 point, SE 0.22-0.41, P(detect) 0.21-0.46: an inconclusive C2 is the likely outcome and is no evidence against the rule.

## Limits

- 2017 dominates A (124 trades at +10.7 % per trade); A 2017 and A 2018-2019 are reported separately.
- Spot on other venues: thinner volume, no funding; the hour features use UTC bars on every venue.
- Nothing is frozen or changed; the forward test of `frozen_size.py` stays the decision test.

## Files

New: `src/meta_labeling/run_size_old.py`, `results/size_old.json`, `results/size_old_trades.csv`, `results/size_old_curves.csv`.
