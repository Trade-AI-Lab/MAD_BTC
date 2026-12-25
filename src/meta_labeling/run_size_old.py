"""
Idea 11 - PRE-REGISTRATION (written 2026-12-25, before any computation of p or of the weights on these trades).
This header is the pre-registration: the code added below it later must not change it.

QUESTION: does the FROZEN sizing rule 1 (results/frozen_size.json, fixed 2026-12-23 on 1 657 trades of the 50 perpetuals, 2020-2026) rank the
breakout trades of a PERIOD never used (2017-01 to 2019-08), on other exchanges? Idea 10 tested new coins at the same dates as the training
trades; this tests a new period, new venues and, in part, new coins.
  rule 1: w1 = clip(p / base_rate, 0, 2), p = logistic model on the 11 entry features of run_size_pit.feat_table (OHLCV only), no refit;
          scaler, coefficients, intercept and base rate read from the JSON file. The model was fitted on the label ret > 0.

TRADES (unchanged, no new download):
 A (PRIMARY) Bitfinex, Coinbase, Bitstamp, 2017-01-01 to 2019-08-31: run_old_venues.load_venues / choice / events + btc_gate, as in idea 03;
   must equal results/old_venues_trades.csv (373 trades, 33 coins).
 B (secondary, not a criterion) Binance spot 2018-01-01 to 2019-08-31: run_spot_old.eligibility / events + btc_gate; must equal
   results/spot_old_trades.csv (197 trades). B is not independent of A (190 trades of A are on coins of B during B's period) and is never pooled with A.
 Features at the entry bar i_in on the rows of each series (bars without trade are absent, as for the events), with run_size_pit.feat_table,
 the function of idea 10, unchanged. sigma (rule 2) with run_size_pit.sigma_at.

PRE-REGISTERED CRITERIA, on A:
 C1 (main, ranking): rho = Spearman correlation of p and the net trade return. Week-block bootstrap (2 000 draws of the weeks of the entry time,
    rho recomputed on each draw) and shuffle p = share of 2 000 permutations of p with Spearman >= rho. 'confirmed' if rho > 0 AND bootstrap
    5th percentile > 0 AND shuffle p < 0.05; 'rejected' if rho <= 0; 'inconclusive' otherwise.
 C2 (money gain): g1 = sum((w1 - mean w1) * ret) / n, week-block bootstrap of the mean of (w1 - mean w1) * ret (stats_common.boot_mean) and
    weight shuffle (2 000) as in idea 10. Same three outcomes with g1 in place of rho.
 Missing values: trades with a missing feature are excluded and counted; if more than 10 % of A trades are excluded, both verdicts are
    'inconclusive (coverage)'.
 Seed 20261229.

REPORTED, NOT CRITERIA: the same numbers on B, on A 2017 alone and on A 2018-2019; AUC of p for ret > 0; win rate and mean return by fifth of p;
 mean and sd of p and w1, base rate of A; rule 2 (w2 = w1 * clip(sigma_median / sigma, 0, 2) / scale_c, results/frozen_size_vol.json) gain and
 shuffle p; equal-weight 4h portfolio over the eligible coins of A (as run_old_venues.portfolios, each trade scaled by its weight divided by the
 mean weight, so the mean exposure is the same) for equal weight, rule 1 and rule 2: Sharpe and the curves (results/size_old_curves.csv).

POWER (estimate, written before the run; the trade returns are known from idea 03, p is not): n = 373, sd of A returns 24.6 points (B 15.2).
 C1: SE(rho) about 0.052 (iid) to 0.062 (week clusters, x1.2). A true rho of 0.124 (Spearman on the NEW coins, idea 10) is detected with
    probability 0.64 to 0.77; a true 0.08 (Pearson corr 0.086 of the 50-perp walk-forward) with 0.36 to 0.46 (one-sided 5 %).
 C2: with sd(w1) 0.17 and corr 0.082 (idea 10), expected g1 = 0.082 x 0.17 x 24.6 = 0.34 point; SE 0.22 to 0.41 point -> probability 0.21 to 0.46.
 So C2 'inconclusive' is the most likely outcome even if the rule works; an inconclusive C2 is no evidence against the rule.

READING WRITTEN NOW: C1 confirmed -> the model's ranking holds in a period and on venues never used, not only on new coins at the training dates.
 C1 rejected -> the ranking seen on new coins does not carry to 2017-2019. 2017 dominates A (124 trades at +10.7 % per trade); the 2018-2019
 split is reported so the reader can see whether the result depends on 2017. Nothing is frozen or changed by this study; the forward test of
 frozen_size.py stays the decision test.
Usage: python run_size_old.py  -> results/size_old.json, results/size_old_trades.csv, results/size_old_curves.csv
"""
