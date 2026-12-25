"""
Idea 10: the two FROZEN sizing rules applied unchanged to the point-in-time breakout trades, on coins never used to fit them.
  rule 1 (results/frozen_size.json):     w1 = clip(p / base_rate, 0, 2), p = logistic model fixed on 2026-12-23 (11 entry features, 1 657 trades of the 50 perpetuals)
  rule 2 (results/frozen_size_vol.json): w2 = w1 * clip(sigma_median / sigma, 0, 2) / scale_c, sigma = std of the 100 previous 4h log returns of the coin
No refit: the scaler, coefficients, base rate, sigma_median and scale_c are read from the two JSON files.
Trades: run_pit_universe.events() unchanged (frozen breakout k=12 H=24 zb>2 volume>1.5, top 50 point-in-time, 2020-02 to 2026-11; must equal results/pit_universe_trades.csv).
Features at the entry bar i_in on the point-in-time bars (data/binance/perp_pit, bars before 2026-12-01), computed as run_newdata_meta.build_events
(run_meta.features + zb, zb2) and sigma as run_volsize.sigma_at.

PRE-REGISTERED CRITERIA (written before any computation on these trades, 2026-12-25):
 Main population: NEW coins (not in data/perp4h, never used to fit anything), 1 017 trades. ALL and OLD are secondary.
 Gain per trade g = sum((w - mean w) * ret) / n. Week-block bootstrap of g (2 000 draws, weeks of the entry time) and weight shuffle
 p = share of 2 000 permutations of w with sum(perm * ret) / n >= sum(w * ret) / n. Seed 20261227.
 R1 rule 1 on NEW: 'confirmed' if g1 > 0 AND bootstrap 5th percentile > 0 AND shuffle p < 0.05; 'rejected' if g1 <= 0; 'inconclusive' otherwise.
 R2 rule 2 on NEW: same test on g2. The volatility factor 'adds' on new coins if g2 - g1 > 0 AND week-block 5th percentile of
    sum(((w2 - mean w2) - (w1 - mean w1)) * ret) / n > 0; 'not shown' otherwise.
 Missing values: trades with a missing feature or sigma are excluded from every population and counted; if more than 10 % of NEW trades
    are excluded, both verdicts are marked 'inconclusive (coverage)'.
 Reported, not criteria: the same numbers on ALL and OLD; by year; mean weight, corr(p, ret); 4h equal-weight portfolio Sharpe over eligible
    coins (as run_pit_universe.portfolio, each trade scaled by its weight) for equal, rule 1 and rule 2, full period and 2022+;
    within-week gain (w minus its week mean): if a verdict is 'confirmed' but the within-week gain <= 0, the gain may result from the time
    overlap with the training trades, not from the coins.
 Power (estimate): sd of NEW trade returns 0.353; with sd(w) 0.15-0.25, SE(g) 0.17-0.28 point: P(detect +0.37 point) 0.37-0.70, P(detect +0.70) 0.75-0.98.
 Limit: same dates as the training trades (new coins, not a new period). Nothing is frozen or changed by this study.
Usage: python run_size_pit.py  -> results/size_pit.json, results/size_pit_trades.csv, results/size_pit_years.csv
"""
