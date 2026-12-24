"""
Power of the frozen forward tests (idea 08). Written 2026-12-25, before any computation. Nothing is frozen or changed: the verdict rules of
frozen_breakout.py (n >= 100) and frozen_pit.py (n >= 200) stay as they are; this study only says what those verdicts can and cannot detect.

QUESTION: if the frozen breakout rule has a true mean edge of D points per trade, what is the probability that the forward test ACCEPTS at its
pre-registered size, and what is the smallest D detected with probability 0.8 (MDE80)?

DATA (read only): results/pit_universe_trades.csv, the 2 502 survivorship-free trades of run_pit_universe.py (mean +1.94 %, NEW coins +0.06 %,
point-in-time top 50, 2020-02 to 2026-11). These trades give the dispersion and the week clustering of trade returns; their mean is removed.

METHOD (fixed now):
 - Centre the returns: r0 = ret - mean(ret). An effect D is added: r = r0 + D.
 - One simulated forward sample of size n: draw whole calendar weeks of trades (week of t_in, with replacement) until n trades are reached;
   the last week is cut to give exactly n. This keeps the clustering of trades in the same week, as the real forward trades will have.
 - On each sample apply the bootstrap part of the frozen ACCEPT rule: mean > 0 AND week-block bootstrap (500 draws) 5th percentile of the mean > 0.
   REJECT = mean <= 0. The random-entry condition (p_random < 0.05) needs bars and is NOT simulated: the power found is therefore an UPPER bound.
 - Grid: n in {100, 200, 400, 800}; D in {0, 0.25, 0.5, 1.0, 1.5, 2.0, 3.0} points. 1 000 samples per cell. Seed 20261225.
 - MDE80(n): smallest D of a finer grid (step 0.1 point, 0 to 5) with P(accept) >= 0.8, found by the same simulation (1 000 samples per D).
 - Reference effects (from result files, not chosen): NEW coins +0.06, ALL point-in-time +1.94, earlier coin list (OLD) about +3.2,
   2018-2019 on other exchanges +1.66, Binance spot 2018-2019 +0.50.

PRE-REGISTERED OUTPUTS AND DECISIONS:
 P1 (report): table P(accept) and P(reject) by n and D; MDE80 for n = 100, 200, 400, 800; months needed for each n at the measured rates
    (point-in-time universe about 30 trades a month; 8 coins about 5 a month).
 P2 (check of the criterion): P(accept | D = 0) at n = 200. If > 0.10, the report says the bootstrap part of the rule is too lenient and the
    random-entry condition carries the control of false accepts.
 P3 (what a forward 'inconclusive' or 'reject' means): if P(accept | D = 1.0, n = 200) < 0.8, every report of the frozen_pit verdict at n = 200 must
    state that a non-accept does not exclude an edge of 1 point per trade (the MDE80 is given with it).
 P4 (extension, written before the data): if MDE80(200) > 1.0 point, a separate file frozen_pit_extension.py is written and committed BEFORE the
    frozen_pit forward sample reaches 100 trades. Same rule, same code, a second look at the smallest n of the grid with P(accept | D = 1.0) >= 0.8.
    The n = 200 verdict of frozen_pit.py stays the official first verdict; the extension is reported as a second, separate look. If MDE80(200) <= 1.0,
    no extension is written.
 Nothing else is decided from this study.

OUTPUT: results/forward_power.json.
"""
raise SystemExit("pre-registration only: the analysis code is written in a later commit")
