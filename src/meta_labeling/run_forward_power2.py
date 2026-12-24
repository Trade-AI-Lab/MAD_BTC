"""
Power of two other forward measures (idea 09). Written 2026-12-25, before any computation. Nothing is frozen or changed by this study.

WHY: run_forward_power.py (idea 08) found that the frozen forward tests on raw trade returns cannot confirm a gain of the historical size
(trade sd 26.9 points; P(accept) 0.14 at n = 200 for the historical +1.94 %). The dispersion is dominated by a few very volatile coins.
QUESTION: would a forward test on (M1) volatility-scaled trade returns or (M2) the daily portfolio return reach 80 % power at a realistic gain
within 24 months?

DATA (read only): results/pit_universe_trades.csv (2 502 trades, point-in-time top 50, 2020-02 to 2026-11) and the 4h bars of data/perp_pit
through run_pit_universe.py (imported, unchanged).

MEASURES (fixed now):
 M1 scaled trade return: x = ret / (s * sqrt(24)), s = std of the 100 one-bar log returns ending at bar i_in - 1 (the sigma of the frozen zb signal,
    known at entry). Test form, as the frozen rule: ACCEPT if mean(x) > 0 AND week-block bootstrap (500 draws) 5th percentile of mean(x) > 0.
 M2 portfolio return: daily sum of the 4h returns of the equal-weight portfolio of run_pit_universe.portfolio (same code, cash 0 when flat).
    ACCEPT if mean daily return > 0 AND week-block bootstrap (500 draws) 5th percentile > 0.
    Known before the run (pit_universe.json): portfolio Sharpe 0.90 over 2020-2026 and 0.38 since 2022. Estimate by the normal formula: 80 % power at
    Sharpe 0.38 needs about ((1.645 + 0.84) / 0.38)^2 = 43 years. M2 is kept for completeness; its outcome is expected to be negative.

SIMULATION (same method as run_forward_power.py): centre the values, add an effect, draw whole calendar weeks with replacement until the size is
 reached (last week cut), apply the ACCEPT form. 1 000 samples per size. Adding an effect shifts every mean by the same amount, so one set of samples per
 size gives all effects (common random numbers). Seed 20261225. The random-entry condition is not simulated: powers are upper bounds.
 M1 sizes: n from 50 to 3 000 by 50. M2 sizes: T from 3 to 120 months by 3 (a month = 30.44 days of daily values).
 M2 effect: a shift of the mean daily return equal to S x sd(daily) / sqrt(365), S = annual Sharpe.

REFERENCE EFFECTS (computed by the script from the same data, fixed now): for M1, mean(x) on all trades and on trades since 2022-01-01;
 for M2, Sharpe of the daily portfolio over all days and since 2022-01-01. The DECISION uses the 2022+ value (the more recent and lower one).

PRE-REGISTERED OUTPUTS AND DECISIONS:
 Q1 (report): P(accept) by size at effect 0, at the all-period reference and at the 2022+ reference; n80 / T80 = smallest size with P(accept) >= 0.8 at
    each reference; months needed for M1 at the measured rate (trades per month of the 2 502 trades); for comparison the raw measure of idea 08.
 Q2 (validity): a measure is usable only if P(accept | effect 0) <= 0.10 at its n80 / T80.
 Q3 (freeze decision): a measure qualifies if it is usable and reaches 80 % power at its 2022+ reference within 24 months of forward data.
    If one or both qualify, ONE new forward test is frozen, on the measure with the shorter time (M1 if equal), in a separate new file written and
    committed after this study (frozen_pit_scaled.py for M1, frozen_pit_portfolio.py for M2), with its forward period starting at its own freeze time,
    the same rule and universe as frozen_pit.py, the same 5 % one-sided level, and reported as the 7th forward test of the project.
    If none qualifies, no test is frozen, and the project's next step is the closing decision (watch only, the rule is not traded; the weekly forward
    timer continues).
 Nothing else is decided from this study.

OUTPUT: results/forward_power2.json.
"""
raise SystemExit("pre-registration only: the analysis code is written in a later commit")
