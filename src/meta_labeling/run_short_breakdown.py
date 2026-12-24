"""
Symmetric short rule (breakdown) on the survivorship-free perpetuals (idea 04). Written 2026-12-25, before any computation or download.
Nothing is frozen by this study, no existing rule or file is changed.

QUESTION: does the exact mirror of the frozen breakout rule earn on the short side, after costs and funding? The long rule gives no trade in falling
markets (0 forward trades from 2026-10-25 to 2026-12-14, coins -37 % to -46 %); a short mirror would.

RULE (mirror, no new parameter): zb = (log c[t-1] - log c[t-1-k]) / (sigma * sqrt(k)), sigma = std of the 100 previous one-bar log returns, k = 12;
 signal at open t when zb first crosses BELOW -2.0 (zb[t-1] < -2 and not zb[t-2] < -2) AND volume[t-1] > 1.5 x mean of the 50 previous volumes;
 short at open t, cover at open t+24 (4h bars); one position per coin (no new signal while a position is open).
 Return net of costs: ret = (1 - FEE) - (1 + FEE) * o[t+24] / o[t], FEE = 0.1 % per side (sell at o[t], buy back at o[t+24]).
 The event code is a copy of run_breakout.breakout_events with the sign changed, in this file; run_breakout.py is not modified.

UNIVERSE (same as run_pit_universe.py, imported, unchanged): Binance USDT perpetuals of data/perp_pit, delisted included, point-in-time top 50 by mean
 quote volume of the 180 previous bars, monthly; trades whose entry month makes the coin eligible; 2020-02-01 to 2026-11-30.

FUNDING (same convention as run_pit_funding.py, sign reversed): the short RECEIVES rate x notional at each settlement s with t_in < s <= t_out
 (rate positive = longs pay shorts), constant notional. Net after funding = ret + sum of rates. The existing data/perp_pit/fund-*.pkl cover only the
 months of the long trades: the missing (coin, month) pairs are downloaded by a new file fetch_funding_short.py, same source and same politeness as
 fetch_funding_pit.py (3 threads, 0.25 s pause, stop on 403/418/429 and do not restart). Funding still missing counts as 0; the number of such trades
 is reported.

PRE-REGISTERED CRITERIA:
 S1 survives:     ALL trades: mean net after funding > 0 AND week-block bootstrap (2 000 draws) 5th percentile of the mean > 0, with >= 500 trades.
 S2 timing:       random short entries, same number per coin, drawn among that coin's bars in its eligible months whose exit exists (1 000 draws),
                  same cost and funding; p = share of random means >= observed mean; S2 true if p < 0.05.
 S3 independent:  NEW coins only (not in data/perp4h, as in run_pit_universe.py): mean net after funding > 0 AND week-block 5th percentile > 0.
 Verdict: 'confirmed' if S1, S2 and S3; 'weakened' if S1 and S2 only; 'not confirmed' otherwise (also if fewer than 500 trades).
 If 'confirmed', the only next step is a separate frozen forward test (new file); no parameter is changed on these trades.

REPORTED, NOT CRITERIA: result before funding; mean funding per trade; by year; 2022+ only; groups ALIVE / DEAD / OLD; BTC above or below its 50-day
 SMA (the frozen gate, mirrored: does the short earn only when BTC is below?); 0.2 % per side; correlation of the weekly sums with the long trades of
 results/pit_universe_trades.csv; equal-weight portfolio Sharpe of the short alone and of long + short against the long alone (same code as
 run_pit_universe.portfolio). One run, no variants of k, threshold, spike or holding period.

OUTPUT: results/short_breakdown.json, results/short_breakdown_trades.csv. Seed 20261225.
"""
raise SystemExit("pre-registration only: the analysis code is written in a later commit")
