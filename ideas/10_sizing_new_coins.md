# 10 - Frozen sizing rules on coins never used (coin out-of-sample)

**Status:** done 2026-12-25 (pre-registered in 86cb2f4, run after commit 4357e72): rule 1 confirmed on the NEW coins (gain +0.50 point, bootstrap 5th pct +0.20, shuffle p 0.002); rule 2 inconclusive (shuffle p 0.084); volatility factor not shown. Gain concentrated in few coins and in 2025-2026. See RESEARCH_LOG.
**Value:** medium. **Cost:** low (data already on disk). **Overfitting risk:** none (no refit, criteria fixed before the run).

## Question

The two frozen sizing rules were fitted on the trades of the 50 perpetuals. Do they rank the trades of coins they never saw?

- Rule 1 (`results/frozen_size.json`): w = clip(p / base_rate, 0, 2), logistic model on 11 entry features.
- Rule 2 (`results/frozen_size_vol.json`): w = clip(p / base_rate, 0, 2) x clip(m / sigma, 0, 2) / c.

## Population

The point-in-time breakout trades (`run_pit_universe.events()`, 2 502 trades, 2020-02 to 2026-11). Main test: the
1 017 trades of the 254 NEW coins (not in data/perp4h, so never used to fit anything). ALL and OLD are secondary.

## Criteria (copied from the script header)

- Gain per trade g = sum((w - mean w) x ret) / n. Week-block bootstrap (2 000 draws) and weight shuffle (2 000).
- Rule 1 on NEW: **confirmed** if g > 0, bootstrap 5th percentile > 0 and shuffle p < 0.05; **rejected** if g <= 0;
  **inconclusive** otherwise.
- Rule 2 on NEW: the same on g of the product weight. The volatility factor **adds** on new coins if g(rule 2) - g(rule 1) > 0
  and the week-block 5th percentile of this difference > 0; otherwise **not shown**.
- Trades with a missing feature or sigma are excluded and counted; if more than 10 % of NEW trades are excluded,
  the verdicts are marked inconclusive (coverage).

## Power (estimate, written before the run)

sd of NEW trade returns 0.353 (measured, idea pit universe); sd of the weights is unknown before the run. With sd(w) of
0.15 to 0.25, SE(g) is about 0.17 to 0.28 point, so a true gain of +0.37 point (rule 1 on the 50 perps) is detected with
probability about 0.37 to 0.70, a true +0.70 point (rule 2) about 0.75 to 0.98 (one-sided 5 %).

## Limits

- Same dates as the training trades (2020-2026): new coins, not a new period. A model that learned which periods were
  good could look right on new coins traded at the same dates. Control, reported but not a criterion: the gain of the
  weights minus their week mean (within-week ranking only).
- NEW coins have a mean of +0.06 %/trade (vs +3.2 % on OLD): sizing must rank trades of a population with no mean edge.
