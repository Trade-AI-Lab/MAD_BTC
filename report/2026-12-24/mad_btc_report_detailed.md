# MAD_BTC detailed record (AI twin of mad_btc_report_detailed.pdf)

Data cutoff 2026-12-24. One block per study, stable ids. Numbers are the values of the macros of the PDF. Source of truth: `report/2026-12-24/build_report.py` and `build_detail_{A,B,C,D}.py`; `studies_*.json` hold the registry.

## Study index

- `A01-baseline-bugs` First optimised runs and bugs of the baseline — **no information**: Bugs made the first results unreadable; the values called sane used a wrong annualisation. (decision: Results discarded; optimisation restarted on the full period (A02).)
- `A02-fullspan-wfo` Walk-forward on the full period, windows per timeframe — **kept**: Method kept (12/3 months for 1 hour, 18/6 for 4 hours); daily MAD dropped. (decision: Use these windows in all later studies.)
- `A03-regime-merton` Trend gate (ADX), Sharpe bug and Merton stress test — **negative**: The gate gives no reliable gain; the Sharpe function had a wrong annualisation, now fixed. (decision: Gate kept at this date as a component, dropped later with MAD as a whole; Sharpe annualised with the mean trade spacing.)
- `A04-neutral-band` Neutral band: three-way comparison — **negative**: The band does not improve the out-of-sample Sharpe. (decision: Band dropped.)
- `A05-volnorm-dsr` Volatility-normalised MAD and the Deflated Sharpe Ratio — **negative**: No configuration passes the DSR once the number of trials is counted. (decision: Keep the normalised signal as the base of later studies; no claim of edge.)
- `A06-meta-volnorm-mad` Meta-labeling of MAD trades: first model — **negative**: The veto model gives no stable gain over all trades. (decision: Pool the data across assets (A07).)
- `A07-meta-pooled` Pooled model with a permutation control — **negative**: A few 4-hour boosting cells are significant, a fragile lead; overall negative. (decision: Test a simple rule against the model (A08, A09).)
- `A08-regime-vs-ml` Simple regime rules against the model — **negative**: Simple regime rules do not beat all trades; the model is not needed. (decision: Look for a one-parameter rule (A09).)
- `A09-dz-rule` One-parameter rule on the entry jump dz — **hypothesis**: The rule improves the Sharpe at lookbacks 5, 10, 20 but the weekly DSR stays below the bar. (decision: Freeze the rule and test forward (A10).)
- `A10-ensemble-exposure-forward` Lookback ensemble, exposure-matched drawdown and frozen forward test — **frozen**: The value is return per unit of exposure, not lower drawdown; the forward test is too short to conclude. (decision: Keep the rule frozen; no change before enough forward data.)
- `A11-mad-velocity` MAD-Velocity — **no information**: No information: p-values above the threshold. (decision: Not pursued.)
- `A12-other-assets` MAD on other asset classes — **no information**: No class passes the control at the threshold; the count of small p-values is near chance. (decision: Not pursued.)
- `A13-literature-tsmom` Literature review and long-horizon trend — **hypothesis**: The 12-month signal beats MAD; futures alone are below alpha, overall near chance. (decision: Test on crypto (A14).)
- `A14-tsmom-crypto` 12-month signal on crypto — **no information**: No information on crypto at the threshold. (decision: Close the line.)
- `B01-breakout` MAD-free breakout: grid, robustness and freeze — **hypothesis**: All 12 variants positive net with random-entry p below the threshold; frozen rule passes the deflated Sharpe at 100 trials narrowly and fails at 300; no forward trade yet. (decision: Keep the frozen rule for the forward test; no money committed.)
- `B02-dz-dsr` Deflated Sharpe of the dz rule, corrected, and replication on SOL, XRP, LINK — **negative**: Weekly deflated Sharpe stays under the bar; the best lookback on the old coins is the worst on the new ones. (decision: dz filter dropped; MAD stays closed.)
- `B03-per-asset` Coin by coin against buy-and-hold — **hypothesis**: Mixed: the rule beats buy-and-hold on return for few coins, on drawdown for all, with a low exposure. (decision: No per-coin claim; drawdown gain is mostly exposure.)
- `B04-bh-lost` Breakout against buy-and-hold in the years buy-and-hold lost — **kept**: Rule positive and above buy-and-hold in the lost coin-years, below it in the gained ones; description, not proof. (decision: Use as a small overlay, not as proof of an edge.)
- `B05-wfo` Walk-forward choice of the breakout variant, and top-N averaging — **kept**: Edge survives a yearly re-choice on 12 variants; with 96 variants the deflated Sharpe falls below the bar. (decision: Do not widen the search; average the best few if refitting.)
- `B06-meta-veto` Model veto on the breakout trades — **dropped**: The neural network veto looked good on one seed set and not on three others; no model passes on 1-hour events. (decision: No model veto on the breakout.)
- `B07-market-state` Market-state gates — **hypothesis**: Trend gates keep better trades with random-veto p below the threshold, but the automatic yearly choice does worse than no gate. (decision: Freeze one gate for a forward test; no automatic selection.)
- `B08-freeze-gate` Freeze of the BTC above 50-day average gate — **frozen**: Frozen with baselines; no forward gated trade yet, state inconclusive. (decision: Wait for the pre-registered number of forward gated trades.)
- `B09-fifty-coins` The same study on 50 other coins — **hypothesis**: Breakout positive on the new coins; only the 50-day gate passes the week-block test, but not in the early period. (decision: Second universe, not second period; gate stays a hypothesis.)
- `B10-funding` Real funding of the perpetuals — **kept**: Sharpe and gate benefit stay positive with real and pay-only funding. (decision: Funding is not a reason to drop the rule; pay-only is the reference.)
- `B11-robustness` Robustness: walk-forward curves, stability in time and synthesis — **kept**: Breakout kept as watch-only, gate a hypothesis; second half weaker for nearly every strategy. (decision: Keep the breakout signal and the methods; drop MAD alone, model veto, dz and wide searches.)
- `C01-meta-sizing-50coins` Model on breakout trades of 50 coins: veto and position sizing — **hypothesis**: Veto unreliable; sizing by logistic or MLP gives a small gain that survives the week-block control but not the deflated Sharpe ratio; hypothesis only. (decision: Veto dropped as on the 8 coins; the proportional logistic sizing rule is frozen in C02.)
- `C02-freeze-size` Freeze of the model sizing rule — **frozen**: Rule 3 frozen on 2026-12-23; baseline gain in sample; no forward trade scored yet. (decision: Frozen and unchanged; no retuning before the forward verdict.)
- `C03-exec-costs` Execution costs — **kept**: Edge survives at small and medium size; impact sets the capacity, not the rule; impact is modelled, spread and latency are measured. (decision: Kept. Net is reported beside gross; the rule is usable up to a few million dollars of capital, not beyond tens of millions.)
- `C15-limit-entry` Entry by limit order instead of market order — **negative**: No clear difference against the market order (primary difference -0.02 point per signal); the signals that the limit misses are the best ones, so skipping them loses 0.6 point. (decision: Not adopted: the market order stays; a limit order must never skip a signal. Nothing frozen.)
- `C04-vol-control` Control: model sizing against plain volatility weighting — **hypothesis**: Volatility alone gives a Sharpe close to the model but is less significant; the two weights are almost independent; the product is best; hypothesis only. (decision: Hypothesis; the product is frozen as rule 4 in C05.)
- `C05-freeze-vol` Second frozen rule: model times volatility — **frozen**: Rule 4 frozen on 2026-12-23; baseline in sample; no forward trade scored yet. (decision: Frozen and unchanged.)
- `C06-vol-forecast` Does a better volatility forecast improve the volatility factor? — **no information**: Forecast is better in error but gives no sizing gain; every difference against the frozen sigma is small and not significant. (decision: Nothing changed; rule 4 keeps its frozen sigma.)
- `C07-rl-not-run` Reinforcement learning considered, not run — **dropped**: Not run: same small-sample problem as the logistic model; an earlier ablation in the quant_crypto project was negative. (decision: Dropped before any run; next, a new information source, then wait for the forward verdicts.)
- `C08-taker-volume` Aggressive taker buy volume as input — **no information**: No gain; none of the taker features differs from random features; signs of yearly correlations change. (decision: Dropped; no rule changed.)
- `C09-funding-oi` Funding and open interest as inputs — **hypothesis**: Funding: no information. Open interest has a negative rank correlation with the trade return in every year, but not through the model; a post hoc tilt on it is a hypothesis. (decision: Funding dropped; the OI tilt is frozen as rule 5 (C10).)
- `C10-freeze-oi` Third frozen rule: model times volatility times open-interest tilt — **frozen**: Rule 5 frozen on 2026-12-23; baseline gain in sample, chosen after the data; no forward trade scored yet. (decision: Frozen and unchanged; confidence lowered by C11.)
- `C11-oi-oos` Out-of-sample test of the OI tilt on 8 other coins — **negative**: Not confirmed: the correlation is much smaller than on the 50 coins and not significant; the tilt gain is not significant. (decision: Rule 5 stays frozen and is scored forward, with lower confidence.)
- `C12-top-trader` Top-trader long/short ratio on the 8 original coins — **no information**: No feature passes the corrected threshold; the largest correlation is small and not significant; no signal and no hint. (decision: Dropped; nothing frozen, no rule changed, not extended to the 50 coins.)
- `C13-ls-others` All-accounts and taker long/short ratios on the 8 original coins — **no information**: No feature passes the corrected threshold; no signal and no hint among four features. (decision: Dropped; not extended to the 50 coins.)
- `C14-state-freezes` State of the five freezes — **frozen**: Five rules frozen; no forward verdict can be given yet, so every verdict is pending. (decision: Frozen; no rule, threshold or script is changed before the forward verdicts.)
- `D01-pit-universe` Point-in-time universe with delisted coins — **negative**: Weakened (pre-registered rule): C1 true, C2 false; survivorship bias alive minus dead not material; gate confirmed; nothing frozen, no rule changed. (decision: Nothing frozen and no rule changed; earlier per-trade gains are read as inflated by the choice of coins; the BTC gate is kept.)
- `D02-selection-effect` Post hoc: coins of the earlier studies against new coins — **hypothesis**: Post hoc hypothesis: OLD coins beat NEW coins per trade with a bootstrap interval above zero, also from 2022 on (weak margin); delisting does not explain it; the mechanism is not tested. (decision: Kept as a hypothesis only; no freeze, no rule change.)
- `D03-volume-weighted` Volume-weighted portfolio on the point-in-time universe — **negative**: No gain (pre-registered V1): the Sharpe of volume weights is higher but its 5th percentile of the difference is below zero; volume carries no information on the trade return (V2); the gain is concentration on the two largest coins. (decision: Nothing frozen; no weighting adopted.)
- `D04-funding` Funding charged on the survivorship-free trades — **kept**: Holds (pre-registered F1 true, F2 not material): the mean net return stays positive with a 5th percentile above zero. The mean funding is dominated by a few extreme trades; the median and the trimmed mean are the figures to use, and both are small. The weakening of D01 (new coins about zero since 2022) is unchanged. (decision: Nothing frozen. Funding does not limit the rule on this universe.)
- `D05-spot2018` Frozen breakout on Binance spot, 2018-01 to 2019-08 — **no information**: Inconclusive (pre-registered): fewer trades than the 200 required; the mean is positive but its interval contains zero and the perpetual result; the random-entry p-value is above the 5 percent threshold; the sign changes between 2018 and 2019; the threshold was not changed after the result. (decision: Nothing frozen. Not evidence for or against an edge.)
- `D08-old-venues` Frozen breakout on 2017-2019 data of Bitfinex, Coinbase and Bitstamp — **no information**: Pre-registered verdict confirmed (373 trades, mean +4.66 percent, interval [+1.69, +7.60], random p < 0.001; gate not confirmed), but post hoc the gain is carried by 2017 (124 trades, +10.68 percent); 2018 and 2019 give +1.66 percent, interval [-1.55, +4.31], random p 0.10, the same picture as D05. Read as confirmed in 2017 and inconclusive afterwards; the median trade is +0.17 percent. (decision: Nothing frozen, no rule or threshold changed; the pre-registered word stays confirmed. No new reason to trust the rule in a market unlike 2017.)
- `D09-forward-power` Power of the frozen forward tests — **no information**: A measurement, not a pass or fail test: at n = 200 the probability of ACCEPT is 0.036 for a zero edge, 0.076 for one point and 0.144 for the historical +1.94 points; the smallest edge detected with probability 0.8 is above 5 points at n = 100 and 200, 4.4 at n = 400 and 3.2 at n = 800. P2 false, P3 true; P4 triggered but not applicable (estimate: about 8900 trades, 24 years). Power is an upper bound. (decision: Nothing frozen, no rule changed; every report of the frozen_pit verdict at n = 200 must say that a non-accept does not exclude an edge of one point per trade (P3); no second-look file is written (P4 not applicable).)
- `D10-short-breakdown` Mirror short rule (breakdown) on the point-in-time perpetuals — **negative**: Pre-registered verdict not confirmed (S1, S2, S3 false): 2262 trades, mean -0.84 percent after funding, interval [-2.49, +0.69]; random short entries give -0.33 percent and the rule is below them (p 0.915); NEW coins -0.52 percent. Funding costs the short 0.15 points per trade. Only 2022 and 2026 are positive. Portfolio Sharpe: short -0.05, long 0.90, long plus short 0.41. (decision: Idea closed; nothing frozen, no forward test, no rule changed. The short side does not add to the long rule on these trades.)
- `D11-forward-power2` Power of two other forward measures — **no information**: None qualifies: at the 2022+ effect M1 needs 2000 trades (64 months; power 0.40 at 24 months), the raw return never reaches 80 percent within 3000 trades, M2 not within 120 months (power 0.38). At the whole-period effect M1 needs 1550 trades (49 months) and M2 72 months. P(accept | 0) is 0.03 to 0.05. M1 usable, M2 not. Power is an upper bound. (decision: No seventh forward test frozen, nothing changed; next step is the closing decision: watch only, the rule is not traded, the weekly forward timer continues.)
- `D12-size-new-coins` Frozen sizing rules on coins never used — **confirmed**: Pre-registered on the new coins: rule 1 confirmed (g +0.50 point per trade, 5th percentile +0.20, shuffle p 0.002, within-week +0.40); rule 2 inconclusive (g +0.52, 5th percentile +0.04, shuffle p 0.084); volatility factor not shown (+0.02, 5th percentile -0.62). The money gain rests on few coins and on 2025-2026, and on the old coins it is near zero (+0.06). Same dates as the training trades: new coins, not a new period. (decision: No rule changed; the forward test of the frozen sizing rules stays the decision test.)
- `D13-size-old-period` Frozen sizing rule on a period never used (2017-2019) — **negative**: Pre-registered on set A: C1 rejected (Spearman rho -0.050, 5th percentile -0.127, AUC 0.478) and C2 rejected (g1 -0.22 point per trade, 5th percentile -0.63, shuffle p 0.835). In 2018-2019 the order is reversed (rho -0.098, interval -0.183 to -0.014); in 2017 rho is +0.051 with an interval across zero. Not a problem of power, because the estimate is negative. The model ranks coins (D12) but not periods. Rule 2 gains on set B (+1.36, shuffle p 0.002) but this is a reported number on a secondary set, not a criterion. (decision: Nothing frozen, no rule changed; the forward test of frozen_size.py stays the decision test and can fail even if D12 is right.)
- `D14-herc-bo8` The frozen 8-coin breakout against the HERC+PAMR book of quant_crypto and Bitcoin — **no information**: Descriptive. Backtest 2021-01-05 to 2026-07-16: book Sharpe 1.78 (log 1.69), CAGR 37.9 percent, max drawdown -30 percent; bo8 1.45 (1.39), 22.7 percent, -20 percent; Bitcoin 0.50 (0.21), 13.0 percent, -77 percent; daily correlation book-bo8 0.29, book-Bitcoin 0.58. Paper ledger: book -9.0 percent, bo8 +18.2 percent, Bitcoin -23.0 percent. After the bo8 freeze: bo8 -0.3 percent, book -9.0 percent, Bitcoin -40.3 percent. Neither backtest is out of sample; only the book after 2026-07-14 is genuine paper trading; the bo8 gain of the paper period predates its freeze; no combination was tested. (decision: Nothing frozen, no rule changed, no combination tested; the curves describe two strategies already studied and do not show that one is better.)
- `D06-forward` Forward tests and the forward procedure — **frozen**: Six rules frozen; forward trades 1 of 100 (8 coins), 0 of 100 kept (gate), 0 of 200 each (three sizing rules, top 50): every pre-registered verdict is inconclusive. The review of the procedure found four errors, fixed before any forward trade on the new universes; no baseline changed. (decision: Nothing accepted or rejected; no threshold changed. Tests continue by one weekly command. Time needed about 18 months (8 coins), 23 (gate), 8 to 9 (sizing), 6 to 7 (top 50) at historical rates.)
- `D07-vs-btc` Cumulative return of the frozen strategies against Bitcoin — **no information**: Descriptive: since 2019 the 8-coin breakout has a lower CAGR than Bitcoin (30.5 against 37.9 percent) but a drawdown of 21 against 77 percent; since 2022 Bitcoin gives 0.9 percent a year and the breakout 16.5. In the forward period the breakout lost 0.3 percent because it was mostly out of the market, which is not evidence of an edge. (decision: Nothing frozen, no rule changed; the curves are a summary, not a new test.)

# MAD and learning on MAD

This chapter follows one signal, the moving-average distance (MAD), from its first optimised runs of June 2026 to its tests on other asset classes of December 2026. The question is the same each time: does MAD, alone or helped by a filter or a model, give a return that is not explained by luck, by exposure or by the search that found it? The answer found in each study is negative or a hypothesis. The studies are given in the order in which they were run, not in the order of their importance. Studies A01 to A05 date from June 2026 and their result files are not kept: their numbers come from the research log and are marked (figure from the research log, no result file kept). Studies A06 to A14 use the result files of `src/meta_labeling/results` where they exist; a number that comes only from the log carries the same mark.

## First optimised runs and bugs of the baseline

**Verdict card.** Question: Do the first optimised runs of plain MAD, the ratio of two moving averages crossing one, say anything about its edge? Verdict: No information. Bugs made the first results unreadable: a daily study printed an information ratio of 26 946 and a Sharpe of 1 142. The values then called “sane” (from 1.11 to 1.63) used a wrong annualisation (study A03), so they are void too. Decision: Results discarded. Code repaired, and the optimisation restarted on the full period in study A02.

#### Question and why now.

The project asked whether the MAD signal of Avramov, Kaplanski and Subrahmanyam can make a robust strategy on crypto coins. Before any answer, the evaluation had to work: the file of results of the optimiser had no usable risk-adjusted metric, and some strategies of the code base crashed.

#### Data and protocol.

Daily, 4-hour and 1-hour bars of 6 coins, from 2018. MAD is the ratio of a short to a long moving average, computed on the open price, with parameters \(x\), \(y\), a ratio method and a TEMA smoothing, chosen by Optuna with a walk-forward score (information ratio against buy-and-hold). First repairs: the recorded Sharpe was a constant NaN in the walk-forward branch; the “envelop” strategy used the buy price on its sell side and crashed when saving; the price column of MAD was made explicit (open, to avoid look-ahead). Then 18 studies were launched (6 coins \(\times\) 3 timeframes), with 300 trials each, 5 folds, 12 months of training and 3 of validation. The Optuna files kept in `study/` (not versioned) are a later run of the same grid: 12 studies of 300 trials, the daily timeframe having been dropped (A02).

#### Pre-registered criteria.

None. This was a repair of the tool, with no hypothesis and no threshold written before the run. The text below must be read as a description of what the first output looked like.

#### Results.

The 18 studies finished without error, but the daily studies gave absurd values: the information ratio of DOT daily was about 26 946 and its Sharpe about 1 142. Folds had two or three trades and almost no variance, so the denominator of the ratio collapsed. The first reading called “trustworthy” five studies with a Sharpe from 1.11 to 1.63 (ADA daily, BTC daily, DOT 4 hours, ADA 4 hours, ADA 1 hour; values from the research log, no result file kept).

#### Doubts and controls.

The comparison was selective: the studies with a Sharpe near one were called trustworthy only because they looked plausible. No control (random signal, buy-and-hold at equal risk) was used. The information ratio and the Sharpe gave opposite signs for several configurations, which shows that the optimiser maximised the first and not the second.

#### What we got wrong.

We trusted the “sane” Sharpe values. A later check (A03) showed that the Sharpe function assumed one row per day while the table has one row per trade. The reading that the 1-hour and 4-hour studies were reliable and the daily ones not was right in spirit, but the numbers behind it were not.

#### Decision.

Bugs fixed (Sharpe, envelop, price column). All results of this run dropped. The method (walk-forward with an information-ratio objective) was kept for A02.

#### Open.

No result file of this run exists. It cannot be re-run on the same code, because the code was repaired afterwards.

## Walk-forward on the full period, windows per timeframe

**Verdict card.** Question: Does the walk-forward optimisation of study A01 cover the whole history, and are its windows long enough to give a trustworthy score? Verdict: No on both counts. It covered only 15 months of about 8 years. After the repair, 1-hour windows give 27 folds, 26 of them with enough trades; the daily timeframe gives none and is dropped. Decision: Method kept: full period, windows per timeframe, minimum of 5 trades per fold, information ratio clipped at 3. Daily bars dropped.

#### Question and why now.

The numbers of A01 came from a very short evaluation window. If the score used only the first months of the data, no conclusion about a strategy could be drawn from it.

#### Data and protocol.

The optimiser used 5 folds of 3 months of validation, which is 15 months from 2019-04 to 2020-07, in a history of about 8 years. The number of folds was removed so that folds roll to the end of the data. We measured, on BTC with \(x=10\), \(y=80\) and a TEMA, how many folds have at least 5 trades, for several window sizes (the fold counts below). The values are measured on this one parameter set only.

#### Pre-registered criteria.

None. The windows (12/3 months for 1 hour, 18/6 for 4 hours) were chosen after seeing the fold counts, so this is a design choice made on the data, not a test. The hardening of the objective (a fold with fewer than 5 trades is rejected, the information ratio is clipped at 3) was added after the absurd values of A01.

#### Results.

On 1 hour almost all folds are usable. On 4 hours, the first windows gave only 3 folds with enough trades. A longer window (18/6) gives 8 of 12, with a median of 5 trades per fold. Daily MAD crosses one about once per fold or less whatever the window, because its long average is too smooth.

#### Doubts and controls.

One coin and one parameter set decide the window sizes of all coins. A median of 5 trades per fold on 4 hours is at the limit of the rule, so the 4-hour scores stay noisy. No control against random signals exists yet.

#### What we got wrong.

Before this repair, all walk-forward scores of the project were computed on 15 months. Nobody had compared the covered period to the length of the data. Any statement made from those scores was about a short, thin early period.

#### Decision.

Kept. Full period (27 folds on 1 hour), windows per timeframe, minimum trades and clipping in the objective. Daily bars are dropped from the grid.

#### Open.

The windows are fitted to BTC and not tested on other coins. A fold needs at least 5 trades, but that number was chosen by hand.

## Trend gate (ADX), Sharpe bug and Merton stress test

**Verdict card.** Question: Does a trend-strength gate (ADX above 25) improve MAD, and does the best configuration of the walk-forward survive synthetic price paths? Verdict: Negative as a stand-alone strategy. The gate improves the median Sharpe of the search in 5 of 6 studies and the top decile in 6 of 6, but the best configurations beat buy-and-hold on a fraction of synthetic paths between 0.17 and 0.49, and a first table of Sharpe values was retracted. Decision: At this date the gate was kept as a component of the plain strategy; it was dropped later with MAD as a whole (A05 and the verdict of Part I). Merton test demoted from a selection gate to an optional tail-risk tool. Consistency-penalised objective adopted.

#### Question and why now.

Plain MAD crosses one all the time in a sideways market and loses fees. A gate that acts on a crossing only when ADX is above 25 removes some of these trades. At the same time the walk-forward score could pick lucky configurations, and a stress test on synthetic paths was available.

#### Data and protocol.

The gate adds two parameters (ADX window and threshold). A sanity check on BTC 4 hours from 2022-01 to 2023-06 (a hard window) used fixed parameters. Then plain and gated MAD were optimised with the walk-forward of A02 on BTC, ETH and BNB, in 1 hour and 4 hours, with 300 trials per study. We compare the median and the 90th percentile of the out-of-sample Sharpe over all finite trials of a study. The Merton jump-diffusion test simulates price paths and records the share of paths on which the strategy beats buy-and-hold (robustness), for the 10 best trials of each 4-hour gated study (the files of `study/` are not versioned).

#### Pre-registered criteria.

None. The comparison of medians was chosen after a first table was retracted. The Merton reading (low robustness means overfitting) was an interpretation made after seeing the values.

#### Results.

On the sanity window the gate removed some whipsaw trades. On the full period the gate gives a higher median Sharpe than plain MAD in 5 of 6 studies and a higher 90th percentile in 6 of 6 (Table [1](#tab:a03reg)); most medians stay close to zero. On Merton paths the best robustness of the top trials is 0.49 (BNB), 0.23 (BTC) and 0.17 (ETH). The Spearman correlation between the walk-forward score and the robustness over the 30 trials is \(-\)0.72: the best configurations on real history are not the best on synthetic paths.

<div id="tab:a03reg">

| Coin | Timeframe | Plain, median | Gate, median | Plain, p90 | Gate, p90 |
| :--- | :-------- | ------------: | -----------: | ---------: | --------: |

Median and 90th percentile of the out-of-sample Sharpe over the trials of each study (corrected Sharpe, from the research log, the files of this run are not kept). Plain MAD against the ADX gate.

</div>

#### Doubts and controls.

Medians and top deciles over trials are properties of a search, not performance of a strategy. Merton paths have independent increments, so a trend rule should score near one half by construction; part of the low robustness is a model artefact, not overfitting. Among the 10 best trials, 5, 5 and 10 (BNB, BTC, ETH) had a walk-forward score at the cap, and the best robustness among them is 0.17. The plain 1-day studies of the same folder have robustness near one half (BTC 0.46, ETH 0.52) but with scores of 13 or more, which are the degenerate values of A01.

#### What we got wrong.

The first version of the gate-against-plain table was retracted: the Sharpe function annualised with \(\sqrt{365}\) although the table has one row per trade, spaced by weeks. Values ran from \(-\)16 to \(+\)14; a BTC 4-hour fold read \(-\)13.5 and reads between \(-\)3 and \(+\)1 after the repair, which annualises with the mean spacing of the trades. The information ratio used for the optimisation was not affected. The “sane Sharpe” values of A01 were affected.

#### Decision.

The gate is an improvement component, not an edge. Merton is no longer a selection gate (model mismatch, and the walk-forward folds give the same warning more cheaply). The walk-forward objective is now the mean information ratio times the share of folds that beat buy-and-hold, with at least 3 valid folds; the best objective fell from the cap to about 0.0 to 0.5.

#### Open.

No stress test fits a trend rule (a bootstrap of blocks of real returns would). The Sharpe repair was not checked in other places that compute a Sharpe on trade rows.

## Neutral band: three-way comparison

**Verdict card.** Question: Does a neutral band around one (buy above one plus \(\delta\), sell below one minus \(\delta\)) remove the whipsaw of plain MAD, and which of plain, band and gate is best? Verdict: Negative. The band improves the median Sharpe of the search in 4 of 6 studies against 5 for the gate, but the medians stay small: a median above zero in 1 (plain), 2 (band) and 3 (gate) studies of 6. The band cuts trades and drawdown and lowers the final return. Decision: MAD declared nearly dead as a stand-alone strategy. Stop tuning variants; keep it only as a weak component of a combination.

#### Question and why now.

Plain MAD flips when the ratio wobbles around one. The band adds one parameter \(\delta\) and holds the position inside the band. The gate of A03 had been tried; the three variants had to be compared on the same data.

#### Data and protocol.

Same coins, timeframes and walk-forward as A03 (BTC, ETH, BNB; 1 hour and 4 hours). Studies of the band have 100 trials, studies of plain and gate have 300. The statistic is again the median and the 90th percentile of the out-of-sample Sharpe over trials. A mechanical check on ETH 4 hours with fixed parameters measured trades and drawdown.

#### Pre-registered criteria.

None written. The tally of wins against plain MAD was defined while looking at the table.

#### Results.

Mechanically the band does its job: on ETH 4 hours trades fall from 93 to between 51 and 65 and the maximum drawdown from 41.5 % to about 36 %, but the final return falls. Table [2](#tab:a04three) gives the three variants. The best median over all studies is 0.48 (band), 0.39 (plain) and 0.33 (gate); all are small.

<div id="tab:a04three">

| Coin | Timeframe | Plain, med. | Plain, p90 | Band, med. | Band, p90 | Gate, med. | Gate, p90 |
| :--- | :-------- | ----------: | ---------: | ---------: | --------: | ---------: | --------: |

Out-of-sample Sharpe over the trials of each study: median and 90th percentile, for plain MAD, the neutral band and the ADX gate (from the research log, no result file kept).

</div>

#### Doubts and controls.

The budgets differ (100 trials for the band, 300 for the others), so a median over trials is not comparable. A median over trials measures how good a random configuration is, not what the optimiser would deliver. The count of positive medians for the gate is 3 from the table as typed; the log gives 4 because it counts the ETH 1-hour median, which is zero at two decimals, as positive.

#### What we got wrong.

The verdict “MAD is nearly dead” was written before any test of significance. The correct statement at that time was “medians are small and no variant was tested against chance”. The Deflated Sharpe Ratio came in the next study.

#### Decision.

Dropped as a stand-alone strategy: the band lowers trades and drawdown, not the return. The gate stays the best of the three variants on the criteria used, but its edge is small.

#### Open.

Equal budgets and a test against random signals were not run. The idea to use MAD as a weak component of an ensemble was not tested in this chapter.

## Volatility-normalised MAD and the Deflated Sharpe Ratio

**Verdict card.** Question: Does a MAD with one parameter, normalised by volatility so that one rule transfers across coins, pass the Deflated Sharpe test? Verdict: Negative. The best configuration of every study has a Deflated Sharpe Ratio of at most 0.36, against a bar of 0.95; the best lookback varies from 18 to 59 across studies. Decision: Project closed on 2026-06-06 with a negative answer. Volatility normalisation kept as the right form of any later momentum signal.

#### Question and why now.

The raw MAD ratio is not scale-invariant, so the optimiser refits noise for every coin. Two remedies exist: normalise the signal by volatility and reduce the number of free parameters, which reduces selection bias. The Deflated Sharpe Ratio (DSR) of Bailey and López de Prado gives the probability that the true Sharpe is above zero after correcting for the number of trials.

#### Data and protocol.

The signal is \(z=(\mathrm{EMA}_L/\mathrm{EMA}_{4L}-1)/\sigma\), where \(\sigma\) is the standard deviation of the log returns over \(4L\) bars. Long when \(z\) crosses above \(+1\), exit when it crosses below \(-1\); the threshold of one is fixed. One parameter (\(L\)) is optimised, with 100 trials on 6 studies (BTC, ETH, BNB; 1 hour and 4 hours). The DSR counts 100 trials. Fee: 0.1 % per side.

#### Pre-registered criteria.

The bar of 0.95 is the usual level. The log does not show it written before the run, so this study is treated as not pre-registered. The trial count of 100 is the number of trials of each study.

#### Results.

In-sample, the same lookback (15) on all coins gave a Sharpe between 0.60 and 0.78: the scale-invariance works mechanically. On the walk-forward distribution, 2 studies of 6 have a positive median and the best median is 0.32. The text gives the DSR of the best configuration of each study: the maximum is 0.36 and the smallest are near zero.

#### Doubts and controls.

The DSR here is computed on trade rows. Overlapping trades make it too high (see A09), so the true values are not higher than the ones shown and the negative answer is, if anything, conservative. The number of 100 trials does not include the earlier variants (plain, band, gate), so selection bias is under-counted.

#### What we got wrong.

The in-sample result of one lookback on all coins looked like progress. Only the walk-forward and the DSR showed that it is not: the winning lookback still moves from 18 to 59 between studies.

#### Decision.

MAD has no stand-alone edge on crypto: no variant (plain, band, gate, volatility-normalised) passes the DSR bar. The project was closed on this answer on 2026-06-06. The validation stack (full-period walk-forward, consistency objective, corrected Sharpe, DSR) is the lasting product.

#### Open.

Whether a model or a rule on the trades of this MAD can add information (A06 onward). The study was not repeated with a DSR computed on weekly portfolio returns, which is the honest version.

## Meta-labeling of MAD trades: first model

**Verdict card.** Question: Can a model that predicts, from the entry features, whether a MAD trade will pay veto the bad trades? Verdict: Negative. The best Deflated Sharpe Ratio of the 48 cells is 0.20 against a bar of 0.95; the cells with a higher mean owe it to a few outliers (kurtosis 40 to 62). Decision: Model veto dropped for this first version. The sequence model was not run, because the simple models do not beat the rule.

#### Question and why now.

After the closure of June, the question was changed: MAD gives many trades, and some may be predictable. In meta-labeling (Lopez de Prado) a second model decides whether to take a trade of the primary rule. The primary rule is the volatility-normalised MAD of A05 with a lookback of 5, 10, 20 or 40 bars.

#### Data and protocol.

`run_meta.py`: BTC, ETH and BNB pooled, 1 hour and 4 hours. Primary rule: long when \(z\) crosses above zero, exit when it crosses below, fee 0.1 % per side. Models: logistic regression and gradient boosting, predicting a net-profitable trade from features at entry (\(z\), its change \(dz\), ADX, realised volatility, returns, volume, hour, gap). Expanding walk-forward on trades, training trades purged if they are not closed before the first test entry, with a 10-bar embargo. Veto thresholds from 0.50 to 0.60. DSR with 24 trials per timeframe.

#### Pre-registered criteria.

The grid, the bar of 0.95 and the trial count are in the code, but the log has no criterion written in an earlier entry: treat this study as not pre-registered. The rule that the sequence model earns a place only if boosting beats the unfiltered rule was written together with the result.

#### Results.

48 cells (Table [3](#tab:a06cells)). The number of kept trades per cell goes from 1 to 140 in the file (3–140 in the log). No cell is always better than the unfiltered rule. The cell with the highest mean, 4 hours, boosting, lookback 10, threshold 0.50, keeps trades with a mean of 7.9 % against 1.4 % for all trades (the log gives a nearby value), but the kurtosis is 40 to 62: a handful of outlier trades.

<div id="tab:a06cells">

| Timeframe | Model | Cells | Kept trades | Cells above unfiltered | Max DSR |
| :-------- | :---- | ----: | ----------: | ---------------------: | ------: |

Cells of `results.csv` (measured, out of sample): number of cells, range of kept trades, cells with a kept mean above the unfiltered mean, and best DSR.

</div>

#### Doubts and controls.

With very few kept trades per cell, a mean is not informative. No random-veto control was run in this first study. The module `classifier_ai` of the code base was checked and does not find entry points: it labels bars where the rule is already long, with a shuffled split, and its validation takes an argmax over a single output, so its predictions are always zero.

#### What we got wrong.

The higher mean of a few cells looked like a lead. It is a property of heavy tails, not of the filter.

#### Decision.

Dropped in this form. TSMixer (the sequence model) was not run: with 100 to 1000 trades per timeframe the sample does not support it.

#### Open.

Pool more assets to get more trades, and add a permutation control (study A07).

## Pooled model with a permutation control

**Verdict card.** Question: With a model trained on 5 assets pooled and a control by random veto, does the veto of MAD trades beat chance? Verdict: Negative, with one fragile lead. Of 33 cells, 7 have a permutation \(p\) below 0.05 (about 1.7 expected by chance), and the best DSR is 0.80 against 0.95. The lead is 4-hour boosting, lookback 5: it keeps 94 of 1 185 trades at a mean of 2.6 % against 0.07 %. Decision: Thread ended: the filter does not rescue MAD. The lead becomes a hypothesis tested in A08 and A09.

#### Question and why now.

A06 had too few trades per cell and no control. Pooling five coins gives more trades, and a random veto gives the answer to “is this better than chance?”

#### Data and protocol.

`run_meta_pooled.py`: BTC, ETH, BNB, ADA and DOT, one model per timeframe, events pooled and ordered in time, purged by timestamp with a 2-day embargo, lookbacks 5, 10 and 20, logistic and boosting, 33 cells. Control: a random veto with the same number of kept trades, 2000 draws. DSR with 18 trials per timeframe. Fee 0.1 % per side.

#### Pre-registered criteria.

The control, the trial count and the bar of 0.95 are part of the description of the run; no earlier entry of the log fixes them, so the study is not pre-registered. The threshold of \(p\) at 0.05 is the usual one. There was no criterion on the size of the effect.

#### Results.

On 1 hour there is nothing: the best DSR is 0.27 and the median permutation \(p\) is 0.36. On 4 hours boosting two cells stand out (Table [4](#tab:a07pool)): lookback 5 with a permutation \(p\) shown as 0.000 (no draw of 2000 did better) and a DSR of 0.80, lookback 10 with a \(p\) of 0.015 and a DSR of 0.44. In the file, 4 cells with \(p<0.05\) are 4-hour boosting and 3 are 1-hour cells with very few kept trades.

<div id="tab:a07pool">

| Timeframe | Model | Lookback | Threshold | Kept trades | Mean, all | Mean, kept | \(p\) | DSR |
| :-------- | :---- | -------: | --------: | ----------: | --------: | ---------: | ----: | --: |

Pooled 4-hour boosting cells of `results_pooled.csv` (measured, out of sample, net of fees). Means are per trade: all trades and kept trades. \(p\) is the permutation \(p\)-value; the DSR bar is 0.95.

</div>

#### Doubts and controls.

The lead is fragile: the median of the kept trades is negative (\(-\)0.9 % and \(-\)1.8 %), the win rate is only 30 % to 43 %, and the mean falls to +1.0 % to +1.5 % without the 3 best trades (figure from the research log, no result file kept). The five assets overlap in time, so the kept trades are not independent and the DSR is optimistic. The model seems to choose high-volatility trend phases where rare large winners occur: a regime filter, not entry timing.

#### What we got wrong.

The log says that all but one significant cell are 4-hour boosting. The file shows 4 of them in 4-hour boosting and 3 in 1 hour (with few kept trades). The statement was a rough summary; the counts above come from the file.

#### Decision.

Negative: the filter does not pass the bar. The 4-hour boosting lead is a hypothesis that the next study tests against simple rules.

#### Open.

No test on data unseen by the model, no cluster-aware inference by calendar week, no triple-barrier label.

## Simple regime rules against the model

**Verdict card.** Question: Is the boosting filter of A07 a regime filter, so that a simple rule on trend strength or volatility reproduces it? Verdict: No. ADX above 25 and a volatility rule do not reproduce the boosting model: on 4 hours, lookback 5, the Sharpe is \(-\)0.41 and \(-\)0.42, against 0.04 for all trades and 0.94 for boosting. The drawdown cut of boosting is mostly lower exposure. Decision: Regime hypothesis rejected for these two rules. The model uses the entry jump \(dz\): a one-parameter rule on \(dz\) is tested in A09.

#### Question and why now.

The log of A07 read the lead as a regime filter. If it were true, ADX or volatility alone should give the same gain without a model.

#### Data and protocol.

`run_regime_study.py` and `feature_importance.py`. Long entries of MAD on BTC, ETH, BNB, ADA and DOT, equal weight, fee 0.1 % per side, walk-forward out of sample from 2021. Rules compared: all trades, ADX above 25, a volatility rule (volatility above its long-run median), boosting (probability at least 0.50) and boosting with ADX. Controls: random vetoes with the same number of trades (median max drawdown and Sharpe), week-block bootstrap, permutation importance of the features.

#### Pre-registered criteria.

The log of A07 had written the next step before this run: “test the regime reading with a rule on the top features and compare; if a one-parameter rule matches boosting, drop the model”. The metrics (Sharpe, drawdown, random-veto percentile) were fixed in the code. The cells shown (4 hours, lookbacks 5, 10, 20) were chosen after A07, which is a selection effect.

#### Results.

Table [5](#tab:a08) shows that the two simple rules lower drawdown but not the Sharpe. Boosting reaches a Sharpe of 0.94 (lookback 5) and 1.05 (lookback 10) with a drawdown of \(-\)14 % and \(-\)13 %, while it is in the market only 16 % to 28 % of the time and keeps 53 to 100 trades. At lookback 20 it is worse than all trades (0.58 against 0.81). Random vetoes of the same size: boosting beats 99 % of them on the Sharpe, but only 68 % to 88 % on the drawdown. The week-block bootstrap gives a probability of 0.96 to 0.99 that the Sharpe is above that of all trades (figure from the research log, no result file kept). On 1 hour boosting keeps 2 %–7 % of trades and earns about zero (Sharpe 0.05 and \(-\)0.05).

<div id="tab:a08">

|      |   |    |    |   |    |    |   |    |    |
| :--- | -: | -: | -: | -: | -: | -: | -: | -: | -: |
| Rule |   |    |    |   |    |    |   |    |    |
|      | 5 | 10 | 20 | 5 | 10 | 20 | 5 | 10 | 20 |

Equal-weight portfolio of 5 assets, 4 hours, out of sample from 2021, net of fees (measured): Sharpe, maximum drawdown and share of time in the market, by MAD lookback.

</div>

#### Doubts and controls.

One out-of-sample path, assets overlapping in time, and a headline cell chosen after A07. The AUC of the model is only 0.59 to 0.63 on the last part of the sample. Permutation importance puts \(dz\) first (the jump of \(z\) on the entry bar), then the volume ratio and \(z\); ADX and realised volatility rank low. The model prefers sharp, high-volume crossings and not a trending or high-volatility regime.

#### What we got wrong.

The reading “boosting is a regime filter” of A07 was wrong for ADX and volatility. It was written without testing the rules that it implied.

#### Decision.

Negative for simple regime rules. The result gives a precise hypothesis (the entry jump \(dz\), with volume), which is not validated.

#### Open.

A one-parameter rule on \(dz\) (A09). A model trained up to 2023 and frozen, scored after 2024.

## One-parameter rule on the entry jump \(dz\)

**Verdict card.** Question: Does a one-parameter rule (keep the trade if \(dz\) is large, optionally with high volume) match the boosting model, and does it survive a correction for the number of tests and a second set of coins? Verdict: Hypothesis, not validated. On 4 hours the rule beats the model on Sharpe, but the weekly DSR is at most 0.75 against a bar of 0.95, and the best rule (lookback 5, with volume) has a Sharpe of \(-\)0.07 against 0.43 for all trades on SOL, XRP and LINK. A trade-level DSR of 0.98 was retracted. Decision: Rule kept as a hypothesis that works in direction on lookbacks 10 and 20. Boosting dropped: the rule gives the same result without a model.

#### Question and why now.

The pre-written criterion of A07 and A08 said: if a one-parameter rule matches boosting, drop the model. The feature importance of A08 gave the candidate: \(dz=z_t-z_{t-1}\) on the entry bar.

#### Data and protocol.

Same equal-weight portfolio as A08. A trade is kept if \(dz\) is above the quantile \(q\) (0.67 for the main rule) of \(dz\) over earlier closed trades, only the training trades. The variant with volume also needs the volume of the previous bar to be above its mean of 50 bars. The DSR was first computed on pooled trades with 36 trials, an estimate by the author, then on weekly returns of the portfolio (about 248 weeks), where trades do not overlap, with 36, 100 and 300 trials. New assets: SOL, XRP and LINK, with 4-hour bars rebuilt from 1-hour bars (open exact, close within a small error, volume clearly different in the worst bar); models refit on them alone. Fee 0.1 % per side.

#### Pre-registered criteria.

The drop-the-model criterion was written before the run (A07 and A08). The quantiles and the volume variant were fixed in the code. The trial count of 36 is the author’s own count, and the author later estimated that more configurations had been run, “more like 100”. The replication on SOL, XRP and LINK was planned as a new-asset test, not a new-time test.

#### Results.

4 hours (Table [6](#tab:a09main)): with the quantile of 0.67, the Sharpe is 1.11, 0.78 and 1.05 for lookbacks 5, 10 and 20, with volume 1.44, 1.07 and 0.99, against 0.94, 1.05 and 0.58 for boosting. The rule keeps 79 to 423 trades and is in the market 47 % of the time (lookback 5). The drawdown is \(-\)29 % to \(-\)30 %, worse than boosting, with more exposure. The random-veto percentile of the Sharpe is 92 % to 100 % (figure from the research log, no result file kept). On 1 hour all rules have a negative Sharpe (lookback 5: \(-\)0.17 and \(-\)0.22 against \(-\)1.06 for all trades) except one, the highest quantile at lookback 5 (0.25).

<div id="tab:a09main">

|      |   |    |    |   |    |    |   |    |    |
| :--- | -: | -: | -: | -: | -: | -: | -: | -: | -: |
| Rule |   |    |    |   |    |    |   |    |    |
|      | 5 | 10 | 20 | 5 | 10 | 20 | 5 | 10 | 20 |

Rule on \(dz\) against all trades, 4 hours, 5 assets, out of sample (measured, net of fees). Sharpe, maximum drawdown and number of trades by lookback 5, 10, 20. Rows 2 to 4: quantile of the training trades.

</div>

The correction (Table [7](#tab:a09dsr)): on weekly returns the best DSR is 0.75 (lookback 5 with volume, 36 trials) and falls to 0.40 at 300 trials. No rule passes 0.95. Replication ((figure from the research log, no result file kept)): at lookback 5 the rule with volume is below the plain rule on the new assets (\(-\)0.07 against 0.43) and boosting is negative; lookbacks 10 and 20 replicate in direction, and the best weekly DSR is 0.65. Per asset (`per_asset.csv`, 8 assets, lookbacks 5 and 10): the final value beats buy-and-hold on 7 of 8 assets at each lookback, the Sharpe on 5 of 8, with 13 % to 24 % of time invested; SOL gives 0.89 at lookback 5 and 6.56 at lookback 10 (final value of one dollar), a single run-up. Figure [1](#fig:a09cum) shows the growth of one dollar.

<div id="tab:a09dsr">

| Lookback | Rule | Weeks | 36 trials | 100 trials | 300 trials |
| :------- | :--- | ----: | --------: | ---------: | ---------: |

Deflated Sharpe Ratio of the rule on weekly returns of the portfolio (estimated from the series of the study; bar 0.95), for three trial counts.

</div>

![Growth of one dollar of the equal-weight portfolio, by lookback: original five assets (left) and SOL, XRP, LINK (right); all trades, boosting, \(dz\) rule, \(dz\) rule with volume and buy-and-hold (measured, net of fees).](../2026-10-25/figures/cumulative_returns.png)

#### Doubts and controls.

Weeks, not trades, give the right unit for the DSR. Even so, the best rule and lookback were chosen on the same data. The data of BNB, ADA and DOT end in 2024-05-27 in the 4-hour files used in this study, so their windows are shorter and the earlier five-asset results stopped including ADA and DOT after that date (the file was completed later, in A10). Drawdown cuts are mostly exposure. At 1 hour fees dominate: the rule is no better than random vetoes at lookback 10.

#### What we got wrong.

The first report said that one rule passes the DSR bar (0.98). It treated hundreds of correlated trades as independent and used an estimated trial count. The weekly version removed that claim on the same night. The headline combination (lookback 5, volume) is also the one that failed on the new assets.

#### Decision.

Hypothesis. The rule is simple and works in direction in 4 of 6 cells of (lookback, asset set), but the effect is not stable across lookbacks and does not reach the bar. The model is dropped.

#### Open.

A rule fixed in advance on data after the fit (the freeze of A10). Sizing by risk and exposure (A10).

## Lookback ensemble, exposure-matched drawdown and frozen forward test

**Verdict card.** Question: Does averaging the lookbacks 5, 10 and 20 stabilise the \(dz\) rule, is its drawdown cut an edge or only exposure, and does a rule frozen on 2026-02-28 hold on newer data? Verdict: Frozen, no information yet. The ensemble has a Sharpe of 1.16 against 0.59 for buy-and-hold, but a weekly DSR of 0.70 (bar 0.95) and a drawdown that buy-and-hold scaled to the same exposure matches (\(-\)19 % against \(-\)27 %). Forward, the rule ends above buy-and-hold on only 2 of 8 coins. Decision: Drawdown claims withdrawn: they were exposure. The rule is frozen for monitoring; no edge is claimed.

#### Question and why now.

A09 showed that no lookback wins everywhere. Averaging lookbacks should reduce this. A09 also showed that drawdown cuts come with low exposure. The third question is the only one that needs new data: a rule written down before the data exists.

#### Data and protocol.

Rule: \(dz\) above the quantile 0.67 of earlier trades and volume above its mean of 50 bars, lookbacks 5, 10 and 20 as three sleeves of equal capital, 8 assets, out of sample from 2022-06, fee 0.1 % per side. The 4-hour files of BNB, ADA and DOT were completed with closed bars up to the date of the run (gap since 2024-05). Exposure-matched benchmarks: buy-and-hold scaled to the exposure of the rule, all trades scaled to the same exposure, and a volatility-managed buy-and-hold. Forward test: thresholds fixed on trades closed before 2026-02-28 and stored in `frozen_rule.json` (0.445, 0.303 and 0.222 for the three lookbacks); trades after that date are scored.

#### Pre-registered criteria.

The ensemble and the exposure comparison were not pre-specified: they were done after A09. For the forward test, the thresholds and the code were fixed in writing before the new trades existed, but there is no numeric pass criterion (such a criterion exists for the breakout rule of Part I, not for this rule).

#### Results.

Table [8](#tab:a10pool). The ensemble beats buy-and-hold on the Sharpe on 6 of 8 assets, against 5, 4 and 5 for the lookbacks alone; the spread of the Sharpe across assets falls from 0.67 to 0.42. The ensemble is invested 19 % of the time. Its annual return is 21.5 % against 6.6 % for buy-and-hold at the same exposure, but its drawdown is \(-\)27 % against \(-\)19 %; all trades at the same exposure give \(-\)26 % and a volatility-managed buy-and-hold \(-\)19 % with a Sharpe of 0.45. The value of the rule is return per unit of exposure, not lower drawdown. Forward (Table [9](#tab:a10fwd), measured from the files): buy-and-hold ends at 1.068 on average (equal to the log) and the rule ends above it on only 2 coins, above the all-trades ensemble on 6. For the pooled portfolio, the log gives (figure from the research log, no result file kept): Sharpe 0.13, drawdown \(-\)9.7 %, final value 1.006, against 0.45, \(-\)33.5 %, 1.068 for buy-and-hold and \(-\)0.39, \(-\)25 %, 0.90 for all trades. The rule keeps 106, 64 and 33 trades with a net mean of +0.19 %, +0.04 % and \(-\)0.15 %, while all trades average between \(-\)0.36 % and \(-\)0.23 %.

<div id="tab:a10pool">

| Strategy | Final | Annual | Sharpe | Max drawdown | Weekly DSR |
| :------- | ----: | -----: | -----: | -----------: | ---------: |

Pooled portfolio of 8 assets, out of sample from 2022-06 (measured, net of fees): final value of one dollar, annual return, Sharpe, maximum drawdown, weekly DSR.

</div>

<div id="tab:a10fwd">

| Coin | B\&H final | B\&H max DD | All trades final | Rule final | Rule max DD | Invested |
| :--- | ---------: | ----------: | ---------------: | ---------: | ----------: | -------: |

Forward test since the freeze (measured, one dollar at the start): buy-and-hold final value and drawdown, all trades final value, rule final value and drawdown, time invested.

</div>

#### Doubts and controls.

The ensemble result is in sample for the choice of the rule (A09). The weekly DSR of 0.70 counts the trials of the table and not the whole thread. The forward period is short and contains a part that was seen while choosing the rule: less than a year and a few hundred trades. The forward pooled values are not in a result file (figure from the research log, no result file kept). Funding, slippage and survivorship are not modelled.

#### What we got wrong.

Earlier texts said “lower drawdown”. At equal exposure the cut disappears for a buy-and-hold scaled down. The Sharpe gain of the rule is the only part not explained by exposure, and it is in sample. We did not set a numeric pass criterion before the freeze, so the forward test cannot be called decisive in either direction.

#### Decision.

Frozen for monitoring, not retained as an edge. The forward test is too short to confirm or reject.

#### Open.

A numeric criterion written now for the next score. The rule is not tested on other asset classes (A12 tests MAD only).

## MAD-Velocity of Arrington on crypto

**Verdict card.** Question: Does a MAD signal from the literature (MAD-Velocity, with its published parameters) add anything to exposure-matched buy-and-hold on crypto? Verdict: No information. The best of 6 variants has a Sharpe of 0.74 and a DSR of 0.77, against 0.73 for buy-and-hold; only 1 of 6 variants has a Sharpe above buy-and-hold. Drawdowns stay between \(-\)58 % and \(-\)80 %. Decision: Closed. The breakout (a short hold after a volatility-scaled rise) is the signal found afterwards (study B01), the only one of the project with a result above the noise; none of this study’s numbers shows it.

#### Question and why now.

A paper of July 2026 (L. Arrington, self-published, not peer reviewed) reports a gain from a MAD with a velocity gate on the S\&P 500. Its MAD is \(100(P-\mathrm{SMA})/P\), not our EMA ratio. Crypto was a natural test.

#### Data and protocol.

Reading of the paper first. Its claims are gross of costs; its per-day CAGR uses only invested days, which flatters a partly invested rule; its only significant result is a McNemar test with \(p=0.021\) among about 7 variants, without correction; its index headline (13.4 % against 10.9 %) comes from 4 weak sub-variants of one idea, with no out-of-sample split (read from the paper, not recomputed). Run (`run_velocity.py`): the paper parameters untouched (windows of 20, 255 and 5 days, velocity above its fixed level, exit when \(z\) falls from above 1 to 1 or below), long only, fee 0.1 % per side, 8 coins equal weight, daily and 4-hour bars with windows \(\times6\), DSR with 6 trials.

#### Pre-registered criteria.

The parameters and the trial count were fixed before the run. The comparison to the exposure-matched buy-and-hold was written in the question.

#### Results.

Table [10](#tab:a11vel). Daily: the confirmed re-crossing (MAD alone) has the best Sharpe (0.74) against 0.73 for buy-and-hold, whose compound annual return is 29 %. The velocity gate is the worst variant, in the same order as in the paper. The mean net trade is between 4.2 % and 7.9 % (294 trades for the confirmed variant). 5 of 8 calendar years are positive for every variant. The 4-hour variants are worse.

<div id="tab:a11vel">

| Timeframe | Variant | Trades | Mean net | Win | CAGR | Sharpe | Max DD | Exposure | B\&H at same exposure | DSR |
| :-------- | :------ | -----: | -------: | --: | ---: | -----: | -----: | -------: | --------------------: | --: |

Variants of MAD-Velocity on 8 coins, equal weight, net of fees (measured): trades, mean net return per trade, win rate, annual return (CAGR), Sharpe, maximum drawdown, exposure, CAGR of the exposure-matched buy-and-hold, and DSR (6 trials).

</div>

#### Doubts and controls.

The exposure-matched buy-and-hold (last columns) has a similar CAGR and a drawdown of the same size, so exposure explains the result. We did not test the paper on its own index data. The reading of the paper is a critique of its statistics, not a replication.

#### What we got wrong.

Nothing found in this study. The criticism of the paper rests on its text only; its numbers were not recomputed.

#### Decision.

No edge over exposure-matched buy-and-hold. Closed.

#### Open.

None planned. A test of the velocity gate on the paper’s own data would need the SPY series of the paper.

## MAD on ETFs and futures

**Verdict card.** Question: Does the volatility-normalised MAD have timing information on 35 ETFs and 40 futures? Verdict: No information. Of 70 long-only rows, 0 have a permutation \(p\) of the mean return below 0.05 and 16 have one above 0.95 (worse than random timing); 4 have a \(p\) of the Sharpe below 0.05, against about 3.5 expected by chance. Decision: Closed: same conclusion as for crypto. The drawdown reduction is lower exposure.

#### Question and why now.

The request was to test MAD on other assets. If MAD carries timing information, it should appear on classes where momentum is documented.

#### Data and protocol.

`run_otherassets.py`: 35 US ETFs (equities, bonds, commodities, currencies; the docstring lists one more, the log and the data have 35) and 40 continuous futures, daily bars, lookbacks of 5, 10, 20 and 40 days, same \(z\), long while \(z>0\), trade at the open. Control: circular shift of each position series (keeps exposure, trade count and durations), many draws: \(p\) for the mean return and for the Sharpe. A small \(p\) means better than random timing; a \(p\) above 0.95 means worse. The grid is 14 groups \(\times\) 5 specifications (4 lookbacks and an ensemble), long-only and long/short.

#### Pre-registered criteria.

The grid, the control and the two \(p\)-values were fixed before the run, and the number of rows expected below 0.05 by chance was computed (3.5).

#### Results.

Table [11](#tab:a12groups): lookback 20, long-only. For all ETFs, the Sharpe is 0.71 against 0.60 for buy-and-hold, with an exposure of 62 % and a drawdown of \(-\)11 % against \(-\)37 %; the gross annual return of the rule is 4.5 % against 4.8 % for random timing (\(p\) of the mean 0.77, \(p\) of the Sharpe 0.07). The weekly DSR is 0.95, which only tests that the Sharpe is above zero. For all futures the Sharpe is 0.49 against 0.79 and \(p=0.98\). The rows with \(p\) of the Sharpe below 0.05 are 3 equity-index futures and one bond ETF. Per asset, 0 of 75 assets at lookback 20 and 2 for the ensemble have \(p<0.05\), against 3.8 expected. Long/short is worse (ETFs 0.21, futures \(-\)0.19).

<div id="tab:a12groups">

| Group | Assets | Sharpe | B\&H Sharpe | Max DD | B\&H max DD | \(p\) mean | \(p\) Sharpe |
| :---- | -----: | -----: | ----------: | -----: | ----------: | ---------: | -----------: |

Lookback 20, long-only, by group (measured): number of assets, Sharpe of the rule, Sharpe of buy-and-hold, maximum drawdown of the rule and of buy-and-hold, and permutation \(p\) of the mean return and of the Sharpe.

</div>

Costs (ensemble specification, not lookback 20; table `A_oa_costs` of the build script): the Sharpe of all ETFs goes from 0.70 without cost to 0.50 at 0.1 % per side.

#### Doubts and controls.

Rows overlap (the groups share assets and the specifications are correlated), so the count of significant rows is not a count of independent tests. A \(p\) above 0.95 in 16 rows is itself informative: MAD is worse than random timing with the same exposure in many classes. Survivorship of the ETF and futures lists was not examined. The dz rule and the model veto were not run on these assets.

#### What we got wrong.

The log gives for all ETFs at lookback 20 a Sharpe one hundredth higher than the result file (0.71). We use the file. The docstring of the script lists one more ETF than the data (35).

#### Decision.

No timing information. The lower drawdown is exposure.

#### Open.

The dz rule and meta-labeling on other assets. A longer signal (A13).

## Literature review and long-horizon trend with volatility targeting

**Verdict card.** Question: Does a 12-month trend signal with volatility targeting, the form that the literature supports, show timing information on the same 75 assets? Verdict: Hypothesis. For all assets the 12-month signal has a Sharpe of 0.97 against 0.89 for the volatility-targeted buy-and-hold, with a drawdown of \(-\)6 % against \(-\)15 %, but \(p\) of the mean is 0.047 and \(p\) of the Sharpe 0.066: borderline, with a risk gain only. Decision: Not an edge to rely on. Kept as a risk tool. MAD is the weakest of the signals tested.

#### Question and why now.

A literature review followed the negative results. The MAD of Avramov, Kaplanski and Subrahmanyam is a cross-sectional predictor on equities (distance of averages over 21 / 200 days), not a time-series signal. Time-series momentum (Moskowitz, Ooi and Pedersen; Hurst, Ooi and Pedersen) works with a 12-month signal and volatility-scaled positions. The review used search extracts only; the papers were not read in full.

#### Data and protocol.

`run_tsmom.py`: the 35 ETFs and 40 futures of A12. Signals: sign of the 252-day return (12 months), of the 126-day return, MAD with a lookback of 63 days, and the mean of the three signs. Long-only and long/short. Size: a fixed annual-volatility target divided by the 60-day volatility, capped, updated every 5 bars. Fee 0.05 % per side in the main table, 0.1 % shown. Benchmark: the same sizing with the signal fixed to long. Control: one common circular shift of the position series.

#### Pre-registered criteria.

Written in the log before the run: the four signals, the sizing, the fee, the benchmark and the control. The DSR counts 8 rows.

#### Results.

Table [12](#tab:a13): the 12-month signal on all assets has a Sharpe of 0.97 and the other signals are lower; the MAD signal reaches 0.83 with \(p=0.33\) for the Sharpe. The weekly DSR of 0.997 is high because it only tests the Sharpe against zero, and the benchmark has a Sharpe of 0.89. For 60 long-only rows, 5 have \(p<0.05\) for the mean and 1 for the Sharpe, against about 3 expected (rows overlap). In separate classes (12 classes) the Sharpe is above the benchmark in 6 and the drawdown is smaller in 12. For futures alone, the Sharpe is 0.83 against 0.76, with \(p\) of 0.025 and 0.041. Long/short is below long-only (0.64 for all assets).

<div id="tab:a13">

| Signal | Sharpe | Benchmark | Max DD | Benchmark DD | Volatility | \(p\) mean | \(p\) Sharpe | DSR |
| :----- | -----: | --------: | -----: | -----------: | ---------: | ---------: | -----------: | --: |

All 75 assets, long-only, by signal (measured, fee 0.05 % per side): Sharpe of the rule and of the benchmark, maximum drawdown of both, annual volatility of the portfolio, permutation \(p\) of the mean and of the Sharpe, weekly DSR.

</div>

#### Doubts and controls.

The benchmark carries most of the Sharpe: constant volatility already lifts the ETF Sharpe, so the gain from the signal is small. The two \(p\)-values near 0.05 come after many rows. At a fee of 0.1 % the Sharpe is 0.91, so costs do not change the reading. The futures group alone has \(p\) of 0.025 and 0.041, below 0.05, but the count of such rows over the grid is near chance.

#### What we got wrong.

Reading the weekly DSR of 0.997 alone would suggest a strong result; it only says that the Sharpe is positive, which the benchmark also achieves.

#### Decision.

Hypothesis: a clear risk gain (lower drawdown, high Sharpe) and borderline timing evidence on the pooled assets. Not to be relied on as an edge.

#### Open.

Same signal on crypto (A14).

## 12-month trend with volatility targeting on crypto

**Verdict card.** Question: Does the 12-month signal with volatility targeting show timing information on crypto? Verdict: No information. None of the 12 long-only rows has \(p<0.05\) (smallest \(p\) of the mean: 0.17). The 12-month rule on 8 coins has a Sharpe of 0.86 against 0.65 (with \(p=0.19\)), and fails on 50 perpetuals (0.33 against 0.36). Decision: Closed. Same conclusion as for ETFs and futures: lower drawdown at about the same return, no timing evidence.

#### Question and why now.

A13 left a borderline result on traditional assets. Crypto is the market of the project, and the same specification can be applied without change.

#### Data and protocol.

`run_tsmom_crypto.py`: same specification as A13 with windows in calendar days (365, 182 and 91), 365 bars per year, signal and size updated every 7 bars, the same volatility target per coin, fee 0.1 % per side (0.05 % shown). Groups: BTC, the 8 coins, and 50 perpetuals; daily bars from complete 4-hour bars. The results of A13 were checked unchanged after the code was generalised.

#### Pre-registered criteria.

The specification of A13 was reused unchanged; the groups and the two \(p\)-values were fixed before the run. The power is low: 8 years contain few cycles.

#### Results.

Table [13](#tab:a14). Bitcoin: Sharpe 0.76 against 0.61, drawdown \(-\)13 % against \(-\)24 %, with \(p=0.23\). 8 coins: Sharpe 0.86 against 0.65, drawdown \(-\)9 % against \(-\)17 %, annual return 4.8 % against 5.7 %, DSR 0.86, \(p\) of 0.19 and 0.18. 50 perpetuals: the 12-month rule gives 0.33 against 0.36, the 6-month 0.18, MAD 0.08, with \(p\) near 0.72; the two halves of the sample give 0.02 and 0.56. Long/short is worse on 8 coins (0.59). The turnover is about 0.5 times the capital per year, so the Sharpe changes little between 0.05 % (0.87) and 0.1 % (0.86).

<div id="tab:a14">

| Group | Signal | Sharpe | Benchmark | Max DD | Benchmark DD | \(p\) mean | \(p\) Sharpe |
| :---- | :----- | -----: | --------: | -----: | -----------: | ---------: | -----------: |

12-month, 6-month, MAD and average signals on crypto, long-only (measured, fee 0.1 % per side): Sharpe of the rule and of the benchmark, maximum drawdown of both, permutation \(p\) of the mean and of the Sharpe.

</div>

#### Doubts and controls.

With 8 years the test has little power: a real effect of the size seen in the literature could hide behind the noise. The 50 perpetuals are young coins, and the first half of their sample has a Sharpe near zero. The breakout rule of Part I is not comparable: it has a Sharpe above one with a small exposure, a different object.

#### What we got wrong.

Nothing found. The result confirms A13 and the earlier conclusion that drawdown reduction is exposure.

#### Decision.

No timing evidence. Closed.

#### Open.

The 12-month signal as a risk overlay on the breakout was not tested.

# The breakout rule

This chapter follows the thread that gave the only signal of the project. A filter on MAD trades (the `dz` rule) looked good, failed a corrected test and did not replicate (B02, B03); the part of it that worked was a fast, volatility-scaled rise followed by a short hold, which pays without any MAD (B01). The other studies then ask what such a rule can and cannot support: does it beat buy-and-hold only because it is rarely invested (B03, B04), does it survive a yearly re-choice of its parameters (B05), can a model or a market-state gate improve it (B06, B07), and does the result hold on 50 other coins and with real funding (B09, B10). B08 records the freeze of the gate. B11 collects the stability checks. The ids follow this thread, not the run order: B02 and B03 were run on the evening of 25 October 2026, before the breakout of B01, and B04 the same night. Every study ends with its verdict; the freeze of the breakout rule itself is part of B01. Three warnings apply to all studies. The sample is long-only crypto from 2018, dominated by bull years, and the coins move together, so the effective number of independent observations is much smaller than the number of trades. Most results were found and checked on the same data. The only evidence that is not in sample is a forward test that has not yet started (B01, B08).

## MAD-free breakout: grid, robustness and freeze

**Verdict card.** Question: Does a volatility-scaled fast rise, bought at the next open and held for a fixed time, give a positive net return per trade that random entries do not give, on 8 coins? Verdict: Hypothesis, frozen. All 12 variants have a positive mean net return (0.4 % to 2.8 %) with random-entry \(p\le 0.003\) (threshold 0.05). Frozen variant: 570 trades, 2.78 % per trade, weekly deflated Sharpe 0.997 at 12 trials, 0.956 at 100, 0.90 at 300 (bar 0.95). Forward trades scored since the freeze: 0 of 100. Decision: Keep the frozen rule (k=12, H=24, volume spike) for the forward test; no money is committed. The verdict is pending until 100 forward trades exist.

#### Question and why now.

The `dz` filter of B02 kept MAD trades that were large, fast, high-volume moves. If the move is what pays, the MAD crossover is not needed. This study tests the move itself, with no MAD, no model and no fitted parameter. It was the first positive result after the MAD study had been declared negative, and it was run in the evening of 25 October 2026, immediately after B02 and B03.

#### Data and protocol.

Script `run_breakout.py`, 4-hour bars of 8 coins (BTC, ETH, BNB, ADA, DOT, SOL, XRP, LINK) from April 2018 to 25 October 2026 for the grid, extended to 14 December 2026 for the checks recomputed here. Signal: \(zb=(\ln c_{t-1}-\ln c_{t-1-k})/(\sigma_1\sqrt{k})\), where \(\sigma_1\) is the standard deviation of the one-bar log return over the last 100 bars (lagged). Event: first bar where \(zb\) goes above 2. Optional filter: volume of the previous bar above 1.5 times its 50-bar mean. Entry at the next open, long only, fixed hold of \(H\) bars, fee 0.1 % per side, no overlapping trade per coin. Grid: \(k\in\{6,12\}\), \(H\in\{6,12,24\}\), volume yes or no, 12 variants. Control: random entries with the same number of trades and the same hold per coin, 1000 draws. The portfolio is the equal-weight mean of the 8 coin curves; Sharpe is from 4-hour returns (annualised with \(\sqrt{2190}\)), so it is lower than the daily-return Sharpe of the short report (see B11).

#### Pre-registered criteria.

The grid (12 variants, no fitting) was fixed in the research log before the run. No numeric pass level was written beforehand; the levels used afterwards are the usual ones: random-entry \(p<0.05\) and weekly deflated Sharpe above 0.95. The choice of the two best variants, and of k=12, H=24 with volume for the freeze, was made after seeing the grid and a window of 2026 that had already been looked at. The result is therefore a hypothesis, as the verdict says.

#### Results.

Table [14](#tab:b01grid) gives the grid. The mean net return per trade is positive in all 12 variants (0.4 % to 2.8 %); the volume spike adds a little (k=12, H=24: 2.67 % without, 2.78 % with). The frozen variant has 570 trades, a win rate of 58 %, a portfolio Sharpe of 1.41, a maximum drawdown of \(-\)21 % and an exposure of 10 %. Equal-weight buy-and-hold of the same coins has a Sharpe of 0.79 and a drawdown of \(-\)83 %. The Sharpe of the two halves of the sample is 1.55 and 1.24. Figure [2](#fig:b01) shows the curves. The return per unit of exposure is high; the total return of buy-and-hold is higher, because the rule is invested about one tenth of the time (B04, B05).

<div id="tab:b01grid">

|                                                               \(k\) | \(H\) | Volume | Trades | Mean net |  Win | Sharpe |    Max DD | Exposure | Sharpe halves |  DSR |
| ------------------------------------------------------------------: | ----: | :----: | -----: | -------: | ---: | -----: | --------: | -------: | :-----------: | ---: |
| <span id="tab:b01grid" label="tab:b01grid">\[tab:b01grid\]</span> 6 |     6 |   no   |   1471 |   0.38 % | 47 % |   0.52 | \(-\)25 % |      6 % |  0.54 / 0.52  | 0.48 |
|                                                                   6 |     6 |  yes   |   1007 |   0.69 % | 50 % |   0.94 | \(-\)17 % |      4 % |  1.06 / 0.81  | 0.87 |
|                                                                   6 |    12 |   no   |   1319 |   1.15 % | 52 % |   1.12 | \(-\)22 % |     12 % |  1.31 / 0.89  | 0.98 |
|                                                                   6 |    12 |  yes   |    924 |   1.45 % | 54 % |   1.33 | \(-\)22 % |      8 % |  1.61 / 0.99  | 0.99 |
|                                                                   6 |    24 |   no   |   1160 |   1.87 % | 51 % |   1.24 | \(-\)44 % |     20 % |  1.64 / 0.74  | 0.99 |
|                                                                   6 |    24 |  yes   |    829 |   2.21 % | 53 % |   1.42 | \(-\)35 % |     14 % |  1.81 / 0.96  | 1.00 |
|                                                                  12 |     6 |   no   |    972 |   0.54 % | 47 % |   0.63 | \(-\)21 % |      4 % |  0.67 / 0.60  | 0.56 |
|                                                                  12 |     6 |  yes   |    657 |   0.74 % | 47 % |   0.69 | \(-\)17 % |      3 % |  0.46 / 1.00  | 0.63 |
|                                                                  12 |    12 |   no   |    868 |   1.19 % | 49 % |   0.97 | \(-\)24 % |      8 % |  1.05 / 0.90  | 0.93 |
|                                                                  12 |    12 |  yes   |    613 |   1.35 % | 50 % |   0.99 | \(-\)20 % |      5 % |  1.00 / 0.99  | 0.93 |
|                                                                  12 |    24 |   no   |    769 |   2.67 % | 56 % |   1.47 | \(-\)26 % |     13 % |  1.69 / 1.20  | 1.00 |
|                                                                  12 |    24 |  yes   |    570 |   2.78 % | 58 % |   1.41 | \(-\)21 % |     10 % |  1.55 / 1.24  | 1.00 |

Breakout grid, 8 coins, entries to 25 October 2026. Mean net per trade; Sharpe from 4-hour returns; DSR is the weekly-portfolio value with 12 trials.

</div>

![Growth of $1, log scale, to the freeze (25 October 2026). Top: pooled 8 coins for the frozen rule, the rule without volume, the faster k=6 rule and equal-weight buy-and-hold. Below: the frozen rule against buy-and-hold for each coin. Dotted lines: 28 February 2026 (start of the window that was looked at) and the freeze.](../2026-10-25/figures/breakout_curves.png)

Table [15](#tab:b01checks) gives the robustness checks, recomputed on data to 14 December 2026 for the two best variants. The fast variant (k=6, H=12, volume) has 928 trades here against 924 in the October grid: the 4 extra trades are entries after the freeze date. For the frozen variant the count is unchanged (570) because it has no new entry. All 8 coins are positive for the frozen rule, and it is negative in one calendar year only (2018).

<div id="tab:b01checks">

| Check                                                                                                      | k=12, H=24, volume (frozen) |     k=6, H=12, volume |
| :--------------------------------------------------------------------------------------------------------- | --------------------------: | --------------------: |
| <span id="tab:b01checks" label="tab:b01checks">\[tab:b01checks\]</span> Mean net per trade, 0.1 % per side |                      2.78 % |                1.43 % |
| Mean net per trade, 0.2 % per side                                                                         |                      2.57 % |                1.22 % |
| Week-block bootstrap of the mean: 5th / 50th / 95th percentile                                             |       1.7 % / 2.8 % / 3.8 % | 0.8 % / 1.4 % / 2.0 % |
| Weekly deflated Sharpe, 12 / 100 / 300 trials                                                              |          1.00 / 0.96 / 0.90 |    0.99 / 0.90 / 0.81 |
| MATIC (renamed coin, not among the 8): trades, mean net, random-entry \(p\)                                |             50, 7.6 %, 0.02 |       89, 3.8 %, 0.02 |

Robustness of the two best variants (data to 14 December 2026). The bootstrap resamples weeks, so that trades of the same week stay together.

</div>

#### Doubts and controls.

*Bull-market drift.* The random-entry control removes the drift of each coin but not the regime: long-only crypto after 2018 rose in most years. Control: \(p\le0.003\) in all variants, and the year table shows a mean of 8 positive years out of 9 for the frozen rule; but the sample holds few independent regimes (B07 shows that trades below the BTC trend earn about zero). *Costs.* With double fees (0.2 % per side) the mean net return per trade stays at 2.57 % (frozen) and 1.22 % (k=6). Spread and market impact are not in the number; they are measured in chapter C. *Clustering of trades.* Trades of the same week on several coins are not independent. Week-block bootstrap of the mean: 5th to 95th percentile 1.7 % to 3.8 % (frozen), 0.8 % to 2.0 % (k=6); the research log gave +1.7 % to +3.8 % and +0.9 % to +2.0 % in October (figures from the research log, no result file kept). *Multiple testing.* The weekly deflated Sharpe is 0.997, 0.956 and 0.90 for 12, 100 and 300 trials. Only 12 variants are in this grid, but about 100 configurations had been tried in the whole thread (B02 and Part I), so 100 trials is the honest count: the frozen rule is just above the bar (0.95), k=6 is below it (0.902), and at 300 trials both fail. *Survivors.* MATIC (renamed, not among the 8) gives 7.6 % per trade over 50 trades for the frozen rule (\(p=0.02\)) and 3.8 % over 89 trades for k=6 (\(p=0.02\)): one more coin, positive, not a full test of survivorship. *Window that was looked at.* Entries after 28 February 2026 were examined while the rule was chosen. In that window (per-variant means in `tables_detail/B_bo_forward.tex` of the build) the three slowest k=12 variants are positive in every volume case and all k=6 variants are flat or negative. The frozen variant has 41 trades there and is positive on 7 of 8 coins. This window supports the choice of k=12 over k=6, but it was used to make that choice, so it is not out of sample.

#### What we got wrong.

(1) The log called a weekly deflated Sharpe of 0.997 the first signal that “clears the bar at its own grid size”. That count of 12 trials ignores the many configurations of B02 and Part I; the fair reading is the value at 100 trials, 0.956, which passes narrowly, and at 300 trials it fails. (2) The k=6 variant was first read as a second good rule. In the window that was looked at it is negative, and the yearly selector of B05 picks exactly this variant, which the forward window does not support. (3) The grid file has 924 trades for k=6, the recomputation 928; the difference is the new entries after October, not an error. (4) The freeze baseline lists the seen window as not out of sample (Table [16](#tab:b01freeze)); the first drafts of the report did not say this clearly.

<div id="tab:b01freeze">

| Window                                                                                                          | Trades | Mean net |  Win | Coins positive | Bootstrap 5th | \(p\) |
| :-------------------------------------------------------------------------------------------------------------- | -----: | -------: | ---: | -------------: | ------------: | ----: |
| <span id="tab:b01freeze" label="tab:b01freeze">\[tab:b01freeze\]</span> Development: entries before 28 Feb 2026 |    529 |   2.75 % | 58 % |         8 of 8 |         1.6 % |  0.00 |
| Seen: 28 Feb 2026 to freeze (looked at)                                                                         |     41 |   3.17 % | 59 % |         7 of 8 |    \(-\)1.6 % |  0.04 |
| Forward: after the freeze                                                                                       |      0 |        – |    – |              – |             – |     – |

Freeze baselines stored in `frozen_breakout.json` (commit 6478cd0, code hash 999dc107, stamp 25 October 2026, 20:00). Bootstrap column: 5th percentile of the week-block bootstrap of the mean net return; \(p\): random entries.

</div>

#### Decision.

The frozen rule stays as the single hypothesis of the project: k=12, H=24, volume spike, fee 0.1 % per side. Pre-registered verdict, written in `frozen_breakout.json` before any forward trade: wait for 100 forward trades; accept if the mean net return is positive, the week-block bootstrap 5th percentile is positive and the random-entry \(p\) is below 0.05; reject if there are 100 trades and the mean is not positive; otherwise inconclusive. The history file has 9 re-scores, the last on 2026-12-14, each with no forward trade, so the state is “inconclusive”, not “confirmed”.

#### Open.

The rule had no entry in 49 days since the freeze. At its historic rate (about 67 trades per year, estimated from the sample) about 9 entries would be expected in that time; with independent entries the chance of none is \(<\)0.001 (estimated; entries cluster in time, so the real chance is higher). The wait for 100 trades is about 18 months at that rate (estimated). Not tested: a short side, a volatility-based exit, other venues, and higher fees on the 1-hour version. The sample has no long bear market in which the rule was fixed in advance.

## Deflated Sharpe of the `dz` rule, corrected, and replication on SOL, XRP, LINK

**Verdict card.** Question: Does the headline result of the `dz` filter (a deflated Sharpe near the bar) survive a test that counts overlapping trades once, and does it replicate on coins it was not built on? Verdict: Negative. The trade-level deflated Sharpe of 0.98 (figure from the research log, no result file kept) treated about 320 overlapping trades as independent. On weekly portfolio returns the best rule (lookback 5) has 0.75 at 36 trials and 0.58 at 100 (bar 0.95). On SOL, XRP and LINK the same rule has Sharpe \(-\)0.07, below all MAD trades (0.43). Decision: The `dz` filter is not retained. MAD stays closed; the useful part of the filter led to B01.

#### Question and why now.

The one-parameter rule `dz` (keep a MAD trade if the size of the crossover jump, \(dz=z_t-z_{t-1}\), is above the upper-third quantile of earlier closed trades; optionally also if volume is above its 50-bar mean) had just replaced a machine-learning filter and gave a deflated Sharpe of 0.98 at lookback 5. A result near the bar, found at night on a single path, needed a second test before anything else was built on it.

#### Data and protocol.

Walk-forward out of sample from 2021 on 5 coins (BTC, ETH, BNB, ADA, DOT), 4-hour bars, fee 0.1 % per side, equal weight; the quantile is computed on earlier closed trades only (purged). Correction: the deflated Sharpe is recomputed on the weekly returns of the equal-weight portfolio (248 to 258 weeks), where trades no longer overlap, with 36, 100 and 300 trials. Replication: SOL, XRP and LINK, whose 4-hour bars were rebuilt from the 1-hour files (the rebuilt bars match BTC on the open and within a small error on the close; volume differs by up to a fifth in the worst bar), with models and thresholds refitted on these coins only. This is a new-coin test, not a new-time test.

#### Pre-registered criteria.

None for this study: the rule and its pass level (deflated Sharpe above 0.95) come from Part I. The weekly recomputation was made after the trade-level result, as a check, and the choice of 36, 100 and 300 trials is mine. Because the lookback of the headline (5) was chosen after seeing three lookbacks, the original result was already post hoc.

#### Results.

Table [17](#tab:b02dev) gives the development coins and Table [18](#tab:b02new) the replication. On the development coins the filter lifts the Sharpe of lookback 5 from 0.04 (all trades) to 1.44, but the weekly deflated Sharpe is 0.75 at 36 trials, 0.58 at 100 and 0.40 at 300; lookback 10 gives 0.55 at 36 trials. No rule reaches the bar. On the new coins the headline does not replicate: lookback 5 with volume has Sharpe \(-\)0.07, worse than all trades (0.43) and than buy-and-hold (0.49); lookbacks 10 and 20 improve on all trades (1.04 and 1.39 against 0.64 and 0.75), with lookback 20 the strongest, the opposite of the original order. No weekly deflated Sharpe on the new coins is above 0.65.

<div id="tab:b02dev">

|                                                                  |      |      |                |               |           |      |      |           |                    |                    |
| ---------------------------------------------------------------: | ---: | ---: | -------------: | ------------: | --------: | ---: | ---: | --------: | -----------------: | -----------------: |
|                                                         Lookback |      |      | DSR `dz`\(>q\) | DSR `dz`\&vol |           |      |      |           |                    |                    |
|                                                                  | B\&H |  All |          Boost |    `dz`\(>q\) | `dz`\&vol | B\&H |  All | `dz`\&vol |                    |                    |
| <span id="tab:b02dev" label="tab:b02dev">\[tab:b02dev\]</span> 5 | 0.21 | 0.04 |           0.94 |          1.11 |      1.44 | 0.73 | 0.77 |      3.89 | 0.52 / 0.35 / 0.21 | 0.75 / 0.58 / 0.40 |
|                                                               10 | 0.19 | 0.24 |           1.05 |          0.78 |      1.07 | 0.68 | 1.10 |      2.54 | 0.29 / 0.17 / 0.09 | 0.55 / 0.38 / 0.24 |
|                                                               20 | 0.27 | 0.81 |           0.58 |          1.05 |      0.99 | 0.79 | 3.15 |      2.42 | 0.49 / 0.33 / 0.20 | 0.43 / 0.27 / 0.15 |

`dz` rule, development coins (BTC, ETH, BNB, ADA, DOT), walk-forward from 2021. Sharpe from 4-hour returns; growth of $1. DSR is the weekly-portfolio value for 36 / 100 / 300 trials, for the top-third rule alone (`dz`\(>q\)) and with the volume filter (`dz`\&vol).

</div>

<div id="tab:b02new">

|                                                                  |      |      |                |               |           |      |      |           |                    |                    |
| ---------------------------------------------------------------: | ---: | ---: | -------------: | ------------: | --------: | ---: | ---: | --------: | -----------------: | -----------------: |
|                                                         Lookback |      |      | DSR `dz`\(>q\) | DSR `dz`\&vol |           |      |      |           |                    |                    |
|                                                                  | B\&H |  All |          Boost |    `dz`\(>q\) | `dz`\&vol | B\&H |  All | `dz`\&vol |                    |                    |
| <span id="tab:b02new" label="tab:b02new">\[tab:b02new\]</span> 5 | 0.49 | 0.43 |      \(-\)0.37 |          0.23 | \(-\)0.07 | 1.36 | 1.42 |      0.86 | 0.04 / 0.02 / 0.01 | 0.01 / 0.00 / 0.00 |
|                                                               10 | 0.47 | 0.64 |           0.76 |          0.94 |      1.04 | 1.27 | 2.14 |      2.91 | 0.31 / 0.18 / 0.09 | 0.38 / 0.23 / 0.13 |
|                                                               20 | 0.50 | 0.75 |           1.06 |          1.35 |      1.39 | 1.42 | 2.59 |      5.20 | 0.62 / 0.44 / 0.28 | 0.65 / 0.47 / 0.30 |

The same on SOL, XRP and LINK (4-hour bars rebuilt from 1-hour bars).

</div>

#### Doubts and controls.

*Overlap of trades.* This is the correction itself: counting about 320 correlated trades as independent inflated the deflated Sharpe from the weekly value 0.75 (36 trials) to 0.98. *Number of trials.* About 100 configurations had been tried in the thread (estimated from the log), so the 100-trial column is the honest one: 0.58 for the best rule. *Same data.* The development coins are the same coins on which the lookbacks were compared. *Instability of the lookback.* Lookback 5 is the best on the development coins and the worst on the new coins (growth 0.86 against 1.42 for all trades); lookback 20 is the reverse. A rule whose best parameter changes with the sample has no stable edge. *Overlap of the two sets.* The new coins are correlated with the five old ones and the period overlaps, so even the good lookbacks are not independent confirmations.

#### What we got wrong.

The deflated Sharpe of 0.98 was reported the same night as “near the bar”. It was inflated by overlapping trades and was corrected within hours (see above). The first reading of the new coins as “replication in direction” was too generous for lookback 5: the rule is worse than the plain MAD rule there.

#### Decision.

The `dz` filter is dropped as a strategy: no deflated Sharpe above the bar, no stable lookback. The conclusion of Part I stands: MAD has no standalone edge. The part that survived, large fast moves with volume, was tested without MAD in B01.

#### Open.

No test in time: the data after February 2026 were not used for this filter. The drawdown reduction of the filters is an exposure effect, not tested separately here (B05 does it for the breakout).

## Coin by coin against buy-and-hold

**Verdict card.** Question: Does the rule beat buy-and-hold on each coin, or only on the pool? Verdict: Mixed. `dz` rule: final value above buy-and-hold on 7 of 8 coins (lookback 5) but Sharpe above it on only 5. Frozen breakout: CAGR above buy-and-hold on 3 of 8 coins, Sharpe on 6, drawdown smaller on 8. Decision: No per-coin claim. The smaller drawdown is mostly exposure (B05). Buy-and-hold on BNB and BTC is not beaten on return.

#### Question and why now.

A pooled equal-weight curve can hide that the gain comes from one or two coins. The check was run on 25 October 2026 for the `dz` rule, and again for the breakout when it was found.

#### Data and protocol.

`dz` rule: `run_per_asset.py`, results in `per_asset.csv`, lookbacks 5 and 10, 8 coins, walk-forward from September 2021. The 4-hour files of BNB, ADA and DOT then ended on 27 May 2024 (the other five in February 2026), so their windows are shorter and not comparable (figure from the research log, no result file kept; the gap was filled afterwards by appending the public klines, which also changed the earlier 5-coin results after that date). Breakout: green (no volume) and frozen (volume) variants of B01 on each coin, entries to 14 December 2026, recomputed here with the code of the October report.

#### Pre-registered criteria.

None. The comparison is descriptive; the counts of coins are read against the plain statement “beats buy-and-hold”.

#### Results.

For the `dz` rule (`per_asset.csv`): final value above buy-and-hold on 7 of 8 coins at lookback 5 and 7 at lookback 10, Sharpe above it on 5 and 5. Where the rule wins on final value but not on Sharpe (SOL and LINK at lookback 5) it mostly avoids a crash, it does not earn more. The two lookbacks disagree: lookback 5 is best on BTC, ETH and ADA, lookback 10 on BNB, DOT, SOL, XRP and LINK. Table [19](#tab:b03bo) gives the breakout. The frozen rule has a higher CAGR than buy-and-hold on 3 coins only (green: 4), a higher Sharpe on 6 (green: 6) and a smaller drawdown on 8: from \(-\)65 % to \(-\)26 % for the rule against \(-\)99 % to \(-\)77 % for buy-and-hold. The best Sharpe of the frozen rule is on SOL; the largest loss against buy-and-hold is on BNB (Sharpe difference \(-\)0.46). Figure [2](#fig:b01) (study B01) shows the same comparison as curves.

<div id="tab:b03bo">

|                                                                 |             |        |        |      |      |      |           |           |           |
| :-------------------------------------------------------------- | ----------: | -----: | -----: | ---: | ---: | ---: | --------: | --------: | --------: |
| Coin                                                            |             |        |        |      |      |      |           |           |           |
|                                                                 |           B |      G |      F |    B |    G |    F |         B |         G |         F |
| <span id="tab:b03bo" label="tab:b03bo">\[tab:b03bo\]</span> BTC |      24.6 % | 22.4 % | 14.8 % | 0.67 | 0.98 | 0.81 | \(-\)77 % | \(-\)36 % | \(-\)26 % |
| ETH                                                             |      16.2 % | 25.1 % | 15.2 % | 0.59 | 0.88 | 0.67 | \(-\)90 % | \(-\)40 % | \(-\)40 % |
| BNB                                                             |      52.9 % | 22.8 % |  9.9 % | 0.93 | 0.76 | 0.47 | \(-\)78 % | \(-\)59 % | \(-\)48 % |
| ADA                                                             |  \(-\)8.1 % | 43.2 % | 21.8 % | 0.40 | 1.06 | 0.71 | \(-\)96 % | \(-\)47 % | \(-\)57 % |
| DOT                                                             | \(-\)18.9 % | 12.9 % | 12.6 % | 0.30 | 0.50 | 0.51 | \(-\)99 % | \(-\)51 % | \(-\)46 % |
| SOL                                                             |      59.5 % | 53.3 % | 46.6 % | 0.98 | 1.09 | 1.06 | \(-\)97 % | \(-\)55 % | \(-\)34 % |
| XRP                                                             |       5.2 % | 26.5 % | 30.8 % | 0.52 | 0.75 | 0.85 | \(-\)86 % | \(-\)54 % | \(-\)50 % |
| LINK                                                            |      40.1 % | 18.6 % | 23.7 % | 0.85 | 0.60 | 0.74 | \(-\)90 % | \(-\)66 % | \(-\)65 % |

Breakout against buy-and-hold per coin, entries to 14 December 2026. B: buy-and-hold; G: green rule (no volume); F: frozen rule.

</div>

#### Doubts and controls.

*Exposure.* Drawdown is smaller than buy-and-hold on all 8 coins, but the rule is invested only about one tenth of the time (10 % for the frozen rule, 13 % for green). Control: buy-and-hold scaled to the exposure of the walk-forward rule, in B05 (drawdown \(-\)19 % against \(-\)35 %). *One regime per coin.* The best `dz` result of SOL is a run-up from 2023 in one regime; the lookbacks disagree on every coin, so no coin result is a stable property. *Unequal windows.* BNB, ADA and DOT end in May 2024 in the `dz` table; the totals are not comparable with the other five. *Few coins.* With 8 coins, a count such as 6 of 8 has little power: a single coin changes the verdict.

#### What we got wrong.

The 4-hour files of BNB, ADA and DOT had stopped in May 2024. The 5-coin equal-weight results of earlier days silently lost ADA and DOT after that date. The gap was found while preparing this table and filled before the breakout study; the October breakout results use the full data.

#### Decision.

Dropped as an argument: “the rule beats buy-and-hold on most coins” is false on return for the breakout (it beats it on 3 coins). What the rule offers is a smaller drawdown and a better Sharpe on part of the coins, with a very low exposure. Judging it against an exposure-matched hold is done in B04 and B05.

#### Open.

No per-coin result with a deflated Sharpe: the coin curves are too short for it. The data of the `dz` table were not rebuilt after the gap was filled; the breakout table is.

## Breakout against buy-and-hold in the years buy-and-hold lost

**Verdict card.** Question: In the calendar years in which a coin lost value, did the frozen breakout earn, and how does it compare with Bitcoin held at the same risk? Verdict: Kept as a description, not as proof. In 32 of 65 coin-years buy-and-hold lost (mean \(-\)49.9 %); the rule averaged 7.6 %, beat buy-and-hold in 100 % of them and was positive in 62 %. In the other years it beat buy-and-hold in only 9 %. At the same risk Bitcoin returns 10.1 % a year with a drawdown of \(-\)29 %; the rule returns 26.5 % with \(-\)21 %. Decision: The rule is a bear-market and sideways-market earner and a bull-market laggard. It is a hedge-like overlay, not a replacement for holding.

#### Question and why now.

Total return of the rule is below buy-and-hold on most coins (B03). The remaining argument for it is what it does when holding loses. The question was asked on 25 October 2026 for the frozen rule.

#### Data and protocol.

Script `run_bh_lost.py` (same code as the table script of the October report): every calendar year with at least 1000 bars of a coin is one coin-year, giving 65 full coin-years over 8 coins. A coin-year is “lost” if buy-and-hold ended it below zero. The rule is the frozen breakout, fee 0.1 % per side, returns net, entries to 14 December 2026. The risk-matched comparison uses the short-report numbers: daily returns since April 2018, Bitcoin held at a weight of 27 % so that its volatility is close to that of the rule.

#### Pre-registered criteria.

None. The split into lost and gained years is defined by the outcome of buy-and-hold and was chosen after the breakout was found; this study is descriptive.

#### Results.

Table [20](#tab:b04lost) gives the split. In the 32 lost coin-years the rule averaged 7.6 % (median 8.3 %) against \(-\)49.9 % for buy-and-hold, and it was higher in 100 %. In the 33 gained coin-years buy-and-hold averaged 572 % and the rule 48 %; the rule beat it in 9 %. By calendar year: the rule beat buy-and-hold in 6 of the 6 calendar years in which some coins lost, the worst year of buy-and-hold being 2022. The rule is below the water in the bars where a coin sits far under its previous peak, which are 71 % of all bars: annualised mean return per bar there is \(-\)20.0 % for buy-and-hold and 14.5 % for the rule. At the same risk, Bitcoin held at 27 % gives CAGR 10.1 %, Sharpe 0.67 and drawdown \(-\)29 %; the frozen rule gives 26.5 %, 1.51 and \(-\)21 % (full Bitcoin: 24.6 %, 0.67, \(-\)77 %).

<div id="tab:b04lost">

|                                                                                         | Coin-years |   Mean b\&h | Mean rule | Rule \(>0\) | Rule \(>\) b\&h |
| :-------------------------------------------------------------------------------------- | ---------: | ----------: | --------: | ----------: | --------------: |
| <span id="tab:b04lost" label="tab:b04lost">\[tab:b04lost\]</span> Years buy & hold lost |         32 | \(-\)49.9 % |     7.6 % |        62 % |           100 % |
| Years buy & hold gained                                                                 |         33 |       572 % |      48 % |        79 % |             9 % |

Frozen rule against buy-and-hold by coin-year, 8 coins.

</div>

#### Doubts and controls.

*Selection on the outcome.* Splitting by what buy-and-hold did favours any rule that is mostly in cash: a rule held about one tenth of the time loses about one tenth as much in a falling year. Control: the comparison at the same risk against Bitcoin (above). A coin-year control with buy-and-hold scaled to the exposure of the rule was not computed here; by construction it would lose roughly a tenth of the buy-and-hold loss (estimated, not measured), so the rule’s gain in lost years is larger than that, but the size of the difference is not measured. *Independence.* The 32 lost coin-years come from 6 calendar years and the coins fall together (2022 for all 8), so there are far fewer independent observations than 32. *Weak spots.* The rule still loses in the worst coin-years (ADA in 2018, DOT in 2025, SOL in 2022), only much less.

#### What we got wrong.

The research log of 25 October gave a mean buy-and-hold return of \(-\)42.0 % in lost years (figure from the research log); the table and this recomputation give \(-\)49.9 %. The log value came from an earlier run and is not reproduced; the table is used. The sentence “bear-market earner” was too general: B07 shows that trades taken when Bitcoin is below its 50-day trend earn about zero, so part of the lost-year result is trades of the weeks that fell later.

#### Decision.

Kept as a description of how the rule behaves, with the limits above. It supports using the rule as a small overlay, not as proof of an edge: the evidence of an edge is B01 (random-entry and DSR) and the forward test.

#### Open.

Coin-year control at the exposure of the rule. A test of the same split in a future bear year, which only the forward test can provide.

## Walk-forward choice of the breakout variant, and top-N averaging

**Verdict card.** Question: If the variant is chosen each year from past data only, does the breakout edge survive, and what does a wider search do? Verdict: Kept with a limit. 12-variant grid: Sharpe 1.38, CAGR 30.5 %, weekly deflated Sharpe 0.985 at 12 trials and 0.88 at 100 (bar 0.95). 96-variant grid: Sharpe 1.02, deflated Sharpe 0.49: the evidence disappears when the search is wide. Decision: The edge survives a yearly re-choice on a small grid. Do not widen the search. Averaging the best few variants, or no selection, is more robust than the single best.

#### Question and why now.

The grid of B01 was chosen after seeing the whole sample. A fair test lets a selector choose among the same variants using only the past, which separates “the edge exists in many variants” from “I picked the best one”. It was run on 23 December 2026 together with the other tests of this part.

#### Data and protocol.

Script `run_walkforward.py`, 8 coins, 4-hour bars, January 2020 to 14 December 2026, fee 0.1 % per side. At each yearly refit date the variant with the highest Sharpe on the expanding training window is chosen and traded on the next block (7 blocks); the first test block is 2020. Two grids: 12 variants (that of B01) and 96 variants (\(k\), \(zb\) threshold, \(H\), volume). All rows use the same out-of-sample bars. Top-N study (`run_walkforward_topn.py`): trade the equal-weight mean of the \(N\) best variants, \(N=1,5,10,20\).

#### Pre-registered criteria.

The protocol (selector, refit date, deflated Sharpe with the grid size and with 100 trials) was fixed in the script before the run, with no numeric pass level beyond the bar 0.95. The top-N study was added after the 96-variant result showed that the single best variant is fragile, so it is post hoc, and its deflated Sharpe counts the grid size times 4 trials.

#### Results.

Table [21](#tab:b05sum) and Figure [3](#fig:b05) give the result. With 12 variants the selector gives Sharpe 1.38, CAGR 30.5 %, drawdown \(-\)35 % and exposure 15 %. It picks the same variant in every block (k=6, H=24, volume; train Sharpe 1.4 to 2.2, out-of-sample Sharpe \(-\)0.8 to 2.8), never the frozen k=12 rule. Out-of-sample years are negative in 2022 (\(-\)12 %) and in 2026 (\(-\)8 %), while the frozen rule fixed from the start has 10 % in 2026 (hindsight). The selected path loses about 1.66 minus 1.38 in Sharpe against the fixed rules (frozen 1.66, green 1.68, both chosen with the full sample), which is the price of choosing in real time. With 96 variants the Sharpe is 1.02, the drawdown \(-\)49 %, the worst year \(-\)41 %, and the selector uses 5 different variants, including unstable ones.

<div id="tab:b05sum">

| Strategy                                                                        |   CAGR | Sharpe |    Max DD | Exposure | DSR (grid) | DSR (100) |
| :------------------------------------------------------------------------------ | -----: | -----: | --------: | -------: | ---------: | --------: |
| <span id="tab:b05sum" label="tab:b05sum">\[tab:b05sum\]</span> WFO, 12 variants | 30.5 % |   1.38 | \(-\)35 % |     15 % |       0.99 |      0.88 |
| WFO, 96 variants                                                                | 27.6 % |   1.02 | \(-\)49 % |     22 % |       0.49 |      0.48 |
| Frozen rule, fixed (hindsight)                                                  | 30.6 % |   1.66 | \(-\)21 % |     10 % |          – |         – |
| Green rule, fixed (hindsight)                                                   | 39.8 % |   1.68 | \(-\)26 % |     13 % |          – |         – |
| Equal mix of the 12 variants                                                    | 22.6 % |   1.51 | \(-\)21 % |      9 % |          – |         – |
| Buy & hold, 8 coins                                                             | 51.1 % |   0.93 | \(-\)83 % |    100 % |          – |         – |
| Buy & hold \(\times\) WFO exposure                                              | 10.1 % |   0.93 | \(-\)19 % |     15 % |          – |         – |

Walk-forward out of sample, 8 coins, 2020 to 14 December 2026. Hindsight rows are chosen with the full sample. DSR: weekly-portfolio value with the grid size as trial count, and with 100 trials.

</div>

![Cumulative return (log scale) of the walk-forward breakout, daily series, net of costs. Left: 12 variants. Right: 96 variants. Best: variant with the highest training Sharpe; top 5 and top 10: average of the best. Dotted: frozen variant fixed from the start (hindsight). Grey: buy-and-hold, and buy-and-hold scaled to the exposure of the walk-forward.](../2026-10-25/figures/wfo_curves.png)

Averaging (Table [22](#tab:b05topn)) repairs most of the fragility. On the 96 grid, top 5 gives Sharpe 1.42 against 1.02 for the single best, and its worst year is \(-\)22 % against \(-\)41 %; on the 12 grid the Sharpe stays between 1.38–1.58 whatever \(N\). But the deflated Sharpe of the 96 grid stays under the bar (0.70 for top 5, 0.31 for the best). The equal mix of the 12 variants, with no selection, has Sharpe 1.51 and drawdown \(-\)21 %.

<div id="tab:b05topn">

| Grid                                                                          | \(N\) |   CAGR | Sharpe |    Max DD | Exposure |  DSR | Worst year |      2026 |
| :---------------------------------------------------------------------------- | :---- | -----: | -----: | --------: | -------: | ---: | ---------: | --------: |
| <span id="tab:b05topn" label="tab:b05topn">\[tab:b05topn\]</span> 12 variants | 1     | 30.5 % |   1.38 | \(-\)35 % |     15 % | 0.93 |  \(-\)12 % |  \(-\)8 % |
| 12 variants                                                                   | 5     | 31.4 % |   1.58 | \(-\)29 % |     13 % | 0.98 |   \(-\)8 % |  \(-\)3 % |
| 12 variants                                                                   | 10    | 24.9 % |   1.54 | \(-\)23 % |     10 % | 0.97 |   \(-\)7 % |  \(-\)2 % |
| 12 variants                                                                   | 20    | 22.6 % |   1.51 | \(-\)21 % |      9 % | 0.97 |   \(-\)6 % |  \(-\)3 % |
| 96 variants                                                                   | 1     | 27.6 % |   1.02 | \(-\)49 % |     22 % | 0.31 |  \(-\)41 % | \(-\)18 % |
| 96 variants                                                                   | 5     | 37.1 % |   1.42 | \(-\)38 % |     21 % | 0.70 |  \(-\)22 % | \(-\)12 % |
| 96 variants                                                                   | 10    | 34.9 % |   1.48 | \(-\)32 % |     18 % | 0.75 |  \(-\)21 % | \(-\)13 % |
| 96 variants                                                                   | 20    | 31.8 % |   1.43 | \(-\)32 % |     17 % | 0.71 |  \(-\)25 % |  \(-\)9 % |

Top-N averaging in the walk-forward. DSR counts the grid size times 4 trials.

</div>

#### Doubts and controls.

*Exposure.* Buy-and-hold scaled to the exposure of the selector (15 %) has CAGR 10.1 % and drawdown \(-\)19 %, against 30.5 % and \(-\)35 % for the selector, so the drawdown is low because the exposure is low, and the return is about three times higher at the same exposure (Sharpe equal to buy-and-hold 0.93 for the scaled hold). *Multiple testing.* The deflated Sharpe uses the grid size and 100 trials; with 12 variants it is 0.985 and 0.88, with 96 it is 0.49 and 0.48. *The grid is not independent of the result.* The 12 variants are those in which B01 had found every mean positive, so the walk-forward tests the choice among good variants, not the existence of the edge. *A single variant every time.* A selector that never changes its choice is a fixed rule with a different name; the information in this test is mostly the comparison with the 96 grid. *Refit frequency.* Yearly and half-yearly refits give the same choice on the 12 grid.

#### What we got wrong.

The selected rule is not the frozen one: it is k=6, which fails in the window of B01 that was looked at. The result of this study therefore does not support the frozen rule directly; it supports the family. The column named `dsr_trials` in `walkforward_topn.csv` holds the deflated Sharpe, not a trial count; it is read as such here. In the first reading, the Sharpe of the walk-forward (1.38) was compared with the daily-return Sharpe of other tables; they differ by method (B11).

#### Decision.

Kept: the edge is not an artefact of a hindsight choice among 12 variants. Rejected: any wide variant search (deflated Sharpe 0.49). If the rule is ever re-fitted, average the best few variants instead of taking the single best. The frozen rule is not changed.

#### Open.

No walk-forward on exits (volatility stop) or on a short side. Survivorship of the coin list is unchanged. The selector uses train Sharpe only; other criteria (mean, deflated) were not compared.

## Model veto on the breakout trades

**Verdict card.** Question: Can a model (logistic regression, gradient boosting, small neural network) trained on the entry features of past breakout trades veto the bad trades better than chance? Verdict: Dropped. Green rule: the neural network veto looked good on the first seed set (Sharpe 1.68 against 1.51 unfiltered, \(p=0.001\)) but three other seed sets give 0.84 to 1.55. Frozen rule: best \(p=0.049\) (logistic), the others above 0.05. On 1-hour events no model passes. Decision: No model veto on the breakout. Same conclusion as for MAD trades (Part I).

#### Question and why now.

For MAD trades a model veto had been unreliable. The breakout has a cleaner event, so a model might have a better chance of finding the bad trades among them. Run on 23 December 2026, and repeated on 1-hour events when the first result was borderline.

#### Data and protocol.

Scripts `run_breakout_meta.py` and `run_breakout_meta_checks.py`. Rule unchanged (k=12, H=24, with volume = frozen, without = green); the model may only veto an entry. Features at entry: \(zb\), volume ratio, volatility ratio, past returns, ADX, hour, last 24 returns divided by sigma. Models: logistic, gradient boosting, neural network (MLP, 5 seeds). Keep the trade if the model probability of a win is at least the training base rate (one rule, not tuned). Yearly walk-forward 2021 to 2026, training events purged (exit plus 2 days before the test block), 6 trials for the deflated Sharpe. The green rule has 561 test events. 1-hour version: rule A (k=48, H=96) and rule B (k=24, H=48), the same clock times as the 4-hour rules and twice to four times as many events; 1-hour data end on 27 February 2026.

#### Pre-registered criteria.

Models, keep rule, number of seeds and the 6 trials were fixed before the run, and the pass levels are the usual ones (random-veto \(p<0.05\), deflated Sharpe above 0.95). The check with other seed sets was added after the first MLP result looked good.

#### Results.

Table [23](#tab:b06main) gives the 8-coin result: green rule 561 test events, mean net 2.6 %, Sharpe 1.51; frozen rule 404 events, 2.7 %, 1.47. Green: logistic keeps 288 events (Sharpe 1.41, \(p=0.194\)), gradient boosting 275 (1.20, \(p=0.520\)), the neural network 184 (1.68, \(p=0.001\)). Frozen: logistic 1.51 (\(p=0.049\)), gradient boosting 1.13 (\(p=0.645\)), neural network 1.35 (\(p=0.064\)). Over 2021–2026 the decisions of the neural network on the green rule keep 184 of 561 trades at a mean of 4.7 %; the vetoed trades still average 1.6 % (all trades 2.6 %). In wealth, kept trades grow $1 to 2.81, vetoed trades to 2.05, all trades to 5.58 (figures from the research log, no result file kept): the veto halves the total wealth.

<div id="tab:b06main">

| Rule                                                                    | Model                | Events | Kept | Mean all | Mean kept | Sharpe all | Sharpe kept |    DD all |   DD kept | \(p\) |  DSR |
| :---------------------------------------------------------------------- | :------------------- | -----: | ---: | -------: | --------: | ---------: | ----------: | --------: | --------: | ----: | ---: |
| <span id="tab:b06main" label="tab:b06main">\[tab:b06main\]</span> green | logistic regression  |    561 |  288 |    2.6 % |     3.0 % |       1.51 |        1.41 | \(-\)26 % | \(-\)11 % | 0.194 | 0.99 |
| green                                                                   | gradient boosting    |    561 |  275 |    2.6 % |     2.6 % |       1.51 |        1.20 | \(-\)26 % | \(-\)15 % | 0.520 | 0.95 |
| green                                                                   | neural network (MLP) |    561 |  184 |    2.6 % |     4.7 % |       1.51 |        1.68 | \(-\)26 % | \(-\)13 % | 0.001 | 1.00 |
| frozen                                                                  | logistic regression  |    404 |  209 |    2.7 % |     3.7 % |       1.47 |        1.51 | \(-\)21 % | \(-\)14 % | 0.049 | 0.99 |
| frozen                                                                  | gradient boosting    |    404 |  220 |    2.7 % |     2.5 % |       1.47 |        1.13 | \(-\)21 % | \(-\)14 % | 0.645 | 0.95 |
| frozen                                                                  | neural network (MLP) |    404 |  117 |    2.7 % |     4.1 % |       1.47 |        1.35 | \(-\)21 % | \(-\)12 % | 0.064 | 0.98 |

Model veto on the 8 coins, yearly walk-forward 2021–2026. \(p\): random veto with the same number of kept trades (trade level, optimistic). DSR counts 6 trials.

</div>

<div id="tab:b06seeds">

| Seeds                                                                       | Kept | Mean kept |  Win | Sharpe | Also kept by seeds 0 to 4 |
| :-------------------------------------------------------------------------- | ---: | --------: | ---: | -----: | ------------------------: |
| <span id="tab:b06seeds" label="tab:b06seeds">\[tab:b06seeds\]</span> 0 to 4 |  184 |    4.72 % | 64 % |   1.68 |                     100 % |
| 5 to 9                                                                      |  122 |    2.42 % | 57 % |   0.84 |                      52 % |
| 10 to 14                                                                    |  212 |    2.09 % | 55 % |   0.91 |                      44 % |
| 20 to 24                                                                    |  482 |    2.79 % | 56 % |   1.55 |                      34 % |
| all events (no veto)                                                        |  561 |    2.61 % | 56 % |   1.51 |                         – |

Neural network veto on the green rule with four disjoint sets of seeds.

</div>

#### Doubts and controls.

*Seed dependence.* The neural network is the only one that looks good on green. Over seed sets 0 to 4, 5 to 9, 10 to 14 and 20 to 24 the Sharpe of the kept trades is 1.68 for the first set and 0.84 to 1.55 for the others, against 1.51 unfiltered (Table [24](#tab:b06seeds)); the other sets keep 34 % to 52 % of the same trades as the first, so the model does not find a stable set of bad trades. *Drawdown.* A random veto that keeps the same number of trades has a drawdown of \(-\)12 % against \(-\)13 % for the model (figure from the research log): the smaller drawdown is exposure. *More events.* On 1-hour events the veto does no better: the neural network has Sharpe 0.76 on rule A and 1.23 on rule B (\(p\) 0.96 and 0.15), with seed Sharpes from 0.76, 0.43, 0.91, 1.46 (A) and 1.23, 0.36, 0.69, 1.53 (B). *Multiple testing.* The deflated Sharpe in Table [23](#tab:b06main) counts 6 trials; with 1.51 as the unfiltered Sharpe, even the best row does not clearly improve on it. *Trade-level control.* The random-veto \(p\) is at trade level, which ignores that same-week trades are correlated. Study C01 of chapter C finds that trade-level controls were more optimistic than week-block controls on 50 coins; no week-block control was run here, which can only weaken these \(p\) further.

#### What we got wrong.

The first seed set was read as a result for a day. The log then wrote that with the other seeds the Sharpe was “all at or below the unfiltered one”, but one seed set (1.55) is slightly above the unfiltered 1.51; the difference is small and the conclusion does not change. The model also vetoed good trades: the vetoed group still earns 1.6 % per trade.

#### Decision.

Dropped. The learned veto does not give a gain on the breakout that a different seed does not remove. No change to the rule.

#### Open.

Sizing by a model score (instead of a veto) was not tested on the 8 coins; it is studied on 50 coins in chapter C. Deep sequence models are not possible with about 560 events.

## Market-state gates

**Verdict card.** Question: Do breakout trades pay more when the market is in a given state (BTC trend, breadth, volatility, drawdown), and can the state be chosen automatically? Verdict: Hypothesis. Trend gates set to “on” keep trades at 3.2 % to 3.6 % against \(-\)0.1 % to 1.4 % for blocked trades, random-veto \(p\le 0.015\) (threshold 0.05). But the yearly automatic choice of the gate does worse than no gate (Sharpe 0.94 against 1.39). The gate “BTC above its 50-day average” was fixed after seeing the full-sample table. Decision: Freeze that single gate for a forward test (B08). Do not select a gate automatically.

#### Question and why now.

B04 showed that the rule earns most in falling years, which raised the question whether the market state explains when the breakout pays. If a simple state separates good trades from bad ones, the rule could skip the bad ones.

#### Data and protocol.

Scripts `run_market_state.py` and `run_market_state_wf.py`. Entry rule unchanged (green: k=12, H=24, no volume; frozen: with volume). A gate allows or blocks the entry; the state is read at the close of the previous bar. Six gates, each in both directions: BTC above its 200-day average, BTC above its 50-day average, the coin above its own 200-day average, breadth (more than half the coins above their own 50-day average), high BTC volatility (30 days against the 1-year median), BTC more than a fifth below its 1-year high. No parameter is fitted. Entries from 4 November 2018. Walk-forward 2021–2026: each year the gate with the best mean net return on earlier trades is chosen (purged), or one fixed gate is used.

#### Pre-registered criteria.

The six gates and their both directions were written before the run; trials counted for the deflated Sharpe: 24 for the first test and 26 for the walk-forward (figures from the research log). The fixed gate in the last walk-forward rows was chosen after seeing the full-sample table, so those rows are in sample for the choice.

#### Results.

Table [25](#tab:b07gates) gives the full sample. All trend gates set to “on” keep better trades: mean 3.2 % to 3.6 % against \(-\)0.1 % to 1.4 % blocked, Sharpe 1.61 to 1.77, drawdown \(-\)20 % to \(-\)12 %, \(p\le0.015\). The 50-day gate is the clearest (kept 3.4 %, blocked \(-\)0.1 %, \(p=0.000\), Sharpe 1.77, drawdown \(-\)20 %, better in 7 of 8 years). Every “off” side is bad: the kept trades of the “off” side average \(-\)0.1 % to 1.4 %. High volatility has no effect (\(p=0.47\)); the drawdown gate set to “on” is worse (kept 1.7 %, blocked 3.3 %, \(p=0.97\)). For the frozen rule the order is the same (\(p\) from 0.003 to 0.019 for the trend gates). The walk-forward gives: The gate chosen each year from earlier data is worse than no gate: green 0.94 against 1.39, frozen 0.74 against 1.36. In 2022 it chose the 50-day gate and the kept trades averaged \(-\)3.2 % against \(-\)0.6 % for all trades; for the frozen rule it chose high volatility in 5 of 6 years, which is noise. The fixed 50-day gate gives Sharpe 1.71, drawdown \(-\)20 %, return 30 % a year against 29 % without it, deflated Sharpe 0.98 (26 trials) and \(p=0.003\) (frozen: 1.59 against 1.36, \(p=0.010\)).

<div id="tab:b07gates">

| Gate                                                                                               | Side | Kept |  Mean kept |  Mean vet. | \(p\) | Sharpe |        DD | Years |
| :------------------------------------------------------------------------------------------------- | :--- | ---: | ---------: | ---------: | ----: | -----: | --------: | ----: |
| <span id="tab:b07gates" label="tab:b07gates">\[tab:b07gates\]</span> BTC above its 200-day average | on   |  471 |      3.6 % |      0.5 % | 0.001 |   1.69 | \(-\)14 % | 5 / 7 |
| BTC above its 200-day average                                                                      | off  |  252 |      0.5 % |      3.6 % | 1.000 |   0.18 | \(-\)23 % | 2 / 7 |
| BTC above its 50-day average                                                                       | on   |  539 |      3.4 % | \(-\)0.1 % | 0.000 |   1.77 | \(-\)20 % | 7 / 8 |
| BTC above its 50-day average                                                                       | off  |  184 | \(-\)0.1 % |      3.4 % | 1.000 |   0.02 | \(-\)23 % | 1 / 8 |
| BTC 30-day volatility above its 1-year median                                                      | on   |  304 |      2.5 % |      2.5 % | 0.472 |   0.85 | \(-\)23 % | 3 / 9 |
| BTC 30-day volatility above its 1-year median                                                      | off  |  419 |      2.5 % |      2.5 % | 0.521 |   1.21 | \(-\)20 % | 6 / 9 |
| BTC more than 20 % below its 1-year high                                                           | on   |  372 |      1.7 % |      3.3 % | 0.971 |   0.76 | \(-\)22 % | 2 / 6 |
| BTC more than 20 % below its 1-year high                                                           | off  |  351 |      3.3 % |      1.7 % | 0.030 |   1.36 | \(-\)13 % | 4 / 6 |
| more than half of the coins above their 50-day average                                             | on   |  494 |      3.3 % |      0.7 % | 0.001 |   1.61 | \(-\)19 % | 6 / 9 |
| more than half of the coins above their 50-day average                                             | off  |  229 |      0.7 % |      3.3 % | 0.999 |   0.26 | \(-\)25 % | 3 / 9 |
| coin above its own 200-day average                                                                 | on   |  433 |      3.2 % |      1.4 % | 0.015 |   1.62 | \(-\)12 % | 5 / 8 |
| coin above its own 200-day average                                                                 | off  |  290 |      1.4 % |      3.2 % | 0.986 |   0.46 | \(-\)19 % | 3 / 8 |

Green rule by market state, November 2018 to December 2026. Kept and vetoed: mean net return per trade; \(p\): random veto with the same number of trades; years: calendar years in which kept trades beat blocked ones.

</div>

#### Doubts and controls.

*The gates are one idea.* The four trend gates are correlated over trades (0.28 to 0.74, figure from the research log), so they are not four confirmations. *Chosen after the fact.* The 50-day gate was picked from the full-sample table; the fixed-gate walk-forward is therefore not out of sample for that choice. Control: the automatic choice, which has no hindsight, fails; the proper tests are the 50 coins (B09) and the forward test (B08). *Trade-level control.* The random-veto \(p\) is optimistic for correlated trades; the week-block control was added in B09. *No gain in return.* The gate removes losers and some exposure: return per year is 30 % with the gate against 29 % without it, so the gain is a higher Sharpe and a lower drawdown, not more money. *Few regimes.* The sample has two clear bear markets (2018 and 2022), and the gate is mostly a statement about them.

#### What we got wrong.

The claim of B04 that the rule is a bear-market earner was too general: below the 50-day trend, kept trades earn about zero. We also expected a year-by-year selection to improve the result; it does the opposite, because the selector picks noise gates in some years.

#### Decision.

Hypothesis, not validated. One gate is frozen in B08. No selection of the gate by a procedure.

#### Open.

No test of a different trend length for the gate (only fixed lengths were written in advance). The correlation of the gates with the 2018 and 2022 bear markets is not separated from a pure trend effect.

## Freeze of the BTC above 50-day average gate

**Verdict card.** Question: Can the market-state gate of B07 be fixed now so that future trades give an independent test of it? Verdict: Frozen on 14 December 2026, 16:00 (commit 02272eb). In-sample baseline: 422 of 532 entries kept, mean 3.22 % against 0.00 % for the blocked ones, week-block bootstrap 5th percentile 2.0 %, \(p=0.000\). Forward gated trades scored: none of 100. Decision: Freeze 2 of the project. Wait for 100 forward gated trades (about 23 months, estimated); accept or reject by the rule below.

#### Question and why now.

A gate chosen after seeing the data cannot be confirmed with the same data (B07). Freezing it before any new bar exists turns the next trades into a test. It was frozen on 23 December 2026, directly after B07 and before B09, so the 50 coins of B09 do not count as forward evidence either.

#### Data and protocol.

Script `frozen_gate.py`, specification in `frozen_gate.json`. Rule: the frozen breakout (B01) is taken only if the BTC close of the previous bar is above its 300-bar average (4-hour bars, which is 50 days). Same 8 coins, fee 0.1 % per side. The freeze timestamp is the last local bar (14 December 2026, 16:00); the file was written on 2026-12-23. The file stores the commit and the hashes of the code, and the script warns when they change. Entries after the timestamp count as forward; the breakout script of B01 and its file were not touched.

#### Pre-registered criteria.

Written in `frozen_gate.json` before any forward trade. Accept if the mean of kept trades is positive, the week-block bootstrap 5th percentile of the kept mean is positive, the random-veto \(p\) is below 0.05 and the kept mean is above the blocked mean, once 100 forward gated trades exist. Reject if there are at least 100 gated trades and the kept mean is not positive or not above the blocked mean. Otherwise: inconclusive, keep collecting.

#### Results.

Baselines stored at the freeze are in Table [26](#tab:b08base). From 4 November 2018 to the freeze: 422 of 532 entries are kept, with mean 3.22 % and win rate 60 %, against 0.00 % for the 110 blocked entries. From 2021: 321 of 396 kept at 3.23 %, blocked \(-\)0.77 %. These baselines are in sample for the choice of the gate: they are the starting point, not evidence. Forward: no bar exists after the freeze timestamp in the data used, so no forward gated trade has been scored; the first run reports none of 100. The state is “inconclusive”.

<div id="tab:b08base">

| Window                                                                                         | Entries | Kept | Mean kept | Mean blocked | Bootstrap 5th | \(p\) |
| :--------------------------------------------------------------------------------------------- | ------: | ---: | --------: | -----------: | ------------: | ----: |
| <span id="tab:b08base" label="tab:b08base">\[tab:b08base\]</span> Entries 4 Nov 2018 to freeze |     532 |  422 |    3.22 % |       0.00 % |         2.0 % | 0.000 |
| Entries 2021 to freeze                                                                         |     396 |  321 |    3.23 % |  \(-\)0.77 % |         1.8 % | 0.000 |

Baselines stored in `frozen_gate.json`. Mean of kept and blocked entries; bootstrap: week-block 5th percentile of the kept mean; \(p\): random veto.

</div>

#### Doubts and controls.

*Hindsight.* The gate was chosen after seeing all earlier data, so the baseline overstates what to expect; the forward test is the only unbiased evidence. *Power.* Roughly 52 kept trades per year (estimated from the baseline) means about 23 months to reach 100 trades; and the breakout itself has had no entry since its own freeze (B01), so the gate cannot be tested before the market produces new signals. *Two overlapping freezes.* The breakout (B01) and the gate are scored on the same trades; a gate that works only because the breakout works would pass both tests, so the gate verdict compares kept with blocked trades, not with zero. *Stamp.* The timestamp is the data end, not the time of writing; the nine days between them hold no scored trade.

#### What we got wrong.

Nothing found in the freeze files. One point to read with care: the log states the baseline bootstrap as a lower bound of the mean, which is what the file holds, and not a bound of the difference between kept and blocked, which is what the accept rule compares in B09.

#### Decision.

Frozen. The rule above decides; nothing is changed before 100 forward gated trades exist, and no re-scoring may change the baseline.

#### Open.

The forward evidence: run `frozen_gate.py` after `fetch_klines.py` every few weeks. A gate verdict from the same dates as the breakout verdict is not independent of it.

## The same study on 50 other coins

**Verdict card.** Question: Do the breakout and the 50-day BTC gate hold on 50 coins that were not used before? Verdict: Kept as a second-universe check, not a second period. Breakout without gate: mean 2.3 % (green) and 2.7 % (frozen), Sharpe 1.30 and 1.40. 50-day gate: kept 3.3 % against blocked \(-\)0.3 %, week-block bootstrap 5th percentile of the difference \(+\)1.5 points, \(p=0.002\) (threshold 0.05). The other gates fail this stricter test (\(p\) 0.08 to 0.27). Decision: The gate stays a hypothesis until the forward test of B08. No new selection.

#### Question and why now.

B07 tested the gates on the coins that were used to find the breakout. A rule that is only good on those coins is probably overfitted to them. Run on 23 December 2026, after the freeze of the gate.

#### Data and protocol.

Binance USDT perpetuals, 1-hour data rebuilt as complete 4-hour bars, January 2021 to September 2026 (data end 30 September 2026). Universe: 50 coins that are not among the 8 and are not gold or silver tokens; it includes coins that ended (LUNA, MATIC, EOS) and many recent listings. Rules, gates and fee (0.1 % per side) are unchanged; the gates are the fixed ones of B07 and B08. Funding is not modelled here (B10). Trades start in 2021 because of the warm-up of the gate. Controls: random veto, then the week-block bootstrap of the difference between kept and blocked trades, which is the more demanding test.

#### Pre-registered criteria.

Rules, gates, costs and the single fixed gate were fixed before the run (the gate from B08); the pass level is \(p<0.05\) on the week-block bootstrap and a positive 5th percentile. The conclusion that only the 50-day gate transfers is read after the run, among the gates tested, so it is a statement of this sample.

#### Results.

Table [27](#tab:b09sum) gives the summary. Breakout without gate: green 2 173 trades, Sharpe 1.30, drawdown \(-\)15 %, CAGR 24 %; frozen 1 596 trades, 1.40, \(-\)10 %. With the fixed 50-day gate: green Sharpe 1.45, drawdown \(-\)12 %, same return per year; frozen 1.57, \(-\)9 %. The 200-day gate, the breadth gate and the own-average gate pass the random-veto test but not the week-block bootstrap. The gate chosen every year from earlier data again does worse than no gate (green 1.20 against 1.30, frozen 1.17 against 1.40) and picks high volatility in 4 years.

<div id="tab:b09sum">

| Rule                                                                 | Variant                                 | Trades |  Mean |  Win | Return/yr | Sharpe |        DD |  DSR |
| :------------------------------------------------------------------- | :-------------------------------------- | -----: | ----: | ---: | --------: | -----: | --------: | ---: |
| <span id="tab:b09sum" label="tab:b09sum">\[tab:b09sum\]</span> green | No gate                                 |   2173 | 2.3 % | 48 % |      24 % |   1.30 | \(-\)15 % | 0.88 |
| green                                                                | Fixed gate: btc50, on                   |   1563 | 3.3 % | 51 % |      24 % |   1.45 | \(-\)12 % | 0.93 |
| green                                                                | Fixed gate: btc200, on                  |   1318 | 2.9 % | 49 % |      19 % |   1.23 | \(-\)13 % | 0.86 |
| green                                                                | Fixed gate: breadth, on                 |   1188 | 2.6 % | 49 % |      15 % |   1.11 | \(-\)17 % | 0.73 |
| green                                                                | Fixed gate: own200, on                  |   1034 | 3.2 % | 49 % |      16 % |   1.33 |  \(-\)9 % | 0.93 |
| green                                                                | Gate chosen each year from earlier data |    993 | 2.9 % | 48 % |      16 % |   1.20 | \(-\)14 % | 0.91 |
| frozen                                                               | No gate                                 |   1596 | 2.7 % | 49 % |      22 % |   1.40 | \(-\)10 % | 0.95 |
| frozen                                                               | Fixed gate: btc50, on                   |   1172 | 3.9 % | 53 % |      22 % |   1.57 |  \(-\)9 % | 0.99 |
| frozen                                                               | Fixed gate: btc200, on                  |    992 | 3.4 % | 51 % |      17 % |   1.29 | \(-\)10 % | 0.94 |
| frozen                                                               | Fixed gate: breadth, on                 |    905 | 3.3 % | 51 % |      15 % |   1.29 |  \(-\)9 % | 0.92 |
| frozen                                                               | Fixed gate: own200, on                  |    791 | 3.7 % | 49 % |      15 % |   1.40 |  \(-\)9 % | 0.95 |
| frozen                                                               | Gate chosen each year from earlier data |    761 | 3.0 % | 46 % |      14 % |   1.17 | \(-\)14 % | 0.92 |

50 other coins, January 2021 to September 2026. DSR counts 26 combinations. The fixed gates are those of the main study, with no new selection.

</div>

#### Doubts and controls.

*Same dates, same BTC.* The coins are new but the dates and the BTC series are the same, so this is a second universe, not a second period. Control: split by period: 2021–2023 alone is not significant (kept 2.9 %, blocked 1.3 %, \(p=0.17\)); 2024–2026 is (kept 3.6 %, blocked \(-\)2.0 %, \(p=0.003\)). The kept trades are better in 5 of 6 calendar years. *Survivorship.* Coins that ended (LUNA, MATIC, EOS) are included, which limits but does not remove it. *Funding and thin markets.* Funding is added in B10; execution costs of thin altcoins are measured in chapter C. *Trade-level control.* The random-veto test is more favourable than the week-block bootstrap (this is why the other gates pass one and fail the other). *Concentration.* The gain is concentrated in 2021 and in 2024–2026.

#### What we got wrong.

The log summary called the result “confirmed in aggregate on new coins”. The period split shows that the early period does not reach the threshold, so “confirmed” is too strong; “second-universe check, positive in the late period” is the accurate statement.

#### Decision.

The breakout is kept on the new coins (positive in all variants, Sharpe above one). The gate is kept as a hypothesis, supported by a second universe but not by a second period.

#### Open.

The forward test (B08), and any test on a different venue or period. The result depends on one long BTC trend gate.

## Real funding of the perpetuals

**Verdict card.** Question: Does the funding that a long perpetual position pays or receives remove the breakout edge or the benefit of the gate? Verdict: Kept. Green rule, no gate: Sharpe 1.30 without funding, 1.32 with real funding and 1.19 if credits are ignored (pay-only). Gate benefit (week-block bootstrap 5th percentile, in points): \(+\)1.5 without funding, \(+\)0.9 real, \(+\)1.4 pay-only; \(p\) stays below 0.05 in all three. Decision: Funding is not a reason to drop the rule. The pay-only case is the prudent one and is kept as the reference.

#### Question and why now.

B09 used perpetual prices without funding. Longs pay funding when the market is long-heavy, which is the case in rises, which is when the breakout buys; this could remove the edge. Run on 23 December 2026.

#### Data and protocol.

Scripts `export_perp_funding.py` and `run_newdata_funding.py`. Binance funding rates of the 50 coins, with intervals of 1, 2, 4 or 8 hours, charged to the long per bar held (rate times notional); a settlement at the entry open counts, at the exit open it does not; a missing settlement costs nothing. Two versions: real (credits and payments) and pay-only (negative rates ignored). Same trades, gates and fee as B09.

#### Pre-registered criteria.

The pay-only variant was added in advance as the prudent case because credits come from thin coins. No numeric pass level beyond the bootstrap \(p<0.05\) of B09.

#### Results.

Funding per trade on the green rule (figures from the research log, no result file kept): median payment 0.11 %, 81 % of the 2 173 trades pay, but 50 trades receive more than 2 % each (squeezes in thin coins), so the mean is a credit of \(-\)0.07 %. Blocked trades (BTC below its trend) receive 0.5 % on average, kept trades pay 0.1 %. Table [28](#tab:b10) gives the effect. Green, no gate: Sharpe 1.30 \(\to\) 1.32 (real) and 1.19 (pay-only); with the gate 1.45 \(\to\) 1.40 and 1.34. Frozen: no gate 1.40 \(\to\) 1.44 and 1.30; gate 1.57 \(\to\) 1.53 and 1.47. Gate bootstrap and \(p\): green \(+\)1.5 / 0.002 (none), \(+\)0.9 / 0.007 (real), \(+\)1.4 / 0.003 (pay-only); frozen \(+\)1.3 / 0.007 and \(+\)1.8 / 0.002.

<div id="tab:b10">

| Rule                                                        | Funding  | Variant                  | Trades |  Mean | Return/yr | Sharpe |        DD |     Bootstrap |
| :---------------------------------------------------------- | :------- | :----------------------- | -----: | ----: | --------: | -----: | --------: | ------------: |
| <span id="tab:b10" label="tab:b10">\[tab:b10\]</span> green | none     | No gate                  |   2173 | 2.3 % |      24 % |   1.30 | \(-\)15 % |             – |
| green                                                       | none     | BTC above 50-day average |   1563 | 3.3 % |      24 % |   1.45 | \(-\)12 % | 1.4 % / 0.006 |
| green                                                       | real     | No gate                  |   2173 | 2.3 % |      25 % |   1.32 | \(-\)13 % |             – |
| green                                                       | real     | BTC above 50-day average |   1563 | 3.2 % |      23 % |   1.40 | \(-\)12 % | 0.8 % / 0.013 |
| green                                                       | pay only | No gate                  |   2173 | 2.1 % |      22 % |   1.19 | \(-\)16 % |             – |
| green                                                       | pay only | BTC above 50-day average |   1563 | 3.0 % |      22 % |   1.34 | \(-\)12 % | 1.3 % / 0.008 |
| frozen                                                      | none     | No gate                  |   1596 | 2.7 % |      22 % |   1.40 | \(-\)10 % |             – |
| frozen                                                      | none     | BTC above 50-day average |   1172 | 3.9 % |      22 % |   1.57 |  \(-\)9 % | 1.9 % / 0.002 |
| frozen                                                      | real     | No gate                  |   1596 | 2.8 % |      23 % |   1.44 | \(-\)10 % |             – |
| frozen                                                      | real     | BTC above 50-day average |   1172 | 3.8 % |      21 % |   1.53 |  \(-\)9 % | 1.2 % / 0.009 |
| frozen                                                      | pay only | No gate                  |   1596 | 2.5 % |      20 % |   1.30 | \(-\)10 % |             – |
| frozen                                                      | pay only | BTC above 50-day average |   1172 | 3.7 % |      20 % |   1.47 |  \(-\)9 % | 1.8 % / 0.003 |

Effect of funding, 50 coins, January 2021 to September 2026. Bootstrap: week-block 5th percentile of kept minus blocked, and \(p\).

</div>

#### Doubts and controls.

*Credits from thin coins.* The credits come from a few squeezes; they may not be capturable. Control: the pay-only variant, in which the gate keeps its significance (green \(p=0.003\), frozen \(p=0.002\)). *The gate looks weaker with real funding.* The 5th percentile of the gate falls from \(+\)1.5 to \(+\)0.9 points because falling-market trades, which the gate blocks, earn funding; this is a real effect on the gate, not on the breakout. *Missing settlements.* A settlement that is missing is assumed to cost nothing, which can understate the cost; the share of missing settlements was not measured. *Position cost beyond funding.* Spread and impact are in chapter C.

#### What we got wrong.

Nothing found in the numbers shown. The funding summary of the log (shares and counts) has no result file: the values are taken from the research log and could not be reproduced here from the stored files.

#### Decision.

The breakout and the gate survive funding. Funding is not added to the frozen rules (B01, B08), which are scored on the 8 spot coins; the pay-only case is the reference for any perpetual implementation.

#### Open.

Funding on the 8 original coins over the full sample. A cost model for the missing settlements. Test with the real funding of the forward period.

## Robustness: walk-forward curves, stability in time and synthesis

**Verdict card.** Question: Is the breakout stable over time, robust to a yearly re-choice of its parameters, and how does it compare with the other strategies in daily returns? Verdict: Breakout kept, as watch-only; gate stays a hypothesis. Daily-return Sharpe over the full sample: frozen 1.51, green 1.51, buy-and-hold 0.79; in the two halves of the sample: frozen 1.69 and 1.30 (buy-and-hold 1.14 and 0.32). Not robust to a wide search (B05). Second half weaker for nearly every strategy. Decision: Keep the breakout as the retained signal; keep the gate as a hypothesis until the forward test; drop the rules that failed.

#### Question and why now.

After the individual studies the question is whether the result is a property of the whole sample or of one period, and which techniques should be kept. Run on 23 December 2026, with figures and a table that put every tested strategy on the same daily footing.

#### Data and protocol.

Scripts `wfo_curves.py` (rebuilds the yearly walk-forward series of B05 without changing it) and `synthesis_series.py`; series in `wfo_series.csv` and `synthesis_series_crypto.csv`. Metrics are computed on *daily* net returns (365 days a year), so the Sharpe differs from the 4-hour values of B01 and B05 by up to about a tenth (the frozen rule: 1.51 daily, 1.41 at 4 hours); the two must not be mixed in one table. 8 coins to 14 December 2026; 50 coins to 30 September 2026.

#### Pre-registered criteria.

None. The stability measures (Sharpe in each half, positive calendar years, worst year, worst 12 months) were chosen to describe robustness, not to pass a threshold; no result in this study is a test.

#### Results.

Walk-forward (Table [29](#tab:b11wfo)): the best-variant selector on 12 variants has Sharpe 1.46, CAGR 30.6 %, drawdown \(-\)33 %; on 96 variants 1.04 and \(-\)49 %; averaging the top 5 of 96 gives 1.48; the frozen rule fixed from the start (hindsight) has 1.85 and \(-\)21 %; the mean of the 12 variants without selection 1.61 and \(-\)20 %; buy-and-hold 0.93 with a drawdown of \(-\)82 %, and 10.2 % a year with \(-\)19 % at the exposure of the selector. Full sample (daily): green CAGR 34 %, Sharpe 1.51, drawdown \(-\)24 %; frozen 27 %, 1.51, \(-\)21 %; buy-and-hold of 8 coins 36 %, 0.79, \(-\)82 %. Since 2021 the gate raises the Sharpe from 1.58 to 1.76 (green) and from 1.63 to 1.71 (frozen) and lowers the CAGR from 34 % to 30 % and from 25 % to 23 %. On the 50 coins: green 1.37, frozen 1.50, with the gate 1.55 and 1.70, buy-and-hold 0.88 with a drawdown of \(-\)81 %.

<div id="tab:b11wfo">

| Strategy                                                                                      |   CAGR | Sharpe |    Max DD |      Halves |
| :-------------------------------------------------------------------------------------------- | -----: | -----: | --------: | ----------: |
| <span id="tab:b11wfo" label="tab:b11wfo">\[tab:b11wfo\]</span> WFO, best variant, 12 variants | 30.6 % |   1.46 | \(-\)33 % | 1.89 / 1.01 |
| WFO, average of top 5, 12 variants                                                            | 31.4 % |   1.69 | \(-\)28 % | 2.17 / 1.19 |
| WFO, best variant, 96 variants                                                                | 27.6 % |   1.04 | \(-\)49 % | 1.24 / 0.81 |
| WFO, average of top 5, 96 variants                                                            | 37.2 % |   1.48 | \(-\)36 % | 2.02 / 0.84 |
| WFO, average of top 10, 96 variants                                                           | 34.9 % |   1.52 | \(-\)31 % | 2.10 / 0.84 |
| Frozen rule, fixed (hindsight)                                                                | 30.7 % |   1.85 | \(-\)21 % | 2.22 / 1.45 |
| No selection: mean of 12 variants                                                             | 22.6 % |   1.61 | \(-\)20 % | 2.13 / 1.11 |
| Buy and hold, 8 coins                                                                         | 51.2 % |   0.93 | \(-\)82 % | 1.33 / 0.40 |
| Buy and hold at the exposure of the WFO                                                       | 10.2 % |   0.92 | \(-\)19 % | 1.30 / 0.41 |

Walk-forward breakout, out of sample 2020 to 14 December 2026, daily net returns. Last column: Sharpe in the first and the second half of the sample.

</div>

<div id="tab:b11robust">

| Strategy                                                                                    | Sharpe | 1st / 2nd half | Years \(>0\) | Worst year | Worst 12 m |
| :------------------------------------------------------------------------------------------ | -----: | :------------: | -----------: | ---------: | ---------: |
| <span id="tab:b11robust" label="tab:b11robust">\[tab:b11robust\]</span> Buy & hold, 8 coins |   0.79 |  1.14 / 0.32   |          5/9 |  \(-\)73 % |  \(-\)80 % |
| Breakout green, 8 coins                                                                     |   1.51 |  1.82 / 1.15   |          7/9 |  \(-\)13 % |  \(-\)23 % |
| Breakout frozen, 8 coins                                                                    |   1.51 |  1.69 / 1.30   |          8/9 |   \(-\)9 % |  \(-\)20 % |
| Green + gate, 8 coins (2021+)                                                               |   1.76 |  1.60 / 1.96   |          5/6 |  \(-\)14 % |  \(-\)14 % |
| Frozen + gate, 8 coins (2021+)                                                              |   1.71 |  1.66 / 1.76   |          5/6 |   \(-\)5 % |  \(-\)10 % |
| Green, 50 other coins                                                                       |   1.37 |  1.61 / 1.11   |          6/6 |        1 % |  \(-\)10 % |
| Green + gate, 50 other coins                                                                |   1.55 |  1.57 / 1.53   |          5/6 |   \(-\)6 % |   \(-\)7 % |
| WFO best variant, 12 grid                                                                   |   1.46 |  1.89 / 1.01   |          5/7 |  \(-\)12 % |  \(-\)33 % |
| WFO top 5, 12 grid                                                                          |   1.69 |  2.17 / 1.19   |          5/7 |   \(-\)8 % |  \(-\)28 % |
| WFO best variant, 96 grid                                                                   |   1.03 |  1.24 / 0.81   |          5/7 |  \(-\)41 % |  \(-\)47 % |
| WFO top 5, 96 grid                                                                          |   1.48 |  2.02 / 0.84   |          5/7 |  \(-\)22 % |  \(-\)36 % |
| MAD, all trades, 8 coins                                                                    |   1.19 |  1.75 / 0.43   |          5/9 |  \(-\)38 % |  \(-\)49 % |
| 12-month trend, 8 coins                                                                     |   0.92 |  0.95 / 0.89   |          5/8 |   \(-\)3 % |   \(-\)8 % |
| 12-month trend, 75 ETFs and futures                                                         |   0.99 |  1.13 / 0.83   |        19/25 |   \(-\)3 % |   \(-\)6 % |

Stability in time. Sharpe on daily net returns over the full sample, then over the first and second half; positive calendar years among years with at least 180 days of data; worst calendar year; worst rolling 12-month return. Gate rows start in 2021, WFO rows in 2020.

</div>

#### Doubts and controls.

*Method.* Daily and 4-hour Sharpe differ; each table uses one of them and says which. *Second half.* The frozen rule has Sharpe 1.69 in the first half and 1.30 in the second; buy-and-hold has 1.14 and 0.32, so part of the fall is the market; the gate holds up better in the second half (frozen with gate 1.71 and 1.74), but the gate was chosen after seeing these data (B07). *Selection.* The mean of the 12 variants without selection is the most stable row in Table [29](#tab:b11wfo); selection adds drawdown. *Same data.* The WFO is on the same sample as the grid; the 50-coin series are a second universe, not a second period (B09). *Exposure.* Buy-and-hold scaled to the exposure of the selector has the same Sharpe as full buy-and-hold, so the Sharpe of the rule is not an exposure effect, but its low drawdown is.

#### What we got wrong.

Nothing found in the numbers of this study. An earlier summary in the log wrote “Sharpe above 1 in both halves” for the breakout; this holds for the fixed rules (1.30 at the lowest) and only barely for the walk-forward of 12 variants (1.46 overall, second half in Table [29](#tab:b11wfo)).

#### Decision.

Retain the breakout as the watch-only signal; retain the gate as a hypothesis until its forward verdict; retain the methods (exposure-matched benchmark, permutation test, week-block bootstrap, weekly deflated Sharpe, freeze then forward). Drop MAD alone, the model veto, the `dz` filter, yearly gate selection and wide variant searches.

#### Open.

Everything depends on the forward test (B01, B08), which has not produced a trade. The second-half weakness of nearly all strategies is not explained; it may be the market, a decay of the effect or both, and the data cannot separate them.

# Sizing, costs and the freezes

This chapter follows one thread: the breakout rule of Part I gives a trade at each signal, and the studies below ask whether a model, a volatility estimate or an extra data source can set the *size* of each trade better than an equal weight. It also measures what real execution costs, and it records the five rules that are frozen for a forward test. The studies are in the order in which they were run, on 23 and 24 December 2026. Two warnings apply to all of them. First, the sizing gains are small, they are measured on the same trades that were used to choose the rules, and the weightings tried on these trades add up to many (see the counts in each study). Second, no forward trade exists yet: the only test that is independent of the choices is still to come (study [3.15](#st:C14-state-freezes)).

## Model on the breakout trades of 50 coins: veto and position sizing

**Verdict card.** Question: Can a model trained on the entry features of past breakout trades veto the bad trades, or set the size of each trade, better than chance, on 50 coins? Verdict: Veto: unreliable (week-block \(p\) of the logistic veto 0.039 for green and 0.090 for frozen, gradient boosting and MLP above the level of 0.05, MLP unstable over seeds). Sizing by logistic or MLP: a small gain, frozen-rule Sharpe from 1.02 to 1.16 (logistic, proportional weight, week-block \(p=0.003\)); gradient boosting: nothing. Recent, one universe, 18 combinations tried. Decision: Hypothesis, not validated. The proportional logistic rule is frozen for a forward test in study C02.

#### Question and why now.

On the 8 original coins the model veto had been unreliable (Part I). The rule trades 50 coins since the data of the second universe were added, which gives about three times more trades, so the test was repeated. A second use of the same model was added: instead of removing a trade, change its size according to the model score. Sizing keeps all trades and so needs less from the model than a veto.

#### Data and protocol.

Events come from `run_newdata.py`: breakout signals of the 50 perpetual contracts, 4-hour bars, coins with at least 200 days of history. Two versions of the rule are scored: “green” (breakout without the volume filter, 1 924 test trades) and “frozen” (with the volume spike filter, 1 404 test trades). Test years are 2022 to September 2026; the 2021 block is not scored because it has too few training trades. Models: logistic regression on 11 entry features (standardised, \(C=0.1\)), gradient boosting, and an MLP with 5 seeds. Walk-forward by calendar year: a block is predicted by a model trained only on trades whose exit, plus 2 days, is before the block. Weights: proportional \(w=\mathrm{clip}(p/b,0,2)\) and steep \(w=\mathrm{clip}(1+5(p-b),0,2)\), where \(p\) is the score and \(b\) the win rate of the training trades. Scripts: `run_newdata_meta.py`, `run_newdata_meta_checks.py` (4 disjoint seed sets for the MLP, week-block bootstrap), `run_newdata_meta_gate.py` (overlap with the BTC gate). Results: `newdata_meta.csv`, `newdata_meta_checks.csv`, `newdata_meta_years.csv`, `newdata_meta_gate.csv`. Not used: the first 200 days of each coin, any trade after its block, funding costs, and the 8 original coins.

#### Pre-registered criteria.

The two weighting formulas, the keep rule of the veto (same as `run_breakout_meta.py`) and the number of combinations counted for the deflated Sharpe ratio (\(18\): 2 rules, 3 models, 3 uses) were written before the run. Controls were: random veto and shuffled weights (2 000 draws), then a week-block bootstrap, because trades of the same week on many coins are correlated and the trade-level controls are optimistic. No separate pass level was written for the sizing gain beyond the usual level \(p<0.05\).

#### Results.

Table [31](#tab:c01main) gives the 18 combinations. Equal-weight Sharpe is 0.90 (green) and 1.02 (frozen), with a mean trade of 1.8 % and 2.1 %. The logistic veto raises the Sharpe to 1.16 and 1.19; the gradient boosting veto does not help (0.80 and 1.02) and the MLP veto helps only for green. Sizing with the logistic or the MLP raises the Sharpe in all eight combinations of model, weight form and rule (the smallest rise is frozen rule, MLP, proportional: 1.09 against 1.02; the largest is frozen rule, logistic, steep: 1.27); the gain per trade is between 0.2 and 0.7 point on a mean trade of about two percent, the correlation between score and trade return is only 0.06 to 0.09, and the mean weight is 0.92 to 0.97. Gradient boosting gives no sizing gain (week-block \(p\) at least 0.079 for the frozen rule and 0.234 for green).

<div id="tab:c01main">

| Rule                                                                    | Model             | Use         | Mean weight | Sharpe all trades | Sharpe model | \(p\) |  DSR |
| :---------------------------------------------------------------------- | :---------------- | :---------- | ----------: | ----------------: | -----------: | ----: | ---: |
| <span id="tab:c01main" label="tab:c01main">\[tab:c01main\]</span> green | logistic          | veto        |        0.46 |              0.90 |         1.16 | 0.013 | 0.77 |
| green                                                                   | logistic          | size, prop  |        0.97 |              0.90 |         1.00 | 0.002 | 0.66 |
| green                                                                   | logistic          | size, steep |        0.94 |              0.90 |         1.05 | 0.005 | 0.70 |
| green                                                                   | gradient boosting | veto        |        0.46 |              0.90 |         0.80 | 0.606 | 0.46 |
| green                                                                   | gradient boosting | size, prop  |        0.98 |              0.90 |         0.91 | 0.342 | 0.56 |
| green                                                                   | gradient boosting | size, steep |        0.97 |              0.90 |         0.93 | 0.224 | 0.57 |
| green                                                                   | neural net        | veto        |        0.42 |              0.90 |         1.05 | 0.024 | 0.61 |
| green                                                                   | neural net        | size, prop  |        0.96 |              0.90 |         1.02 | 0.000 | 0.67 |
| green                                                                   | neural net        | size, steep |        0.92 |              0.90 |         1.14 | 0.000 | 0.75 |
| frozen                                                                  | logistic          | veto        |        0.49 |              1.02 |         1.19 | 0.036 | 0.91 |
| frozen                                                                  | logistic          | size, prop  |        0.96 |              1.02 |         1.16 | 0.000 | 0.87 |
| frozen                                                                  | logistic          | size, steep |        0.92 |              1.02 |         1.27 | 0.001 | 0.93 |
| frozen                                                                  | gradient boosting | veto        |        0.48 |              1.02 |         1.02 | 0.271 | 0.76 |
| frozen                                                                  | gradient boosting | size, prop  |        0.97 |              1.02 |         1.12 | 0.104 | 0.82 |
| frozen                                                                  | gradient boosting | size, steep |        0.95 |              1.02 |         1.18 | 0.121 | 0.85 |
| frozen                                                                  | neural net        | veto        |        0.46 |              1.02 |         0.92 | 0.179 | 0.57 |
| frozen                                                                  | neural net        | size, prop  |        0.97 |              1.02 |         1.09 | 0.002 | 0.79 |
| frozen                                                                  | neural net        | size, steep |        0.95 |              1.02 |         1.12 | 0.009 | 0.78 |

Model veto and sizing on the breakout trades of 50 coins (2022 to September 2026). Sharpe of the weighted trades; \(p\) is the random-veto or shuffled-weights control at trade level (optimistic); DSR counts \(18\) combinations.

</div>

<div id="tab:c01years">

| Rule                                                                       | Year | Trades |     Plain |  Logistic |       MLP | Corr. logistic | Corr. MLP |
| :------------------------------------------------------------------------- | :--- | -----: | --------: | --------: | --------: | -------------: | --------: |
| <span id="tab:c01years" label="tab:c01years">\[tab:c01years\]</span> green | 2022 |    300 | \(-\)0.31 | \(-\)0.02 | \(-\)0.10 |           0.06 |      0.07 |
|                                                                            | 2023 |    463 |      2.19 |      2.38 |      2.29 |           0.07 |      0.04 |
|                                                                            | 2024 |    481 |      2.77 |      2.85 |      2.82 |           0.02 |      0.01 |
|                                                                            | 2025 |    326 |      0.02 |      0.49 |      0.62 |           0.18 |      0.20 |
|                                                                            | 2026 |    354 |      3.19 |      3.36 |      3.76 |           0.04 |      0.11 |
| frozen                                                                     | 2022 |    212 |      0.76 |      1.16 |      1.06 |           0.10 |      0.10 |
|                                                                            | 2023 |    374 |      2.07 |      2.26 |      2.15 |           0.05 |      0.03 |
|                                                                            | 2024 |    312 |      3.23 |      3.51 |      3.36 |           0.08 |      0.04 |
|                                                                            | 2025 |    221 |      0.52 |      1.09 |      1.01 |           0.19 |      0.18 |
|                                                                            | 2026 |    285 |      3.36 |      3.87 |      3.83 |           0.10 |      0.08 |

Mean trade return by year (percent), plain and weighted by the proportional logistic and the MLP (gain concentrated in recent years).

</div>

#### Doubts and controls.

*Trade-level controls are optimistic.* For the green logistic veto the random-veto \(p\) is 0.013 and the week-block \(p\) is 0.039. For the veto all week-block \(p\) of the frozen rule are above 0.05 (logistic 0.090), so the veto is not retained. *Seed dependence of the MLP.* Over 4 disjoint seed sets, the MLP veto week-block \(p\) goes from 0.052 to 0.190 (green) and from 0.008 to 0.307 (frozen): not stable. The MLP sizing is stable: Sharpe 0.99 to 1.02 (green, proportional) and 1.09 to 1.11 (frozen), with week-block \(p\) from 0.001 to 0.012 (green) and from 0.005 to 0.040 (frozen, both weight forms). *Overlap with the BTC gate.* The gate alone gives a Sharpe of 1.05 (green) and 1.19 (frozen). The model puts a lower weight when the gate is off (mean weight 0.79 to 0.95, against 0.95 to 0.99 when it is on), so part of the sizing gain is the gate. Size and gate together give 1.11 to 1.19 (green) and 1.24 to 1.32 (frozen). Inside the gate-on trades the gain has week-block \(p\) between 0.03 and 0.15. *Time concentration.* Table [32](#tab:c01years) shows the weighted mean beating the plain mean mostly in 2025 and 2026 and being about equal in 2023 and 2024. *Multiple trials.* The DSR column accounts for the 18 combinations tried. None of the values reaches the usual level of confidence (a DSR close to one); the best one is 0.93, and the proportional logistic has 0.66 (green) and 0.87 (frozen).

#### What we got wrong.

A sensitivity run that also included the first 200 days of each coin (2 386 trades; figures from the research log, no result file kept) gave no sizing gain for the green rule (control \(p\) from 0.19 to 0.64), while the frozen MLP kept it (\(p=0.002\)). So the result depends on the sample; the reported run excludes those days. The trade-level controls also looked more favourable than the week-block ones (see above), and we first read them as evidence.

#### Decision.

Veto: dropped, as on the 8 coins. Sizing by logistic or MLP: a small gain that is seed-stable, recent, overlapping the gate, on one universe: a hypothesis. The simpler logistic proportional rule is frozen in C02. Nothing is changed in the breakout rule itself.

#### Open.

No test on the 8 original coins and no forward test. The weight of the gate overlap on the final gain is not separated by a test.

## Freeze of the model sizing rule

**Verdict card.** Question: Can the sizing rule of C01 be fixed now so that future trades give an independent test? Verdict: Frozen on 2026-12-23 16:00 (commit 4090101). In-sample baseline: Sharpe 1.02 to 1.16, week-block \(p=0.003\). Forward trades scored on 2026-12-24: 0 of 200. Decision: Freeze 3 of 5. Wait for 200 forward trades; accept or reject by the rule written below.

#### Question and why now.

A result found on the same data that was used to choose the rule cannot confirm it. The BTC gate had been frozen in the same way ten days before; the sizing rule of C01 is frozen before any forward trade can exist.

#### Data and protocol.

Script `frozen_size.py` (bars appended by `fetch_perp_klines.py` from the public Binance perpetual klines up to 2026-12-23 12:00; on 5 BTC bars the appended values were equal in timestamp and equal to machine precision). The 4-hour bars of the 50 perpetuals are scored with the frozen breakout (k=12, H=24, volume spike). The logistic model (11 features, \(C=0.1\)) is trained once on 1 657 trades (first trade 2020-07-23, last exit 2026-12-11, i.e. exit plus 2 days before the freeze), base rate \(b=0.4822\). Size: \(w=\mathrm{clip}(p/b,0,2)\) (the “steep” form is dropped as the more complex one). No gate, no veto, funding not modelled, fee 10 bps per side per unit of weight. The scoring code uses the stored coefficients and was checked equal to the scikit-learn probability (maximal difference zero). The file `frozen_size.json` stores the coefficients (Table [33](#tab:c02coef)), the universe, the code hashes (Table [34](#tab:c02hash)) and the verdict rule. Not used: any data after the freeze.

#### Pre-registered criteria.

Written in `frozen_size.json` before any forward trade: at least 200 forward trades (about 8 months); accept if the gain per trade is positive, the week-block bootstrap 5th percentile of the gain is positive and the shuffle \(p<0.05\); reject if at least 200 trades are scored and the gain is not positive; otherwise inconclusive. Gain per trade is \(\sum_i (w_i-\bar w)\,r_i/n\).

#### Results.

Baseline (walk-forward 2022 to 2026, 1 404 trades, in sample for the choice): Sharpe 1.02 with equal weights, 1.16 with the rule; gain per trade 0.37 point; week-block \(p=0.003\); correlation between score and trade return 0.09. Forward: 0 trades on 2026-12-24, so the state is “inconclusive”, not “confirmed”.

<div id="tab:c02coef">

| Feature                                                              |       Mean | Scale | Coefficient |
| :------------------------------------------------------------------- | ---------: | ----: | ----------: |
| <span id="tab:c02coef" label="tab:c02coef">\[tab:c02coef\]</span> zb |      2.330 | 0.283 |       0.088 |
| zb2                                                                  |      1.478 | 0.425 |       0.116 |
| vol\_ratio                                                           |      4.282 | 4.519 |  \(-\)0.222 |
| rv\_ratio                                                            |      1.251 | 0.276 |  \(-\)0.192 |
| rv\_rel                                                              |      1.541 | 0.902 |  \(-\)0.057 |
| ret\_1                                                               |      0.060 | 0.062 |       0.263 |
| ret\_6                                                               |      0.129 | 0.088 |  \(-\)0.046 |
| ret\_24                                                              |      0.157 | 0.110 |  \(-\)0.195 |
| adx                                                                  |     30.783 | 8.936 |       0.122 |
| hr\_sin                                                              | \(-\)0.075 | 0.730 |       0.052 |
| hr\_cos                                                              | \(-\)0.018 | 0.679 |  \(-\)0.077 |

Frozen logistic model: feature, mean and scale of the training sample, and coefficient (intercept \(-\)0.079).

</div>

<div id="tab:c02hash">

| File                                                                              | Hash             |
| :-------------------------------------------------------------------------------- | :--------------- |
| <span id="tab:c02hash" label="tab:c02hash">\[tab:c02hash\]</span> run\_newdata.py | fc3a9090297885c6 |
| run\_newdata\_meta.py                                                             | 70074f8a4aa9c5c6 |
| run\_breakout\_meta.py                                                            | bcea248dcb740512 |
| run\_breakout.py                                                                  | 1bbded4e364e295d |
| run\_meta.py                                                                      | e5c8f24dbe7730eb |
| core.py                                                                           | 8ffa633aee0fe1d3 |

Code hashes stored with the freeze (first characters), to show which scripts were in force.

</div>

#### Doubts and controls.

*The baseline is in sample.* The rule was chosen after seeing C01; its baseline is therefore a hypothesis, which is why the forward test is needed. *Overlap with the gate and time concentration:* the gain comes mostly from 2025 and 2026 (Table [32](#tab:c01years) of C01) and partly from the BTC gate (C01). *Sample dependence:* this baseline stops in September 2026. On the 1 426 trades of C05 and C04, which use data to 2026-12-24, the walk-forward model Sharpe is 1.11 instead of 1.16, and the equal-weight Sharpe 0.97 instead of 1.02: three more months move the Sharpe noticeably.

#### What we got wrong.

The gain per trade of this file (0.37 point on raw weights) looked different from the one of C04 (\(+\)0.39 point), which scores the same rule with weights normalised to a mean of one. Both are right; the convention differs. On the same 1 426 trades the raw-weight gain is 0.37 point.

#### Decision.

Rule 3 of the freezes is frozen and is not changed. No retuning is allowed before the forward verdict.

#### Open.

The forward verdict itself. Funding costs are not in the rule. The 200-trade threshold is about 8 months at the observed rate of trades.

## Execution costs: spread, latency and market impact

**Verdict card.** Question: Does the edge of the frozen rule survive the real cost of trading: spread, delay in filling, and the price impact of one’s own order? Verdict: Yes at small and medium size, no at large size. Net Sharpe 1.06 at 10 bps per side; with spread, latency and modelled impact: 0.89 to 0.92 at a capital of $500 k, 0.79 to 0.87 at $5 M, 0.48 to 0.71 at $50 M, \(-\)0.51 to 0.21 at $500 M. Spread and latency are measured; impact is modelled. Decision: Kept. Net results are reported beside gross; the rule is not scaled beyond about $5 M. Impact coefficient is the main uncertainty.

#### Question and why now.

All earlier studies charged a fixed 10 bps per side. Before adding any new signal, the lead question was how much a realistic fill would take away from the edge.

#### Data and protocol.

Scripts `fetch_exec_1m.py` (1-minute Binance perpetual klines for the first 30 minutes of each entry and exit 4-hour bar), `run_exec_cost.py`, `report/build_exec.py`; results `exec_cost.json`, `exec_cost_trades.csv`, `exec_cost_by_coin.csv`. The sample is the 1 659 trades of the frozen rule on the 50 perpetuals (3 318 downloads, none missing; cache kept outside git). Three effects, each with a different status:

  - *Spread*: Corwin–Schultz estimate from the 1-minute highs and lows. Measured, but likely overstated.

  - *Latency*: fill at the close of the first minute, or at the 5-minute volume-weighted price, instead of the open of the 4-hour bar. Measured.

  - *Impact*: \(Y\,\sigma_{\mathrm{day}}\sqrt{Q/\mathrm{ADV}}\) with \(Y=0.5\) or \(1\) and trade size \(Q\) equal to capital divided by 50. **Modelled**: no order book was used.

The main statistics are for trades since 2022; the figure for all years is given for comparison. Not used: order-book depth, real fills, funding payments.

#### Pre-registered criteria.

None. No threshold was written before the run: this is a stress test, and the reading “the edge survives” was set after seeing the numbers. It is a judgement, not a test.

#### Results.

Net of 10 bps per side, the rule since 2022 has a Sharpe of 1.06, a yearly return of 15.0 %, a maximal drawdown of \(-\)10 % and a mean trade of 2.03 % (the figure with all years since 2021 is a Sharpe of 1.27 and 2.60 % per trade). Gross per trade is estimated as net plus the round-trip fee of the earlier studies, 0.2 point: 2.23 %. Measured extra cost per side: entry filled at the close of the first minute 0.03 %, at the 5-minute volume-weighted price 0.07 % (90th percentile 0.61 %); exit 0.00 % and 0.06 %; spread estimate 0.11 % at entry and 0.06 % at exit. Spread and 5-minute fill together cost 0.13 % per side and bring the Sharpe to 0.94. Table [35](#tab:c03ladder) gives net beside gross for a flat total cost per side; Table [36](#tab:c03size) adds the modelled impact for each capital (Figure [4](#fig:c03exec)). By liquidity tercile the mean trade is 2.1 % (low, median volume $37 M a day), 2.7 % (middle) and 1.1 % (high, $669 M).

<div id="tab:c03ladder">

|                                                  Total cost per side (bps) | Gross per trade (%) (estimated) | Net per trade (%) | Sharpe | Return per year (%) | Max drawdown (%) |
| -------------------------------------------------------------------------: | ------------------------------: | ----------------: | -----: | ------------------: | ---------------: |
| <span id="tab:c03ladder" label="tab:c03ladder">\[tab:c03ladder\]</span> 10 |                            2.23 |              2.03 |   1.06 |                15.0 |          \(-\)10 |
|                                                                         15 |                            2.23 |              1.93 |   1.01 |                14.1 |          \(-\)10 |
|                                                                         20 |                            2.23 |              1.83 |   0.96 |                13.3 |          \(-\)10 |
|                                                                         30 |                            2.23 |              1.63 |   0.86 |                11.8 |          \(-\)11 |
|                                                                         40 |                            2.23 |              1.43 |   0.76 |                10.2 |          \(-\)12 |
|                                                                         60 |                            2.23 |              1.03 |   0.56 |                 7.2 |          \(-\)14 |
|                                                                         85 |                            2.23 |              0.53 |   0.31 |                 3.5 |          \(-\)17 |
|                                                                        110 |                            2.23 |              0.03 |   0.06 |            \(-\)0.1 |          \(-\)19 |

Flat total cost per side (bps, including the 10 bps of the earlier studies), since 2022. Gross per trade is estimated (net plus the round-trip fee); the other columns are measured on the trades.

</div>

<div id="tab:c03size">

|                                                                         |         |      |        |        |      |           |           |
| ----------------------------------------------------------------------: | ------: | ---: | -----: | -----: | ---: | --------: | --------: |
|                                                             Trade \(Q\) | Capital |      |        |        |      |           |           |
|                                                                         |         | Cost | Sharpe |  Trade | Cost |    Sharpe |     Trade |
| <span id="tab:c03size" label="tab:c03size">\[tab:c03size\]</span> $10 k |  $0.5 M | 0.15 |   0.92 | \+1.73 | 0.17 |      0.89 |    \+1.68 |
|                                                                  $100 k |    $5 M | 0.20 |   0.87 | \+1.63 | 0.27 |      0.79 |    \+1.48 |
|                                                                    $1 M |   $50 M | 0.36 |   0.71 | \+1.30 | 0.59 |      0.48 |    \+0.83 |
|                                                                   $10 M |  $500 M | 0.87 |   0.21 | \+0.28 | 1.61 | \(-\)0.51 | \(-\)1.23 |

Spread, 5-minute latency and impact, by trade size \(Q\) and impact coefficient \(Y\) (net per trade in %, Sharpe, cost per side in %). Cost and net are measured for spread and latency; impact is modelled.

</div>

![Net Sharpe of the frozen rule against the size of one trade, for the two impact coefficients (modelled).](fig_exec)

#### Doubts and controls.

*Spread is overstated* (Corwin–Schultz): this makes the result conservative. *The impact coefficient is a guess:* the two values \(Y\) bracket the range and the break-even is wide, since a flat extra cost of 100 bps per side gives a Sharpe of 0.06, about zero, and an extra 50 bps gives 0.56. *Is the edge only in illiquid coins?* No: the mean trade is highest in the middle tercile (2.7 %), not in the least liquid one (2.1 %), and it stays positive in the most liquid one (1.1 %); it is lower there, so liquidity is not what produces the edge. *Funding payments* are not included.

#### What we got wrong.

Before: costs were a flat 10 bps per side everywhere and the Sharpe at that cost was 1.06. After: at a capital of $5 M the same rule gives 0.79 to 0.87, and at $50 M 0.48 to 0.71. The flat-cost studies therefore overstated what a large account would obtain.

#### Decision.

Net is reported beside gross in the short report (rows at 10, 20 and 30 bps per side: Sharpe 1.06, 0.96 and 0.86; net per trade 2.03 %, 1.83 % and 1.63 %). Guidance: the rule is usable up to about $5 M of capital, not beyond $50 M.

#### Open.

No order book, so impact stays modelled. Funding payments are missing. Real fills would be the only test of both. The entry cost at small size, with a limit order instead of a market order, is tested in study C15 ([3.4](#st:C15-limit-entry)): no clear difference.

## Entry by limit order instead of market order

**Verdict card.** Question: Can a limit buy placed below the open of the entry bar cut the entry cost of the frozen breakout rule without losing the best trades? Verdict: No clear difference. On 1 659 signals the pre-registered primary variant (limit at 0.1 times the volatility below the open, filled for 84 % of the signals, market order at minute 30 for the others, strict fill, fee 0.1 % per side) gives \(+\)2.552 % per signal against \(+\)2.573 % for the market order of the baseline: difference \(-\)0.021 point (5th to 95th percentile \(-\)0.059 to \(+\)0.018). Portfolio Sharpe on 4-hour bars: 1.32 (study price), 1.31 (baseline), 1.30 (primary). The signals that the limit misses are the best ones (\(+\)5.05 % against \(+\)2.15 % for the filled ones), so skipping them loses \(-\)0.58 point per signal. Decision: Not adopted. The market order stays, and a limit order must never skip a signal. Nothing is frozen. The test does not address impact at large size.

#### Question and why now.

Study C03 measured the cost of a market order at small size: a delay of one minute costs almost nothing, and the cost that limits the capacity of the rule is the modelled impact of a large order. A limit buy below the open is the usual way to pay less. The question here is the small-size one: at the size of the earlier studies, does a limit order lower the entry cost, and what does it do to the trades that it misses? The test is the one proposed in idea 06 (file `ideas/06_limit_order_entry.md`), with the changes described below.

#### Data and protocol.

Script `run_limit_entry.py`; results `limit_entry.json` and `limit_entry_trades.csv`. The data are the 1-minute klines of the first 30 minutes of every entry bar, already downloaded for C03 (no new download), and the signals of the frozen breakout on the 50 perpetuals (events of `run_newdata.py`, \(k=12\), \(H=24\), volume spike). There are 1 659 signals with 1-minute data, from 2020-07-23 to 2026-12-18. Idea 06 said “2022 to 2026”: this was wrong, the cache covers every event of the script. The exit is unchanged (open of the exit bar, as in every study). Order: a limit buy at \(L=\text{open}\times(1-c\,s)\) placed at the open of the entry bar and valid for 30 minutes, where \(s\) is the standard deviation of the 100 previous 4-hour log returns of the coin (median 1.9 %) and \(c\in\{0,\,0.1,\,0.25\}\). A fill is *strict* if one minute low is below \(L\) (the price traded through the limit) and *optimistic* if a low is at most \(L\); the fill price is \(L\). If the order is not filled, variant A buys at the market at the close of minute 30 and variant B skips the signal (net return zero). Baseline: a market order at the close of the first minute (the realistic latency of C03). Net return per signal \(=\text{open}_{\text{exit}}/\text{entry price}\times(1-\text{fee})^2-1\), with a fee of 0.1 % per side as in all the studies, so the limit order gets no fee advantage in the verdict. Reported but not used for the verdict: Binance-like fees, 0.05 % for a taker order and 0.02 % for a maker order (a filled limit order). Control in the script: the baseline at the 4-hour open reproduces the study net return of every signal. Not used: any order book, any queue position, any data after minute 30.

#### Pre-registered criteria.

Written in the header of `run_limit_entry.py` and committed in git commit 5b786f7 before the first run (nothing was changed after the run). *Primary variant, the only one that decides:* \(c=0.1\), variant A, strict fill, 0.1 % fees. \(D\) is the mean net return per signal of the primary variant minus that of the baseline, on the same signals, with a week-block bootstrap (2 000 resamples of whole weeks of entry). Verdict: “helps” if the 5th percentile of \(D\) is above zero, “hurts” if the 95th percentile is below zero, otherwise “no clear difference”. Reported, not used for the verdict: the fill rate, the mean study return of the filled and of the missed signals (adverse selection), \(D\) for 24 combinations (6 variants \(\times\) 2 fill rules \(\times\) 2 fee sets), and the Sharpe ratio of the equal-weight portfolio. *Change against idea 06:* its offset was 0.5 times the Corwin–Schultz half-spread, computed on the same 30 minutes. That uses data after the order is placed, so it was replaced, before the run, by the volatility of the 100 previous 4-hour bars.

#### Results.

The baseline gives \(+\)2.573 % per signal; at the 4-hour open (the study price, which no order can obtain) it is \(+\)2.601 %, so the delay of one minute costs 0.03 point. Primary variant (\(c=0.1\)): the limit is filled for 84 % of the signals, the mean is \(+\)2.552 %, and \(D\) of \(-\)0.021 point with a 5th to 95th percentile of \(-\)0.059 to \(+\)0.018. The interval contains zero, so the verdict is *no clear difference*. The portfolio Sharpe ratio is 1.32 at the study price, 1.31 for the baseline and 1.30 for the primary variant.

*Adverse selection* (Table [38](#tab:c15adv), Figure [5](#fig:c15)). At \(c=0.1\) the filled signals have a mean study return of \(+\)2.15 % and the missed ones \(+\)5.05 %; at \(c=0.25\) the figures are \(+\)1.75 % and \(+\)4.45 % (fill rate 68 %). The medians at \(c=0.1\) are \(-\)0.95 % (filled) and \(+\)1.75 % (missed), and the share of positive trades is 47 % against 55 %. The breakouts that do not come back to the limit are the best ones. Consequence: variant B, which skips the missed signals, loses \(-\)0.58 point per signal at \(c=0.1\) and \(-\)1.00 at \(c=0.25\), with a 95th percentile below zero in both cases. Variant A buys the missed signals at the close of minute 30, at a worse price than the baseline, and ends at about the same mean as the baseline.

*Fees.* With maker and taker fees, the variant \(c=0\), A, strict gives \(D\) of \(+\)0.027 point (5th to 95th percentile \(+\)0.001 to \(+\)0.052): this is the fee saving of the maker order (the difference of entry fee, 0.03 point), not a gain of price. At \(c=0.1\) the same fees give \(+\)0.005 point (\(-\)0.033 to \(+\)0.044): the interval contains zero. The variant \(c=0\) with the optimistic fill is trivial: the open itself touches the limit, the fill rate is 100 %, and \(D\) of \(+\)0.029 point only reflects the delay of one minute of the baseline. Among the 24 numbers of Table [37](#tab:c15var), 5 have a 5th percentile above zero and 8 a 95th percentile below zero; none of them decides anything.

<div id="tab:c15var">

| \(c\)                                                            | Fallback | Fill rule  |  Fill |         Mean |      \(D\) |        5th |       95th | \(D\) (fees) |        5th |       95th |
| :--------------------------------------------------------------- | :------- | :--------- | ----: | -----------: | ---------: | ---------: | ---------: | -----------: | ---------: | ---------: |
| <span id="tab:c15var" label="tab:c15var">\[tab:c15var\]</span> 0 | A        | strict     |  97 % | \(+\)2.570 % | \(-\)0.003 | \(-\)0.028 | \(+\)0.022 |   \(+\)0.027 | \(+\)0.001 | \(+\)0.052 |
|                                                                  |          | optimistic | 100 % | \(+\)2.601 % | \(+\)0.029 | \(+\)0.004 | \(+\)0.054 |   \(+\)0.060 | \(+\)0.035 | \(+\)0.085 |
|                                                                  | B        | strict     |  97 % | \(+\)2.478 % | \(-\)0.095 | \(-\)0.246 | \(+\)0.025 |   \(-\)0.068 | \(-\)0.215 | \(+\)0.053 |
|                                                                  |          | optimistic | 100 % | \(+\)2.601 % | \(+\)0.029 | \(+\)0.005 | \(+\)0.055 |   \(+\)0.060 | \(+\)0.034 | \(+\)0.084 |
| 0.1                                                              | A        | strict     |  84 % | \(+\)2.552 % | \(-\)0.021 | \(-\)0.059 | \(+\)0.018 |   \(+\)0.005 | \(-\)0.033 | \(+\)0.044 |
|                                                                  |          | optimistic |  84 % | \(+\)2.552 % | \(-\)0.021 | \(-\)0.059 | \(+\)0.019 |   \(+\)0.005 | \(-\)0.035 | \(+\)0.047 |
|                                                                  | B        | strict     |  84 % | \(+\)1.995 % | \(-\)0.578 | \(-\)0.993 | \(-\)0.140 |   \(-\)0.568 | \(-\)0.983 | \(-\)0.158 |
|                                                                  |          | optimistic |  84 % | \(+\)1.995 % | \(-\)0.578 | \(-\)1.012 | \(-\)0.151 |   \(-\)0.568 | \(-\)1.006 | \(-\)0.116 |
| 0.25                                                             | A        | strict     |  68 % | \(+\)2.559 % | \(-\)0.014 | \(-\)0.127 | \(+\)0.076 |   \(+\)0.007 | \(-\)0.109 | \(+\)0.090 |
|                                                                  |          | optimistic |  68 % | \(+\)2.559 % | \(-\)0.014 | \(-\)0.130 | \(+\)0.071 |   \(+\)0.007 | \(-\)0.103 | \(+\)0.095 |
|                                                                  | B        | strict     |  68 % | \(+\)1.571 % | \(-\)1.002 | \(-\)1.641 | \(-\)0.381 |   \(-\)1.014 | \(-\)1.591 | \(-\)0.395 |
|                                                                  |          | optimistic |  68 % | \(+\)1.571 % | \(-\)1.002 | \(-\)1.628 | \(-\)0.383 |   \(-\)1.014 | \(-\)1.632 | \(-\)0.388 |

Reported combinations, per signal. \(c\): offset in units of \(s\); A: market order at minute 30 if not filled, B: skip. Left: fee 0.1 % per side (fill rate, mean net return, difference \(D\) against the baseline with its 5th and 95th percentile, in points). Right: maker and taker fees, same quantities. Only the first row of \(c=0.1\) decides.

</div>

<div id="tab:c15adv">

|                                                            \(c\) | Fill | Filled signals | Study return, filled | Study return, missed | Missed minus filled |
| ---------------------------------------------------------------: | ---: | -------------: | -------------------: | -------------------: | ------------------: |
| <span id="tab:c15adv" label="tab:c15adv">\[tab:c15adv\]</span> 0 | 97 % |           1614 |          \(+\)2.55 % |          \(+\)4.56 % |           \(+\)2.01 |
|                                                              0.1 | 84 % |           1399 |          \(+\)2.15 % |          \(+\)5.05 % |           \(+\)2.90 |
|                                                             0.25 | 68 % |           1134 |          \(+\)1.75 % |          \(+\)4.45 % |           \(+\)2.70 |

Adverse selection, strict fill, variant A: mean study net return (the trade of the frozen rule) of the signals filled and missed by the limit order, and the difference in points.

</div>

![Study net return of the signals that the limit order fills and of those that it misses, strict fill. Left: mean by offset \(c\). Right: distribution at \(c=0.1\) (returns clipped to \(-25\) and \(+40\) percent for the display only; dashed lines are the medians).](fig_c15)

#### Doubts and controls.

*No order book and no queue.* A 1-minute bar says that the price traded through the limit, not that our order would have been served. The strict rule is a first guard, but the true fill rate is probably lower than the one measured. *The spread is not charged to the market orders.* The baseline pays no half-spread, which favours the baseline; the limit order would earn it. A fair accounting would move \(D\) up, by an amount that is uncertain (C03 judged its spread estimate to be overstated). *Only 30 minutes of 1-minute data.* A limit valid for longer could not be tested. *Many numbers, one decision.* 24 differences are reported; the pre-registration fixes one of them as the verdict, and the others are descriptive. *Impact at large size is not tested.* The test has the size of the earlier studies. The cost that limits the capacity of the rule is the impact of a large order (C03), and this record says nothing about it. *What does the adverse selection say about the rule?* The rule enters on a strong breakout with a volume spike. If strong breakouts continue at once, a limit below the open is filled mostly by the weaker ones. This is a reading and not a test: these data do not separate it from other explanations.

#### What we got wrong.

Idea 06 had two errors: its offset used data of the same 30 minutes (a look-ahead), which was replaced in the pre-registration before the first run, and its period (2022 to 2026) was wrong, the data start in July 2020. The expected gain of a limit order also did not appear: the entry cost at small size was already small.

#### Decision.

Not adopted. The market order of the frozen rule stays. If a limit order is used for another reason (a maker fee, a large order split in time), it must fall back to the market and never skip a signal. Nothing is frozen; no rule or script of the freezes is changed.

#### Open.

A test with the order book or with real fills, which would give the queue position and the spread. A limit valid for longer than 30 minutes. A limit order split in time at a size large enough for impact (C03).

## Control: model sizing against a plain volatility weighting

**Verdict card.** Question: Is the sizing gain of the model only a disguised volatility effect? Compare with a weight that uses past volatility and no model. Verdict: Volatility weighting alone gives the same Sharpe as the model (1.11 against 1.11) but is less significant (week-block \(p\) 0.097 against 0.002). The two are almost independent (correlation 0.02); their product has the best Sharpe, 1.23 (week-block \(p=0.011\)). Decision: Hypothesis. The product is a fourth weighting chosen after seeing its two parts: not validated, frozen in C05.

#### Question and why now.

The model of C01 might simply give a smaller weight to volatile conditions in which breakouts perform worse. The control is a weighting with no model.

#### Data and protocol.

Script `run_volsize.py` (and `report/build_volsize.py`); results `volsize.json` and `volsize_years.csv`. The 1 426 walk-forward test trades of the frozen rule on the 50 perpetuals (2022 to 2026, data to 2026-12-23). Weights are normalised to a mean of one. Volatility weight: \(\mathrm{clip}(m/\sigma,0,2)\), with \(\sigma\) the standard deviation of the 100 previous 4-hour returns at the entry and \(m\) the median \(\sigma\) of the training trades of the block. Model weight: \(\mathrm{clip}(p/b,0,2)\) (logistic walk-forward). Product: both. Controls: shuffled weights at trade level and week-block bootstrap. Cost columns use the $5 M scenario of C03. Not used: any forward data.

#### Pre-registered criteria.

None. The test was designed after C01 as a control, and the product was formed after seeing the two parts: the result for the product is a hypothesis.

#### Results.

Table [39](#tab:c04main). Sharpe: equal 0.97, volatility 1.11 (gain \(+\)0.36 point per trade), model 1.11 (\(+\)0.39), product 1.23 (\(+\)0.70). The mean trade return by volatility tercile is \(+\)3.2 % (low volatility), \(+\)2.3 % and \(+\)0.6 % (high), which is why a volatility weight helps. With the $5 M costs of C03 the Sharpe is 0.79 to 0.73 (equal) and 1.08 to 1.01 (product), so the order is unchanged.

<div id="tab:c04main">

| Weights                                                                         | Sharpe | Gain / trade | \(p\) (week) | \(p\) (shuffle) | Sharpe, $5 M costs |
| :------------------------------------------------------------------------------ | -----: | -----------: | -----------: | --------------: | -----------------: |
| <span id="tab:c04main" label="tab:c04main">\[tab:c04main\]</span> Equal weights |   0.97 |            – |            – |               – |        0.79 / 0.73 |
| Volatility: \(w\propto 1/\sigma\)                                               |   1.11 |       \+0.36 |        0.097 |           0.029 |        0.95 / 0.89 |
| Model: \(w\propto p/b\) (frozen rule)                                           |   1.11 |       \+0.39 |        0.002 |           0.000 |        0.94 / 0.88 |
| Model \(\times\) volatility                                                     |   1.23 |       \+0.70 |        0.011 |           0.000 |        1.08 / 1.01 |

Weights compared on the same test trades. Gain per trade in points, \(p\) from the week-block bootstrap and from shuffled weights, Sharpe at $5 M capital for the two impact coefficients (modelled).

</div>

<div id="tab:c04years">

|                                                                      Year | Trades | Mean trade (%) | Volatility |     Model |   Product |
| ------------------------------------------------------------------------: | -----: | -------------: | ---------: | --------: | --------: |
| <span id="tab:c04years" label="tab:c04years">\[tab:c04years\]</span> 2022 |    212 |           0.76 |  \(+\)0.23 | \(+\)0.39 | \(+\)0.63 |
|                                                                      2023 |    374 |           2.07 |  \(+\)0.13 | \(+\)0.17 | \(+\)0.34 |
|                                                                      2024 |    312 |           3.23 |  \(+\)0.29 | \(+\)0.29 | \(+\)0.57 |
|                                                                      2025 |    221 |           0.52 |  \(+\)0.52 | \(+\)0.61 | \(+\)1.05 |
|                                                                      2026 |    307 |           2.72 |  \(+\)0.76 | \(+\)0.56 | \(+\)1.12 |

Gain per trade (points) by year for the volatility weight, the model weight and their product.

</div>

#### Doubts and controls.

*Is the model a volatility proxy?* The correlation between the model weight and the volatility weight is 0.02, and the score correlates with the volatility at \(-\)0.08. Inside each volatility tercile the model keeps a gain of \(+\)0.37 point (week-block \(p=0.002\)): not a proxy. *Trade-level control too optimistic:* the volatility weight has shuffle \(p=0.029\) but week-block \(p=0.097\), so the volatility weight alone is not significant at 0.05 once the week structure is respected. *Time concentration:* the gain is positive in each year for the three weights (5 years of 5, Table [40](#tab:c04years)), with the product between \(+\)0.34 and \(+\)1.12 point.

#### What we got wrong.

In C01 the model looked like the only source of the sizing gain. The control shows that a weight with no model gives the same Sharpe. On sample dependence: the model Sharpe is 1.11 here on 1 426 trades and it was 1.16 in C02 on fewer trades. The bootstrap is redrawn each run, so \(p\) values differ slightly between tables.

#### Decision.

Keep the model weight (its gain survives within volatility terciles). Do not claim the product as a result; freeze it as a rule to be tested forward (C05).

#### Open.

The product is the fourth weighting tried on these trades. Whether the volatility weight would survive its own forward test is unknown.

## Second frozen rule: model \(\times\) volatility

**Verdict card.** Question: Can the product of the model weight and the volatility weight (C04) be frozen as a second rule, scored in parallel with the first? Verdict: Frozen on 2026-12-23 16:00 (commit 79e7f97). Baseline in sample: Sharpe 0.97, 1.11 (model) and 1.23 (product); gain 0.70 point against 0.37 for the model alone (week-block 5th percentile 0.20, \(p=0.013\)). Forward: 0 of 200 trades. Decision: Freeze 4 of 5. The volatility factor is kept only if the product beats the model alone on the same forward trades.

#### Question and why now.

The product of C04 had the best baseline. To keep a forward test clean, it was frozen at the same time as rule 3, with the same trades, so that the two can be compared trade by trade.

#### Data and protocol.

Script `frozen_size_vol.py`; file `frozen_size_vol.json`. Same freeze time as C02, same stored logistic model (the first file is unchanged). Weight: \(w=\mathrm{clip}(p/b,0,2)\cdot\mathrm{clip}(m/\sigma,0,2)/c\) with \(m=0.0190\) (median \(\sigma\) of the 1 657 training trades), \(c=1.184\) (mean of the product over the test trades) and a maximal weight 2.31. The file stores the code hashes, including `frozen_size.py` and the hash of `frozen_size.json` (not listed here; same layout as Table [34](#tab:c02hash)). Not used: any data after the freeze.

#### Pre-registered criteria.

Written in `frozen_size_vol.json` before any forward trade: at least 200 forward trades; accept if gain \(>0\), week-block 5th percentile \(>0\) and shuffle \(p<0.05\); reject if the gain is not positive at that count; the volatility factor is retained only if the gain of the product exceeds the gain of the model alone on the same trades.

#### Results.

Baseline on 1 426 walk-forward trades (in sample for the choice of the product): Sharpe 0.97 (equal), 1.11 (model) and 1.23 (product); gain per trade 0.70 against 0.37 point. Forward: 0 trades on 2026-12-24, inconclusive. The scoring path was run on trades since 2025 (528 trades; figure from the research log) to see that it works; it is in sample and is not evidence.

#### Doubts and controls.

*Selection:* the product is the fourth weighting tried on these trades and was chosen after seeing its parts, so the baseline is optimistic. The control is the forward rule: product against model alone on the same trades. *Different baselines:* the baseline of rule 3 uses 1 404 trades (data to September 2026) and this one 1 426 (data to 2026-12-24); the forward test compares both on identical trades, so the verdict is not affected.

#### What we got wrong.

The two frozen baselines are not on the same trades (1 404 and 1 426), so the Sharpe of the model alone is 1.16 in one file and 1.11 in the other. The forward comparison does not have this problem.

#### Decision.

Frozen and unchanged. A better volatility estimate was then tested offline (C06) and was not used to change this rule.

#### Open.

Forward verdict at 200 trades.

## Does a better volatility forecast improve the volatility factor?

**Verdict card.** Question: Volatility is the one quantity that is predictable in the earlier work of this project (quant\_crypto). Does a better forecast of it improve the volatility factor of the sizing rule? Verdict: The forecast is better (error 5.6 to 7.8 percent lower than the best EWMA, week-block 5th percentile of the difference positive) but the sizing gain does not change: difference to the frozen \(\sigma\) from \(-\)0.03 to \(+\)0.06 point, week-block \(p\) from 0.18 to 0.62, all above 0.05. Decision: No information for sizing. Rule 4 unchanged; nothing newly frozen.

#### Question and why now.

The volatility factor of rule 4 uses the standard deviation of 100 returns, which is a simple estimate. If volatility is predictable, a better estimate should give a better weight. The test is offline: no frozen file is touched.

#### Data and protocol.

Script `run_volforecast.py` (and `report/build_volforecast.py`); results `volforecast.json` and `volforecast_years.csv`. Part 1, forecast skill: target is the log of the realised volatility over the next 24 4-hour bars (the holding period); the 50 perpetuals are pooled (480 659 bars); yearly walk-forward 2021 to 2026 with training targets ended 2 days before the block; ridge (\(\alpha=10\)) on HAR terms (1 day, 1 week, 1 month, 4 months), then adding EWMA and Parkinson range volatility, then volume dispersion and BTC volatility. Null: the best EWMA (half-life 18 among 6, 18, 60 and 180), recalibrated by regression. Control: every feature lagged one more bar. Part 2, sizing: the factor \(\mathrm{clip}(m/\sigma,0,2)\) is recomputed with \(\sigma\) equal to the forecast, on the same 1 426 trades as C04; an oracle with the realised future volatility is added. Not used: any frozen file, any data after the freeze.

#### Pre-registered criteria.

None for the sizing. The forecast comparison was set up in the script header (error against the EWMA null, week-block bootstrap), but no pass level for the sizing gain was written. There are 5 forecasts \(\times\) 7 weightings on the same trades, so any isolated positive result would have to be discounted.

#### Results.

Error of the log volatility, relative to the best EWMA (positive means better): frozen \(\sigma\) \(-\)10.0 %, HAR 5.6 %, HAR with range 7.5 %, with volume and BTC 7.8 %; volume dispersion adds only 0.3 point. The rank correlation rises from 0.640 (EWMA) to 0.660–0.672. Sizing (Table [42](#tab:c06sizing)): Sharpe of the product 1.23 with the frozen \(\sigma\), 1.24 to 1.26 with the other estimates; gain per trade 0.70 against 0.68 to 0.76 point. At $5 M costs the frozen rule has 1.01 to 1.08 and the others 1.01 to 1.11.

<div id="tab:c06skill">

| Forecast                                                                                             |   MSE |  Gain (%) |  5th pct | IC, all | IC, entries | Gain, lag 1 (%) |
| :--------------------------------------------------------------------------------------------------- | ----: | --------: | -------: | ------: | ----------: | --------------: |
| <span id="tab:c06skill" label="tab:c06skill">\[tab:c06skill\]</span> Frozen \(\sigma\) (100 returns) | 0.185 | \(-\)10.0 |        – |   0.598 |       0.634 |        \(-\)9.2 |
| EWMA, half-life 18 bars (best null)                                                                  | 0.168 |     \+0.0 |        – |   0.640 |       0.645 |           \+0.0 |
| Ridge, HAR                                                                                           | 0.159 |     \+5.6 | \+0.0071 |   0.660 |       0.653 |           \+5.5 |
| Ridge, HAR + range volatility                                                                        | 0.156 |     \+7.5 | \+0.0098 |   0.669 |       0.663 |           \+7.3 |
| Ridge, + volume dispersion, BTC                                                                      | 0.155 |     \+7.8 | \+0.0101 |   0.672 |       0.657 |           \+7.5 |

Forecast skill and sizing with each volatility estimate. Skill is the error reduction against the best EWMA (positive is better); the first row is the frozen rule.

</div>

<div id="tab:c06sizing">

| Estimate                                                                                  | Sharpe | Gain / trade | \(p\) (week) | \(p\) (vs frozen) | Corr. with frozen weight |
| :---------------------------------------------------------------------------------------- | -----: | -----------: | -----------: | ----------------: | -----------------------: |
| <span id="tab:c06sizing" label="tab:c06sizing">\[tab:c06sizing\]</span> Frozen \(\sigma\) |   1.23 |    \(+\)0.70 |        0.015 |                 – |                     1.00 |
| EWMA, half-life 18                                                                        |   1.26 |    \(+\)0.76 |        0.004 |              0.27 |                     0.96 |
| EWMA, half-life 60                                                                        |   1.26 |    \(+\)0.76 |        0.002 |              0.18 |                     0.96 |
| Ridge, HAR                                                                                |   1.26 |    \(+\)0.71 |        0.007 |              0.45 |                     0.96 |
| Ridge, HAR + range                                                                        |   1.25 |    \(+\)0.71 |        0.007 |              0.43 |                     0.95 |
| Ridge, + volume, BTC                                                                      |   1.24 |    \(+\)0.68 |        0.007 |              0.62 |                     0.95 |
| Realised future \(\sigma\) (oracle)                                                       |   0.09 |    \(-\)1.87 |        1.000 |              1.00 |                     0.70 |

Sizing with each estimate of \(\sigma\) (same trades). The fifth column tests the gain against the frozen \(\sigma\) (dashes: not computed).

</div>

#### Doubts and controls.

*Is the skill an artefact of timing?* With every feature lagged one more bar the skill stays 5.5 to 7.5 percent. *Why is there no sizing gain?* The weights of the new estimates are almost the same as the frozen one (correlation 0.95 to 0.96), so there is little room to change the result. *Is the entry-bar skill the same?* On the entry bars the rank correlation is 0.634 for the frozen \(\sigma\) and 0.663 for HAR with range; the gain on these bars alone was not tested.

#### What we got wrong.

The script header called the oracle (realised future volatility) an upper bound. It is not: it loses (Sharpe 0.09, gain \(-\)1.87 point), because winners are the high-volatility trades (rank correlation of future volatility with the trade return 0.21, from the research log, no result file kept). Also the frozen \(\sigma\) is a worse forecast than the EWMA (\(-\)10.0 %) and still gives the same result as the better ones.

#### Decision.

Nothing is changed. The volatility forecast is a real replication of the earlier result (volatility is predictable at 4 hours on 50 coins) but it brings no measurable gain to this sizing.

#### Open.

The sizing is only tested through the factor \(m/\sigma\); another use of the forecast (for example to choose the holding time) was not tried.

## Reinforcement learning considered, not run

**Verdict card.** Question: Would a reinforcement-learning agent set the sizes better than the logistic model? Verdict: Not run. For sizing, a reinforcement-learning agent is a contextual bandit on 1 426 trades (about 200 weeks), the same data problem as the logistic model. Decision: Dropped before any run. Next candidates: a new information source, then wait for the forward verdicts.

#### Question and why now.

After C06, the question was recorded as an opinion before choosing the next study. Nothing was computed.

#### Data and protocol.

None: no script and no result file. This subsection records the reasoning only.

#### Pre-registered criteria.

None, since nothing was run.

#### Results.

No result. Nothing was run, so nothing can be said about the performance of such an agent.

#### Doubts and controls.

The reasons for not running it: the sample is 1 426 trades, about 200 weeks of correlated trades; non-linear models did not beat the logistic one (gradient boosting in C01); a better volatility forecast gave no sizing gain (C06); and the earlier quant\_crypto project ran a reinforcement-learning ablation (\(K=1\)) with a negative result, a difference of \(-\)0.136 and about 99 hours of GPU time (figures from the research log, no result file kept in this repository).

#### What we got wrong.

Nothing found: no analysis was done.

#### Decision.

Not run. Next: a new information source with a lag control and a freeze (C08 to C13); an exit-time hazard model as a supervised alternative; and waiting for the forward verdicts of the freezes (200 and 100 trades).

#### Open.

Whether more data (more coins, a longer period) would change this judgement; it is an opinion, not a measurement.

## Aggressive taker buy volume as an input

**Verdict card.** Question: Does the share of aggressive buyers (taker buy volume) at the breakout add information to the sizing model? Verdict: No. Sharpe of the model 1.11 to 1.10 with the three taker features, product with volatility 1.23 to 1.22; change of gain \(-\)0.02 point (week-block \(p=0.68\)); 70 % of random features do at least as well. Decision: No information. Nothing frozen, no rule changed.

#### Question and why now.

The model of C01 uses only price and volume features. Taker buy volume is a direct measure of aggressive buying and was the first new source of information to be tested, after the control C06.

#### Data and protocol.

Scripts `fetch_taker.py` and `run_taker.py` (and `report/build_taker.py`); result `taker.json`, `taker_years.csv`. Field 9 of the Binance perpetual 4-hour klines for the 50 coins (stored volume equal to the kline volume except for 1 bar in 15 000; 0 events with a missing value). Features, written before the run and known at the close of the bar before the entry: `tbz1` (taker share of the signal bar), `tbz6` (mean share over 6 bars), `flow12` (net taker flow over the 12 breakout bars divided by volume), each as a z-score against the 100 previous values. Model: the frozen logistic with 11 features against 14 features, yearly walk-forward, the same 1 426 trades as C04. Controls: features lagged one more bar; 100 draws of 3 random normal features. Not used: 1-minute flow and order-book data.

#### Pre-registered criteria.

The features, the model and the three controls were written in the script header before the run. The header gives no pass level; the reading below uses the usual level \(p<0.05\) on the week-block bootstrap of the change of gain and on the random-feature control.

#### Results.

Table [43](#tab:c08main). Sharpe of the model 1.11 falls to 1.10; the gain per trade falls from 0.39 to 0.37 point, a change of \(-\)0.02 (week-block \(p=0.68\)) and \(-\)0.03 with the lag (0.92). With the volatility product the change is \(-\)0.02 (\(p=0.63\)). The random control has a mean change of \(-\)0.00 point and a standard deviation of 0.04, and 70 % of the draws give a change at least as large as the observed one. Univariate rank correlation with the trade return: 0.001 (signal bar), 0.008 (6 bars) and \(-\)0.016 (flow); Table [44](#tab:c08uni).

<div id="tab:c08main">

| Variant                                                                         | Sharpe | Gain (points) | Change of gain (\(p\)) | Sharpe, $5 M costs |
| :------------------------------------------------------------------------------ | -----: | ------------: | ---------------------: | -----------------: |
| <span id="tab:c08main" label="tab:c08main">\[tab:c08main\]</span> Equal weights |   0.97 |     \(+\)0.00 |                      – |        0.79 / 0.73 |
| Model, 11 features (frozen)                                                     |   1.11 |     \(+\)0.39 |                      – |        0.94 / 0.88 |
| Model + 3 taker features                                                        |   1.10 |     \(+\)0.37 |       \(-\)0.02 (0.68) |        0.93 / 0.87 |
| Model + 3 taker features, lagged one more bar                                   |   1.10 |     \(+\)0.36 |       \(-\)0.03 (0.92) |        0.93 / 0.87 |
| Model \(\times\) volatility, 11 features                                        |   1.23 |     \(+\)0.70 |                      – |        1.08 / 1.01 |
| Model \(\times\) volatility + 3 taker features                                  |   1.22 |     \(+\)0.69 |       \(-\)0.02 (0.63) |        1.07 / 1.00 |
| Model \(\times\) volatility + taker, lagged                                     |   1.22 |     \(+\)0.68 |       \(-\)0.02 (0.85) |        1.07 / 1.01 |

Taker features in the sizing model (same trades as C04). Change of gain with the week-block \(p\) in brackets; the last column is the Sharpe at $5 M capital for the two impact coefficients (modelled).

</div>

<div id="tab:c08uni">

| Feature                                                                                | Rank corr. |      2022 |      2023 |      2024 | 2025 |      2026 |   Low | Middle |  High |
| :------------------------------------------------------------------------------------- | ---------: | --------: | --------: | --------: | ---: | --------: | ----: | -----: | ----: |
| <span id="tab:c08uni" label="tab:c08uni">\[tab:c08uni\]</span> Taker share, signal bar |      0.001 | \(-\)0.00 | \(-\)0.01 | \(-\)0.01 | 0.09 | \(-\)0.02 | 2.0 % |  2.0 % | 2.1 % |
| Taker share, mean of 6 bars                                                            |      0.008 | \(-\)0.01 | \(-\)0.03 |      0.04 | 0.10 | \(-\)0.00 | 1.4 % |  3.0 % | 1.7 % |
| Net taker flow, 12 bars                                                                | \(-\)0.016 | \(-\)0.05 | \(-\)0.07 | \(-\)0.02 | 0.10 |      0.01 | 2.2 % |  1.8 % | 2.1 % |

One feature at a time: rank correlation with the trade return, same by year, and mean trade return (%) in the lowest, middle and highest tercile of the feature.

</div>

#### Doubts and controls.

*Could the logistic miss a non-linear effect?* The terciles are flat (2.0 % to 2.1 % for the signal bar), so there is nothing for a non-linear model to find in this single variable. *Is a null result chance?* The signs of the yearly correlation change over the years (Table [44](#tab:c08uni)). *Do the coefficients show anything?* They are small (\(-\)0.10, 0.11 and \(-\)0.08), compared with 0.30 for `ret_1`.

#### What we got wrong.

Nothing found. The check that stored volume equals the kline volume was needed and passed.

#### Decision.

Dropped: no information in the 4-hour taker share for sizing. No rule changed.

#### Open.

Not excluded: a faster time scale (1-minute flow, order book), which this data cannot test.

## Funding and open interest as inputs

**Verdict card.** Question: Do funding rates and open interest (OI, the number of open contracts) add information to the sizing model? Verdict: Funding: no information. Open interest through the logistic model: no gain (Sharpe 1.11 to 1.09, change of gain \(-\)0.01 point, week-block \(p=0.54\)). But OI change alone has a rank correlation of \(-\)0.15 with the trade return, negative in every year. A post hoc tilt on it gives a gain of 0.33 point (\(p=0.05\) on the product). Decision: Funding dropped. The OI tilt is a hypothesis designed after seeing the correlation, then frozen in C10.

#### Question and why now.

After the taker volume (C08), open interest and funding were the next two sources that are cheap to obtain and are not price or volume. The correlation of the OI change with the trade return turned out to be stronger than the model could use, which led to the tilt below.

#### Data and protocol.

Scripts `fetch_oi_funding.py` and `run_oi_funding.py` (and `report/build_oi_funding.py`); results `oi_funding.json`, `oi_funding_years.csv`. Funding: settlements of the quant\_crypto perpetual universe, extended to 2026-12-23 with the public API (0.5 % of events missing). Open interest: not in the local data folders, so downloaded from the public daily “metrics” archives of data.binance.vision (5-minute data, last record of each 4-hour bar); the archives of the altcoins start between December 2021 and early 2022, so 1 435 of the 1 659 events have it, and 1 213 walk-forward trades from 2023 to 2026 remain (14 % of events without OI). All variants are trained and tested on the same events. Features, written before the run: `fund_last`, `fund_3d` (z-score against 100 previous settlements), `fund_lvl`; `oi_chg6` (24-hour log change), `oi_chgbo` (12-bar window), `oi_rel` (level against the 100-bar mean), z-scored and cut at \(\pm5\). Logistic with 11 against 14 or 17 features; lag-one control; 100 draws of 3 and of 6 random features. Not used: the exchange API for open interest (replaced by archives, see C10).

#### Pre-registered criteria.

The features, the model and the controls were written before the run. The tilt (weights \(1.5\), 1 and \(0.5\) by tercile of `oi_chg6`) was **not**: it was designed after seeing the correlations, as the eighth weighting tried on these trades. Its result is a hypothesis.

#### Results.

Table [45](#tab:c09main). Model Sharpe 1.11 (reference), with funding 1.11, with OI 1.09, with both 1.09 and with the lag 1.10. Change of gain: funding \(-\)0.02 (week-block \(p=0.56\)), OI \(-\)0.01 (\(p=0.54\)), both \(-\)0.01 (\(p=0.52\)). The share of random draws doing better than the model with the added features is 65 % for funding, 47 % for OI and 58 % for both. For the product with volatility it is 43 %, 5 % and 14 %. Univariate: OI change over 24 hours has a rank correlation of \(-\)0.15 with the trade return (12 bars: \(-\)0.14, level: \(-\)0.15), negative in each year from 2023 to 2026 (\(-\)0.15, \(-\)0.11, \(-\)0.23, \(-\)0.17); mean trade return by tercile 3.4 %, 2.2 % and 1.2 % (Table [46](#tab:c09uni)). Funding has correlations of 0.06, \(-\)0.01 and \(-\)0.03, with signs that change. Post hoc tilt: gain 0.32 point for the model (week-block \(p=0.11\)) and 0.33 for the product (\(p=0.05\)); Sharpe 1.13 and 1.23, almost unchanged; at $5 M costs 1.05 to 1.11.

<div id="tab:c09main">

| Features                                                                                                            | Sharpe |   Gain |          Change (\(p\)) | Sharpe, prod. | Gain, prod. |          Change (\(p\)) |  $5 M costs |
| :------------------------------------------------------------------------------------------------------------------ | -----: | -----: | ----------------------: | ------------: | ----------: | ----------------------: | ----------: |
| <span id="tab:c09main" label="tab:c09main">\[tab:c09main\]</span> 11 features, trained on events with open interest |   1.11 | \+0.35 |                       – |          1.23 |      \+0.70 |                       – | 1.10 / 1.04 |
| 11 features, frozen model (all 1 659 events)                                                                        |   1.09 | \+0.38 |           \+0.03 (0.38) |          1.23 |      \+0.74 |           \+0.05 (0.20) | 1.10 / 1.04 |
| \+ 3 funding features                                                                                               |   1.11 | \+0.33 |        \(-\)0.02 (0.56) |          1.23 |      \+0.70 |           \+0.00 (0.46) | 1.11 / 1.04 |
| \+ 3 open-interest features                                                                                         |   1.09 | \+0.35 |        \(-\)0.01 (0.54) |          1.21 |      \+0.75 |           \+0.06 (0.28) | 1.09 / 1.03 |
| \+ 6 features (funding and open interest)                                                                           |   1.09 | \+0.34 |        \(-\)0.01 (0.52) |          1.22 |      \+0.76 |           \+0.06 (0.29) | 1.10 / 1.04 |
| \+ 6 features, lagged one more bar                                                                                  |   1.10 | \+0.34 |        \(-\)0.01 (0.55) |          1.23 |      \+0.73 |           \+0.03 (0.36) | 1.11 / 1.04 |
| \+ 3 random features (mean of 100 draws)                                                                            |      – | \+0.35 | \(-\)0.00 (\(\pm\)0.03) |             – |      \+0.69 | \(-\)0.00 (\(\pm\)0.03) |           – |
| Post hoc: base weights \(\times\) tercile tilt of OI change                                                         |   1.13 | \+0.67 |           \+0.32 (0.11) |          1.23 |      \+1.03 |           \+0.33 (0.05) | 1.11 / 1.05 |

Funding and open-interest features added to the sizing model; change of gain with the week-block \(p\); product with volatility; Sharpe at $5 M capital for the two impact coefficients.

</div>

<div id="tab:c09uni">

| Feature                                                                        | Rank corr. |      2023 |      2024 |      2025 |      2026 |   Low | Middle |  High |
| :----------------------------------------------------------------------------- | ---------: | --------: | --------: | --------: | --------: | ----: | -----: | ----: |
| <span id="tab:c09uni" label="tab:c09uni">\[tab:c09uni\]</span> OI change, 24 h |  \(-\)0.15 | \(-\)0.15 | \(-\)0.11 | \(-\)0.23 | \(-\)0.17 | 3.4 % |  2.2 % | 1.2 % |
| OI change, 12 bars                                                             |  \(-\)0.14 | \(-\)0.14 | \(-\)0.06 | \(-\)0.22 | \(-\)0.18 | 2.9 % |  2.6 % | 1.2 % |
| OI level vs 100 bars                                                           |  \(-\)0.15 | \(-\)0.15 | \(-\)0.02 | \(-\)0.26 | \(-\)0.20 | 3.2 % |  2.6 % | 1.0 % |
| Funding, last rate                                                             |       0.06 | \(-\)0.02 |      0.11 |      0.13 |      0.05 | 1.7 % |  1.3 % | 4.0 % |
| Funding, 3 days                                                                |  \(-\)0.01 | \(-\)0.06 |      0.07 | \(-\)0.04 | \(-\)0.06 | 2.7 % |  1.8 % | 2.5 % |
| Funding, level                                                                 |  \(-\)0.03 | \(-\)0.07 | \(-\)0.02 | \(-\)0.10 |      0.00 | 2.3 % |  1.3 % | 4.3 % |

One feature at a time: rank correlation with the trade return, by year, and mean trade return (%) by tercile.

</div>

#### Doubts and controls.

*Why does the model not use a correlation of \(-\)0.15?* Partly because the feature overlaps with what the model already knows (correlation of the feature with the model score \(-\)0.28) and the partial correlation given the score is \(-\)0.13; the logistic coefficient of the feature, \(-\)0.30, is among the largest of the model (the one-bar return has 0.30). The logistic learns whether a trade wins or loses, while the effect may be on the size of the return; this was not tested. *Chance among many comparisons:* the post hoc tilt is the eighth weighting on these trades; in the random control the OI product does better than 5 % of the draws, which is one of six comparisons. *Concentration:* the tilt gain of the product by year is \(+\)0.19, \(+\)0.19, \(+\)0.93 and \(+\)0.24 point: mostly 2025, from a few large trades. For the model alone it is \(+\)1.11 in 2025 and \(-\)0.10 in 2026. *Does restricting to events with OI cost anything?* The frozen model trained on all events gives a change of 0.03 point: no.

#### What we got wrong.

The first run was worse than the random control (change of gain \(-\)0.12 point, heavy tails up to 38, 233 events without OI filled with zero in training; figures from the research log, no result file kept). Fix: cut the z-scores at \(\pm5\) and remove the events without OI from every variant. The reported run is the second.

#### Decision.

Funding dropped. OI: no gain through the logistic; the tilt is a hypothesis, not a result. It was frozen as a third rule (C10) so that it can be scored on future trades.

#### Open.

Whether the OI effect is on the size of the move rather than its sign (the logistic predicts only the sign). Whether it is specific to the small coins of the 50 (tested in C11).

## Third frozen rule: model \(\times\) volatility \(\times\) open-interest tilt

**Verdict card.** Question: Can the open-interest tilt of C09 be frozen as a third rule, so that a forward test can tell chance from effect? Verdict: Frozen on 2026-12-23 16:00 (commit 4640668). In-sample baseline: Sharpe 0.96 (equal), 1.23 (rule 4) and 1.23 (rule 5); gain 1.03 point against 0.70 for rule 4 (week-block 5th percentile 0.16, \(p=0.026\)). Forward: 0 of 200 trades. Decision: Freeze 5 of 5. The tilt is kept only if it adds to rule 4 on the same forward trades.

#### Question and why now.

The OI correlation was a post hoc finding. Freezing it costs nothing and gives the only independent test it can get.

#### Data and protocol.

Script `frozen_size_oi.py`; file `frozen_size_oi.json`. Same freeze time and trades as C02 and C05; the first two files are unchanged (hashes stored, with `run_oi_funding.py`, `run_taker.py` and `fetch_oi_funding.py`; the stored hashes of the third freeze are in the JSON file). Weight \(w=\mathrm{clip}(p/b,0,2)\cdot\mathrm{clip}(m/\sigma,0,2)\cdot t/c_3\) with tilt \(t\) equal to 1.5, 1 or 0.5 for `oi_chg6` (z-score, cut at \(\pm5\)) below 0.513, below 2.342, or above (the terciles of the events with OI before the freeze); \(c_3=1.215\) (mean of the product over the 1 213 walk-forward trades with OI); maximal weight 3.93; a missing OI gives tilt 1 and is counted. The forward OI is read from the public daily archive and a trade is scored only once it is closed. The exchange API for open-interest history was rejected: its snapshot stamped at the entry open differs by 5 minutes from the archive, and in an example (WLD) the tilt tercile flipped.

#### Pre-registered criteria.

Written in `frozen_size_oi.json`: at least 200 forward trades; accept if the gain is positive, its week-block 5th percentile is positive, the shuffle \(p<0.05\), *and* the gain exceeds that of rule 4 on the same trades; reject if at least 200 trades are scored and the gain is not positive or not above that of rule 4. The tilt itself was designed after the data: the baseline is a hypothesis.

#### Results.

Baseline on 1 213 trades (walk-forward 2023 to 2026, events with OI): Sharpe 0.96, 1.23, 1.23 (1.24 with fixed cuts); gain 0.70 for rule 4 and 1.03 for rule 5 (1.06 fixed cuts), week-block 5th percentile 0.16 and \(p=0.026\). The tilt shares are 34 %, 34 % and 32 %. The Sharpe does not change between rule 4 and rule 5; the gain does, so it comes from few large trades. Forward: 0 trades. The scoring path was run on trades since June 2026 (155 trades, in sample, not evidence; figure from the research log). Figure [6](#fig:c10size) shows the three rules and the inputs tested.

![Left: Sharpe of the three sizing rules against equal weights, walk-forward, in sample for the rule. Right: change of gain per trade when inputs are added, against random inputs of the same number (grey band).](fig_size)

#### Doubts and controls.

*Chance:* the tilt is the eighth weighting on the same trades and was chosen after seeing the correlation. The control is the forward test and the out-of-sample test of C11. *Fixed or yearly cuts:* the two cuts give nearly the same Sharpe (1.24 and 1.23), so the result does not depend on how the terciles are cut. *Concentration:* most of the gain is in 2025 (C09). *Tail weight:* the maximal weight is 3.93, larger than in the other rules, so a few trades matter much.

#### What we got wrong.

Nothing found in the freeze itself. The exchange API was first considered for the forward open interest and was rejected after the test described above; the archive is used instead.

#### Decision.

Frozen and unchanged. Rule 5 has the most selection behind it (eighth weighting, chosen after the data), and C11 later lowered the confidence in it.

#### Open.

Forward verdict. Missing OI in the forward period is counted as a tilt of 1.

## Out-of-sample test of the open-interest tilt on 8 other coins

**Verdict card.** Question: Does the open-interest effect of C09 appear on coins that were not in the 50-coin sample? Verdict: Not confirmed. On 304 trades the rank correlation is \(-\)0.016 (one-sided permutation \(p=0.38\)) against \(-\)0.15 on the 50 coins; tilt gain 0.04 point, week-block 5th percentile \(-\)0.26, week-block \(p=0.41\), shuffle \(p=0.40\). Decision: Negative. Rule 5 stays frozen and is scored forward, with lower confidence.

#### Question and why now.

A post hoc effect on one sample needs a sample with no overlap. The 8 original coins are not in the 50.

#### Data and protocol.

Scripts `fetch_oi_oos.py` and `run_oi_oos.py`; results `oi_oos.json`, `oi_oos_trades.csv`. The 8 original coins (spot 4-hour bars, local) with the frozen breakout; OI from the same public daily archives, fetched gently (3 threads, a pause between requests, automatic stop on repeated errors; no throttling and no error in about 7 000 requests). The archives start between December 2021 and June 2022 (BTC in January 2021), so 304 of 570 events from January 2021 to February 2026 have OI. The cuts 0.513 and 2.342 and the multipliers \(1.5\), 1, \(0.5\) are those of rule 5, with no refit. Not used: any refit, any of the 50 coins.

#### Pre-registered criteria.

Written in the script before the run: confirmed if the Spearman correlation of `oi_chg6` with the trade return is negative with one-sided permutation \(p<0.05\) *and* the tilt gain is positive with a week-block 5th percentile above zero.

#### Results.

Rank correlation \(-\)0.016 (against \(-\)0.15); by year (\(+\)0.22, \(-\)0.09, \(-\)0.15, \(+\)0.02 and \(+\)0.20 for 2022 to 2026) the sign is not stable. Mean trade return by tercile 1.1 %, 3.0 % and 0.2 % (not monotonic). Mean trade 1.68 % with equal weights and 1.72 % with the tilt. Table [47](#tab:c11terc) and Table [48](#tab:c11year).

<div id="tab:c11terc">

| Tercile                                                                                       | Trades | Mean trade (%) | Weight |
| :-------------------------------------------------------------------------------------------- | -----: | -------------: | -----: |
| <span id="tab:c11terc" label="tab:c11terc">\[tab:c11terc\]</span> Lowest tercile of OI change |    114 |          1.1 % |    1.5 |
| Middle                                                                                        |    123 |          3.0 % |      1 |
| Highest                                                                                       |     67 |          0.2 % |    0.5 |

Terciles of the OI change with the frozen cuts: trades, mean trade return and weight of the tilt.

</div>

<div id="tab:c11year">

|                                                                   Year | Trades | Rank corr. |
| ---------------------------------------------------------------------: | -----: | ---------: |
| <span id="tab:c11year" label="tab:c11year">\[tab:c11year\]</span> 2022 |     46 |  \(+\)0.22 |
|                                                                   2023 |     96 |  \(-\)0.09 |
|                                                                   2024 |     68 |  \(-\)0.15 |
|                                                                   2025 |     72 |  \(+\)0.02 |
|                                                                   2026 |     15 |  \(+\)0.20 |

Rank correlation by year (trades closed that year).

</div>

#### Doubts and controls.

*Is the test powerful enough?* The standard error of the correlation is about 0.06 and a true correlation of \(-\)0.15 would be found about 80 % of the time (estimated, from the research log). So a null result is informative but not conclusive. *Why might the 8 coins differ?* The effect may belong to small coins, there is a mismatch between spot bars and perpetual OI, or the effect on the 50 coins was chance among the weightings tried. The test cannot separate these. *Does the sample have enough years?* The last year has few trades (15).

#### What we got wrong.

Nothing found. The confidence in rule 5 is lowered.

#### Decision.

Not confirmed. Rule 5 is not changed (it is frozen) and is scored forward; do not rely on it until it has passed.

#### Open.

The 8 coins are 8 assets only, large ones: a test on the other perpetuals with later data would be the cleaner one, and is the forward test.

## Top-trader long/short ratio on the 8 original coins

**Verdict card.** Question: Does the long/short ratio of the top traders on Binance predict the return of the breakout trade? Verdict: No information. Largest rank correlation 0.044 in absolute value, smallest \(p\) 0.46, against the threshold 0.0125; 0 signals and 0 hints among 4 features. Decision: No information. Nothing frozen, no rule changed, not extended to the 50 coins.

#### Question and why now.

Top traders are a candidate source of information that is not in price, volume, OI or funding. The same cheap archives had just been used for C11, so the data was available.

#### Data and protocol.

Scripts `fetch_toptrader.py` and `run_toptrader.py`; result `toptrader.json`. Same public daily “metrics” archives as C11 (3 threads, a pause between requests, automatic stop, about 7 000 requests, no error). All-account and taker ratios were also stored but *not* tested in this study (see C13). The 8 original coins; trades closing before 2026-02-28; 262 trades. Four features: log ratio of top-trader accounts and of top-trader positions, as a level and as a 24-hour change, each z-scored against the 100 previous bins and cut at \(\pm5\) (`ta_lvl`, `tp_lvl`, `ta_chg6`, `tp_chg6`). Not used: the 50 coins, any model.

#### Pre-registered criteria.

Written before the run: Spearman correlation with the trade return, two-sided; threshold \(0.05/4=0.0125\) (four features); a “signal” also needs the same sign in every year with at least 40 trades, and a lag-one correlation of the same sign with \(p<0.05\); a “hint” has \(p<0.05\) without being a signal.

#### Results.

Table [49](#tab:c12main): correlations 0.043, \(-\)0.028, \(-\)0.044 and \(-\)0.006 (in the order accounts level, positions level, accounts change, positions change) with \(p\) from 0.46 to 0.93; none is below 0.0125. With one more lag the correlations are \(+\)0.10, \(-\)0.03, \(+\)0.02 and \(-\)0.03. The terciles are not monotonic and the yearly sign changes (positions level: \(-\)0.03, \(-\)0.26 and \(+\)0.06 for 2023 to 2025).

<div id="tab:c12main">

| Feature                                                                                        | Trades | Rank corr. | \(p\) |     Lag 1 | \(p\) |   Low | Middle |  High | By year (rank corr.)                    |
| :--------------------------------------------------------------------------------------------- | -----: | ---------: | ----: | --------: | ----: | ----: | -----: | ----: | :-------------------------------------- |
| <span id="tab:c12main" label="tab:c12main">\[tab:c12main\]</span> Top traders, accounts, level |    262 | \(+\)0.043 |  0.49 | \(+\)0.10 |  0.13 | 1.1 % |  2.9 % | 1.6 % | 23: +0.01, 24: +0.00, 25: +0.08         |
| Top traders, positions, level                                                                  |    262 | \(-\)0.028 |  0.66 | \(-\)0.03 |  0.63 | 1.6 % |  2.7 % | 1.3 % | 23: \(-\)0.03, 24: \(-\)0.26, 25: +0.06 |
| Top traders, accounts, 24 h change                                                             |    262 | \(-\)0.044 |  0.46 | \(+\)0.02 |  0.80 | 2.2 % |  2.2 % | 1.2 % | 23: \(-\)0.00, 24: +0.04, 25: \(-\)0.08 |
| Top traders, positions, 24 h change                                                            |    262 | \(-\)0.006 |  0.93 | \(-\)0.03 |  0.67 | 1.9 % |  2.8 % | 1.0 % | 23: +0.11, 24: \(-\)0.06, 25: \(-\)0.04 |

Long/short ratio of the top traders, 4 features, trades before 2026-02-28 on the 8 coins. Rank correlation with the trade return and its \(p\); the same with one more lag; mean trade return by tercile; rank correlation by year. Threshold \(p<0.0125\) for a signal.

</div>

#### Doubts and controls.

*Power:* the standard error of a correlation is about 0.06 on this sample, and an effect as large as the one seen on the 50 coins (\(-\)0.15) would have been found only about half of the time at the corrected threshold (estimated, figure from the research log, no result file). So a small effect could be missed. *Correlation between the two ratios:* accounts and positions are correlated at 0.20, so the four features are not independent and the threshold for four tests is conservative. *Multiple tests:* the four tests are corrected by the threshold, and no result is near it.

#### What we got wrong.

Nothing found.

#### Decision.

Dropped: no information. Not extended to the 50 coins, since the 8-coin result gives no reason to.

#### Open.

Small effects are not excluded; the sample is small. Any such effect would need a bigger sample to be seen.

## All-accounts and taker long/short ratios on the 8 original coins

**Verdict card.** Question: Do the ratio of all accounts and the taker volume ratio, left untested in C12, predict the breakout trade return? Verdict: No information. Largest rank correlation 0.051 in absolute value, smallest \(p\) 0.39, against the threshold 0.0125; 0 signals and 0 hints among 4 features. Decision: No information. Nothing frozen, no rule changed, not extended to the 50 coins. The criteria were written in the script header before the run.

#### Question and why now.

These two series were downloaded with the top-trader ratio (C12) but not tested there. After a request to test the taker ratio, they were tested with the identical protocol and no new download.

#### Data and protocol.

Script `run_ls_others.py`; result `ls_others.json`. Data already local from C12 (all-accounts ratio `ga`, taker volume ratio `tk`); no download. Four features: `ga_lvl`, `tk_lvl`, `ga_chg6`, `tk_chg6`, z-scored against the 100 previous bins and cut at \(\pm5\). Same cut as C12 (trades closing before 2026-02-28), 298 to 304 trades. Not used: the 50 coins, any model.

#### Pre-registered criteria.

Written in the script header *before the run*: two-sided Spearman correlation with the trade return; threshold \(0.05/4=0.0125\); a signal needs the same sign in every year with at least 40 trades and a lag-one correlation of the same sign with \(p<0.05\). Same rule as C12.

#### Results.

Table [50](#tab:c13main). Correlations: \(-\)0.008 (all accounts, level), \(-\)0.051 (taker, level), \(-\)0.043 (all accounts, change) and \(-\)0.018 (taker, change), with \(p\) of 0.88, 0.39, 0.45 and 0.75: none passes 0.0125. With one more lag: \(+\)0.03, \(-\)0.03, \(+\)0.02 and \(-\)0.11 (the last has \(p=0.07\), not below the threshold). Terciles are not monotonic (taker level: 1.8 %, 2.2 % and 1.0 %) and the yearly sign changes (all accounts, level: \(-\)0.37 in 2022 and \(+\)0.13 in 2025).

<div id="tab:c13main">

| Feature                                                                               | Trades | Rank corr. | \(p\) |     Lag 1 | \(p\) |   Low | Middle |  High | By year (rank corr.)                                       |
| :------------------------------------------------------------------------------------ | -----: | ---------: | ----: | --------: | ----: | ----: | -----: | ----: | :--------------------------------------------------------- |
| <span id="tab:c13main" label="tab:c13main">\[tab:c13main\]</span> All accounts, level |    304 | \(-\)0.008 |  0.88 | \(+\)0.03 |  0.57 | 1.2 % |  2.6 % | 1.3 % | 22: \(-\)0.37, 23: +0.01, 24: +0.08, 25: +0.13             |
| Taker volume ratio, level                                                             |    298 | \(-\)0.051 |  0.39 | \(-\)0.03 |  0.56 | 1.8 % |  2.2 % | 1.0 % | 22: \(-\)0.03, 23: \(-\)0.01, 24: \(-\)0.07, 25: \(-\)0.08 |
| All accounts, 24 h change                                                             |    304 | \(-\)0.043 |  0.45 | \(+\)0.02 |  0.77 | 2.0 % |  2.2 % | 0.9 % | 22: \(-\)0.30, 23: +0.01, 24: +0.09, 25: +0.00             |
| Taker volume ratio, 24 h change                                                       |    298 | \(-\)0.018 |  0.75 | \(-\)0.11 |  0.07 | 1.4 % |  2.2 % | 1.5 % | 22: \(-\)0.06, 23: \(-\)0.14, 24: +0.09, 25: +0.01         |

All-accounts and taker long/short ratios on the 8 coins, trades before 2026-02-28. Same columns as the top-trader table.

</div>

#### Doubts and controls.

*Power:* as in C12, a small effect could be missed. *Is the result driven by one feature?* The correlation between the two level series is \(-\)0.02, so they are different information; neither is near the threshold. *Taker ratio:* this one comes from the daily “metrics” archive, not from the klines used in C08, so it is a second, different measure of taker activity.

#### What we got wrong.

Nothing found. The 2026-12-24 short report mentions only the top-trader ratio; this study was run after it and is not yet in it.

#### Decision.

Dropped: no information. Not extended to the 50 coins.

#### Open.

Same as C12.

## State of the five freezes

**Verdict card.** Question: What is frozen, since when, how many forward trades are scored, and what rule gives the verdict? Verdict: Five rules are frozen. On 2026-12-24 the forward count is 1 for the breakout (last score 2026-12-24), 0, 0 and 0 for the three sizing rules. Every verdict is therefore pending. Decision: Frozen. No rule, threshold or script is changed before the forward verdicts.

#### Question and why now.

Each study above ends with a hypothesis. The only test that is independent of the choices made on past data is to freeze the rule and wait. This subsection is the register.

#### Data and protocol.

Each freeze has a JSON file in `results/` with the rule, the freeze time, the git commit, the code hashes, the in-sample baseline and the verdict rule, and a history file with one row per update. Forward trades are those that open after the freeze, scored only once closed. Freeze times: breakout 2026-10-25 20:00 (commit 6478cd0), gate 2026-12-14 16:00 (02272eb), sizing rules 2026-12-23 16:00 (4090101, 79e7f97 and 4640668). Update scripts are in Table [53](#tab:c14update).

#### Pre-registered criteria.

In the files, written at the freeze. Breakout: at least 100 forward trades; accept if the mean net return is positive, the bootstrap 5th percentile is positive and the random-entry \(p<0.05\). Gate: at least 100 kept trades; accept if the kept mean is positive and above the vetoed mean. Sizing rules: at least 200 forward trades, accept if gain \(>0\), bootstrap 5th percentile \(>0\) and shuffle \(p<0.05\); rule 4 must beat rule 3 and rule 5 must beat rule 4 on the same trades. The summary table of the short report is repeated in Table [51](#tab:c14freezes).

#### Results.

Forward count: 1 (breakout, last score 2026-12-24), 0, 0 and 0 (sizing rules, 2026-12-24). The gate has no history file yet. Baselines (in sample, Table [52](#tab:c14base)): breakout 529 development trades with mean 2.75 %, bootstrap 5th percentile 1.6 % and win rate 58 %, and 41 trades seen between the end of the development period and the freeze with mean 3.17 % (bootstrap 5th percentile \(-\)1.6 %, so *not* significant); gate: 321 kept of 396 trades, kept mean 3.23 %, vetoed mean \(-\)0.77 %, bootstrap 5th percentile of the kept trades 1.8 %. At the rate of the 50 perpetuals about 300 sizing trades come each year (estimated), so 200 take about 8 months; the 8-coin breakout, at about 5 trades a month, needs about 20 months for its 100 trades (estimated in the 2026-10-25 report).

<div id="tab:c14freezes">

| Rule                                                                                                  | Freeze date |  Trades | Criterion                                                           |
| :---------------------------------------------------------------------------------------------------- | :---------- | ------: | :------------------------------------------------------------------ |
| <span id="tab:c14freezes" label="tab:c14freezes">\[tab:c14freezes\]</span> 1. Breakout rule (8 coins) | 25 Oct 2026 | 1 / 100 | mean net \(>0\), bootstrap 5th pct \(>0\), random-entry \(p<0.05\)  |
| 2\. BTC 50-day gate                                                                                   | 14 Dec 2026 | 0 / 100 | kept mean \(>0\) and above vetoed mean                              |
| 3\. Sizing: model                                                                                     | 23 Dec 2026 | 0 / 200 | gain per trade \(>0\), bootstrap 5th pct \(>0\), shuffle \(p<0.05\) |
| 4\. Sizing: model \(\times\) volatility                                                               | 23 Dec 2026 | 0 / 200 | as rule 3; volatility kept only if it adds to rule 3                |
| 5\. Sizing: + open-interest tilt                                                                      | 23 Dec 2026 | 0 / 200 | as rule 3; tilt kept only if it adds to rule 4                      |
| 6\. Breakout, top 50 point in time                                                                    | 24 Dec 2026 | 0 / 200 | as rule 1, on the coins of the month’s top 50                       |

The five freezes (summary table of the short report).

</div>

<div id="tab:c14base">

| Rule                                                                                   | Freeze time      | Commit  | Baseline                                                               |
| :------------------------------------------------------------------------------------- | :--------------- | :------ | :--------------------------------------------------------------------- |
| <span id="tab:c14base" label="tab:c14base">\[tab:c14base\]</span> 1. Breakout, 8 coins | 2026-10-25 20:00 | 6478cd0 | 529 trades, mean 2.75 %, boot. 5th pct 1.6 % (before 2026-02-28)       |
| 2\. BTC 50-day gate                                                                    | 2026-12-14 16:00 | 02272eb | 321 kept of 396, kept mean 3.23 %, vetoed \(-\)0.77 % (2021 to freeze) |
| 3\. Sizing: model                                                                      | 2026-12-23 16:00 | 4090101 | 1404 trades, Sharpe 1.02 to 1.16, gain 0.37 pt, week \(p\) 0.003       |
| 4\. Sizing: model \(\times\) volatility                                                | 2026-12-23 16:00 | 79e7f97 | 1426 trades, Sharpe 0.97 to 1.23, gain 0.70 pt, week \(p\) 0.013       |
| 5\. Sizing: + open-interest tilt                                                       | 2026-12-23 16:00 | 4640668 | 1213 trades, Sharpe 0.96 to 1.23, gain 1.03 pt, week \(p\) 0.026       |

Baselines at the freeze (in sample) and commit of each rule.

</div>

<div id="tab:c14update">

| Rule                                                                                | Scripts, in order                                  | Files written                                         |
| :---------------------------------------------------------------------------------- | :------------------------------------------------- | :---------------------------------------------------- |
| <span id="tab:c14update" label="tab:c14update">\[tab:c14update\]</span> 1. Breakout | `frozen_breakout.py` (fetches the new bars itself) | `frozen_breakout.json`, `frozen_breakout_history.csv` |
| 2\. Gate                                                                            | `frozen_gate.py` (after `fetch_klines.py`)         | `frozen_gate.json`                                    |
| 3\. Model sizing                                                                    | `fetch_perp_klines.py`, `frozen_size.py`           | `frozen_size.json`, `frozen_size_history.csv`         |
| 4\. Model \(\times\) volatility                                                     | as 3, then `frozen_size_vol.py`                    | `frozen_size_vol.json`, `frozen_size_vol_history.csv` |
| 5\. OI tilt                                                                         | as 4, then `frozen_size_oi.py`                     | `frozen_size_oi.json`, `frozen_size_oi_history.csv`   |

How to update each score.

</div>

#### Doubts and controls.

*Baselines are in sample:* they are not evidence (the breakout is partly seen data, with 41 trades whose bootstrap lower bound is below zero). *Overlap:* the sizing rules share the same trades, so the three forward verdicts are not independent. *Slow data:* each forward score is as slow as the trade count. *Risk of changing the rule after peeking:* the verdict rule and the hashes are stored; a change of any script changes its hash and would be seen.

#### What we got wrong.

The breakout was frozen with a baseline of seen trades that is not significant (the 5th percentile is below zero); it is recorded in the file as seen data and not as evidence. The five scores are not on the same date: the breakout history ends on 2026-12-24 and the sizing histories on 2026-12-24; each `asof` column must be read, and the update scripts must all be run again at the next score.

#### Decision.

All five rules stay frozen. Next score: run the update scripts of Table [53](#tab:c14update) (after fetching the bars) and read the history files; nothing is accepted or rejected before the stated counts.

#### Open.

Five verdicts, each waiting for its count. If the sizing rules are rejected, the sizing chapter closes as a negative result; if the breakout fails, the other four rules lose their object.

# Survivorship-free universe

All earlier studies of Part I and of chapters A to C used coins that were chosen in 2026 and are mostly still listed. A rule tested on such coins can look better than it was, because the coins that were delisted or collapsed are missing. This chapter repeats the frozen breakout on a universe that was built to remove that bias (study [4.1](#st:D01-pit-universe)), then records one finding that was not planned and was written after seeing the result (study [4.2](#st:D02-selection-effect)), then tests a volume-weighted portfolio on the same universe (study [4.3](#st:D03-volume-weighted)), charges the funding rate on the trades of D01 (study [4.4](#st:D04-funding)), then applies the same rule to a period that was never used, Binance spot in 2018 and 2019 (study [4.5](#st:D05-spot2018)), and repeats it on 2017 to 2019 data of three older exchanges, Bitfinex, Coinbase and Bitstamp (study [4.6](#st:D08-old-venues)). The two last records are different: study [4.13](#st:D06-forward) records the six frozen forward tests and the procedure that updates them (it includes the sixth freeze, made after D01 to D05 were written), and study [4.14](#st:D07-vs-btc) draws the cumulative return of the frozen strategies against Bitcoin. Nothing else in this chapter is frozen and no rule was changed.

## Point-in-time universe with delisted coins

**Verdict card.** Question: Does the frozen breakout keep a positive net return per trade when it is run, with no refitting, on every liquid Binance USDT perpetual of the time, delisted coins included, and on coins that no earlier study has used? Verdict: Weakened (the verdict rule was written before the run). C1 true: all eligible coins give \(+\)1.94 % per trade net on 2 502 trades, week-block 5th percentile \(+\)0.71 % (must be above zero, with at least 1 500 trades). C2 false: on the 254 NEW coins the mean is \(+\)0.06 % and the 5th percentile \(-\)1.76 %. C3: alive minus delisted is \(+\)1.19 points, 5th percentile \(-\)0.93 (material only above 0.5): not material. C4: the BTC gate is confirmed. Decision: Nothing frozen, no rule changed. The earlier per-trade gains are read as inflated by the choice of coins; the gate stays.

#### Question and why now.

The 2026-10-25 report listed survivorship as a limit: seven of the eight coins were still listed and several had risen by a large factor, and the open items asked for a point-in-time universe with delisted coins (even the second universe of chapter B, with LUNA, MATIC and EOS, was a fixed list of 50 coins). The owner asked to build that universe. The fear was concrete: the breakout is long only, so trades on coins that later disappeared could have a much lower mean than trades on survivors, and the headline per-trade mean (about two to three percent net in the earlier studies) would then be too high.

#### Data and protocol.

Scripts `fetch_universe.py` (three stages: list, download, build) and `run_pit_universe.py`. Source: the public monthly archive of `data.binance.vision`, 4-hour klines of every USDT perpetual ever listed. The manifest holds 935 symbols and 24 050 monthly files (2020-01 to 2026-11). We removed 248 tokenised stocks and commodities (contract type `TRADIFI_PERPETUAL` in `exchange_info.csv`) and 2 further symbols with a stablecoin or metal underlying (PAXG, USDC), which leaves 685 coins and 22 650 files (185 MB, measured from the manifest sizes). The downloader uses 3 threads and a pause of 0.25 s between requests, and it stops by itself on HTTP 403, 418 or 429; the log reports 0 rate-limit errors (figure from the research log, no result file kept). 41 files belong to 5 symbols with non-ASCII names and needed URL quoting. Data end: 2026-11-30 (last complete month). The data folder `data/perp_pit` is not versioned.

Status today comes from the exchange list of 24 December: of the 685 coins, 515 are alive (status trading). 170 are counted as dead: 29 are no longer in the exchange list (delisted) and 141 have status “settling”, which means a delisting is announced. Counting settling coins as dead uses information that was not known at the time of the trade (see doubts).

The rule is the frozen breakout, unchanged (function `breakout_events` of `run_breakout.py`: \(k=12\), \(H=24\), volume spike filter, long only, one position per coin, fee 0.1 % per side). The universe is point in time: on the first bar of each month, a coin is eligible if it has at least 180 complete 4-hour bars before that bar (at most 6 missing) and ranks in the top 50 by mean quote volume over those bars. A trade is kept if its entry falls in a month where its coin is eligible; there are 82 such months from 2020-02. 312 coins were eligible at least once and traded. Groups: ALIVE and DEAD as above; NEW = coins never used in an earlier study (not in `data/perp4h`), OLD = the 58 traded coins of the earlier studies. Not used here: funding rates (charged afterwards on the same trades, study [4.4](#st:D04-funding)), the daily 900-perpetual universe, any refit.

#### Pre-registered criteria.

Written in the docstring of `run_pit_universe.py` *before the first run on this universe* (the header says so and the log repeats it). No earlier commit holds the criteria: the script and its results were committed together, so the claim rests on the header and on the log, not on a commit date. Table [54](#tab:d01crit) gives the four criteria and the result of each. The verdict rule was: confirmed if C1 and C2; weakened if C1 only; not confirmed otherwise. C3 and C4 are reported whatever happens. The bootstrap resamples whole calendar weeks (2 000 draws, seed 20261226) because trades of the same week on many coins are correlated.

<div id="tab:d01crit">

| Id              | Rule written before the run                                             | Measured                                                                                      | Result       |
| :-------------- | :---------------------------------------------------------------------- | :-------------------------------------------------------------------------------------------- | :----------- |
| C1 survives     | ALL mean \(>0\), 5th percentile \(>0\), at least 1 500 trades           | \(+\)1.94 %, 5th pct \(+\)0.71 %, 2 502 trades on 312 coins                                   | true         |
| C2 independent  | NEW coins: mean \(>0\) and 5th percentile \(>0\)                        | \(+\)0.06 %, 5th pct \(-\)1.76 %, 1 017 trades on 254 coins                                   | false        |
| C3 survivorship | alive \(-\) dead; material if 5th percentile \(>\) 0.5 point            | \(+\)1.19 points, 90 % interval \[\(-\)0.93, \(+\)3.48\]                                      | not material |
| C4 gate kept    | BTC above its 50-day average: kept \(-\) blocked, 5th percentile \(>0\) | kept \(+\)3.00 % (1 867), blocked \(-\)1.15 % (635); difference 5th pct \(+\)0.53, \(p=0.03\) | confirmed    |
| Verdict         | C1 yes, C2 no                                                           |                                                                                               | weakened     |

Pre-registered criteria of D01 and their result. All means are net of the fee of 0.1 % per side.

</div>

#### Results.

Table [55](#tab:d01groups) gives the groups. All eligible coins keep a positive expectancy: \(+\)1.94 % per trade (win rate 49 %). The delisted coins are lower, \(+\)0.89 % on 275 trades, but their 5th percentile is \(-\)1.37 %, so the data cannot separate them from the alive coins (\(+\)2.07 %); this is why C3 is not material. The split that matters is NEW against OLD: the OLD coins give \(+\)3.23 % (5th percentile \(+\)2.00 %), the NEW coins \(+\)0.06 % with a median trade of \(-\)2.3 %. From 2022 on, all eligible coins give \(+\)0.95 % (5th percentile \(-\)0.53 %) and the NEW coins \(-\)0.79 %.

<div id="tab:d01groups">

| Group                                                                                               | Trades | Coins |      Mean |  Win |   5th pct |  95th pct |
| :-------------------------------------------------------------------------------------------------- | -----: | ----: | --------: | ---: | --------: | --------: |
| <span id="tab:d01groups" label="tab:d01groups">\[tab:d01groups\]</span> All eligible (criterion C1) |  2 502 |   312 | \(+\)1.94 | 49 % | \(+\)0.71 | \(+\)3.26 |
| Alive today                                                                                         |  2 227 |   251 | \(+\)2.07 | 49 % | \(+\)0.76 | \(+\)3.45 |
| Delisted or settling                                                                                |    275 |    61 | \(+\)0.89 | 46 % | \(-\)1.37 | \(+\)2.97 |
| NEW: never used before (criterion C2)                                                               |  1 017 |   254 | \(+\)0.06 | 43 % | \(-\)1.76 | \(+\)2.27 |
| NEW, alive today                                                                                    |    885 |   203 | \(+\)0.35 | 44 % | \(-\)1.62 | \(+\)2.66 |
| NEW, delisted or settling                                                                           |    132 |    51 | \(-\)1.88 | 41 % | \(-\)4.85 | \(+\)0.77 |
| OLD: coins of the earlier studies                                                                   |  1 485 |    58 | \(+\)3.23 | 52 % | \(+\)2.00 | \(+\)4.46 |
| All eligible, entries from 2022                                                                     |  1 820 |   292 | \(+\)0.95 | 47 % | \(-\)0.53 | \(+\)2.47 |
| NEW, entries from 2022                                                                              |    726 |   234 | \(-\)0.79 | 41 % | \(-\)3.05 | \(+\)1.89 |

Groups of trades (point-in-time top 50, 2020-02 to 2026-11-30). Mean net per trade in percent; the 5th and 95th percentiles are week-block bootstrap limits of the mean (from `pit_universe.json`; counts and means checked against the trade file).

</div>

Table [56](#tab:d01years) gives the years. 2 years out of 7 are negative for all coins (2022 and 2026). The DEAD column has a mean of \(-\)20.8 % in 2026 on only 6 trades: this is not interpretable. The equal-weight portfolio over the eligible coins (bar return averaged over the eligible coins, zero when flat) has a Sharpe ratio of 0.90 for the whole period and 0.38 from 2022; annual return 13 % and maximum drawdown \(-\)23 % (figures from the research log, no result file kept). The Sharpe ratio of 1.40 of the 50-coin study (chapter B) is *not comparable*: other coins, other period, no point-in-time selection.

<div id="tab:d01years">

|                                                                      Year | \(n\) all |      All | \(n\) OLD |      OLD | \(n\) NEW |      NEW | \(n\) dead |      Dead |
| ------------------------------------------------------------------------: | --------: | -------: | --------: | -------: | --------: | -------: | ---------: | --------: |
| <span id="tab:d01years" label="tab:d01years">\[tab:d01years\]</span> 2020 |       277 | \(+\)2.7 |       161 | \(+\)2.1 |       116 | \(+\)3.6 |         32 |  \(+\)5.2 |
|                                                                      2021 |       405 | \(+\)5.9 |       230 | \(+\)9.4 |       175 | \(+\)1.3 |         65 |  \(+\)5.4 |
|                                                                      2022 |       296 | \(-\)1.5 |       185 | \(+\)0.4 |       111 | \(-\)4.9 |         42 |  \(-\)2.7 |
|                                                                      2023 |       521 | \(+\)1.9 |       351 | \(+\)2.5 |       170 | \(+\)0.8 |         87 |  \(+\)0.2 |
|                                                                      2024 |       389 | \(+\)2.0 |       227 | \(+\)2.8 |       162 | \(+\)0.8 |         27 |  \(-\)1.1 |
|                                                                      2025 |       302 | \(+\)2.9 |       173 | \(+\)1.4 |       129 | \(+\)4.9 |         16 |  \(-\)1.4 |
|                                                                      2026 |       312 | \(-\)1.5 |       158 | \(+\)3.1 |       154 | \(-\)6.1 |          6 | \(-\)20.8 |

Mean net per trade by year of entry, in percent: all eligible coins, OLD coins, NEW coins, and coins delisted or settling. \(n\) is the number of trades.

</div>

<div id="tab:d01var">

| Variant                                                                                          | Trades |      Mean |   5th pct |        NEW |      Dead |
| :----------------------------------------------------------------------------------------------- | -----: | --------: | --------: | ---------: | --------: |
| <span id="tab:d01var" label="tab:d01var">\[tab:d01var\]</span> Baseline (top 50, 0.1 % per side) |  2 502 | \(+\)1.94 | \(+\)0.71 |  \(+\)0.06 | \(+\)0.89 |
| Top 100 instead of top 50                                                                        |  4 706 | \(+\)1.68 | \(+\)0.60 |  \(+\)0.54 | \(+\)1.35 |
| Cost 0.2 % per side                                                                              |  2 504 | \(+\)1.74 | \(+\)0.47 |  \(-\)0.14 | \(+\)0.69 |
| Top 10 instead of top 50                                                                         |    522 | \(+\)3.97 | \(+\)1.15 | \(+\)28.89 | \(-\)0.72 |

Variants (not criteria). Same rule, other universe size or cost. NEW and Dead columns are the mean per trade in percent of those groups inside the variant.

</div>

#### Doubts and controls.

*Is the edge only a feature of the top-50 cut?* Top 100 gives \(+\)1.68 % (5th percentile \(+\)0.60 %, 4 706 trades); the NEW coins are \(+\)0.5 % there. The edge does not disappear, but it does not appear on NEW coins either. *Costs.* With 0.1 % extra per side the mean is \(+\)1.74 % and the 5th percentile \(+\)0.47 %: the mean falls by exactly the added cost (0.20 point) and stays above zero. The variants keep 2 504 trades instead of 2 502 because they do not drop the first trades that lack a BTC 50-day average (reading of the code). *Top 10.* \(+\)3.97 % on 522 trades looks better, but the NEW coins in the top 10 give \(+\)28.9 %: a handful of trades, not interpretable, and we do not use it. *Settling counted as dead.* A settling coin is in the DEAD group although the delisting was unknown at the time; this makes the DEAD group look worse than a fair at-the-time label, and C3 is not material even so (\(+\)1.19 points, interval \[\(-\)0.93, \(+\)3.48\]). *Gate.* The gate holds on this wider universe: kept \(+\)3.00 % against blocked \(-\)1.15 %, difference of \(+\)4.15 points with 5th percentile \(+\)0.53. The lower limit is small, so it is a confirmation by a thin margin. *Is the point-in-time list really free of survivors?* Only partly: 82 % to 97 % of the point-in-time top 50 are still alive today, by year (figure from the research log, no result file kept). Most large coins survive, so the bias to remove was smaller than feared.

#### What we got wrong.

Nothing was corrected in this study. Two limits stay: the per-trade gains of the earlier studies should now be read with the groups above (OLD coins \(+\)3.23 %, NEW coins \(+\)0.06 %), and the ranking of coins uses quote volume, which can include wash trading and is not modelled.

#### Decision.

Verdict weakened; nothing is frozen, no rule changes, the five forward freezes (chapter C) are unchanged. Files: `results/pit_universe.json`, `results/pit_universe_trades.csv`. The gate is kept, because C4 is confirmed on the wider universe.

#### Open.

Funding is not modelled in this study; study [4.4](#st:D04-funding) charges it on the same trades and the verdict holds. A coin that is in a trade at delisting is not closed at a separate price (the last bar is used). Eligibility is decided monthly. The portfolio figures of the log have no result file. Why OLD and NEW differ is not answered by this study; see D02.

## Post hoc: coins of the earlier studies against new coins

**Verdict card.** Question: Is the difference between OLD coins and NEW coins in D01 large and stable enough to be a finding about how the coin list was chosen? Verdict: Hypothesis, written after seeing the result of D01 (not a criterion). OLD \(-\) NEW is \(+\)3.18 points per trade, 90 % interval \[\(+\)1.13, \(+\)4.95\], \(p=0.010\) (week-block bootstrap, recomputed here). From 2022 only it is \(+\)2.90 with interval \[\(+\)0.25, \(+\)5.04\], \(p=0.038\). Decision: No decision. The hypothesis must be tested forward or on a random coin list before any use.

#### Question and why now.

After the verdict “weakened” the OLD coins were at \(+\)3.23 % and the NEW coins at \(+\)0.06 %. The question was whether the gap is an artefact of period or of delisting, or whether it comes from how the earlier coin list was built.

#### Data and protocol.

Only `pit_universe_trades.csv` (columns asset, entry time, return, group, NEW flag). Difference of means OLD minus NEW per trade; weeks are resampled as in D01, 327 weeks, 20 000 draws, seed 20261226; \(p\) is the share of draws with a difference at or below zero. The research log gave \(+\)3.18 points, interval \[\(+\)1.15, \(+\)4.91\], \(p=0.008\) from a run with 2 000 draws; here the same design gives \(+\)3.18 and \[\(+\)1.13, \(+\)4.95\], \(p=0.010\). The difference in \(p\) is bootstrap noise (five other seeds give lower limits from \(+\)1.12 to \(+\)1.15, upper limits from \(+\)4.92 to \(+\)4.95, \(p\) at most 0.010).

#### Pre-registered criteria.

None. *Written after seeing the data: the result is a hypothesis.* The control by period (entries from 2022) was also added after the first number.

#### Results.

Table [58](#tab:d02) gives the numbers. OLD is far above NEW in the whole sample. Inside OLD, delisted coins (\(+\)3.44 %, 143 trades) are not worse than alive coins (\(+\)3.21 %); inside NEW, delisted coins are lower (\(-\)1.88 % against \(+\)0.35 %), without a test. NEW coins by year (Table [56](#tab:d01years)) are positive in some years and negative in 2 of 7, so no stable sign: no steady edge is visible on them.

<div id="tab:d02">

| Group                                                                             | Trades |      Mean |            90 % interval | \(p\) |
| :-------------------------------------------------------------------------------- | -----: | --------: | -----------------------: | ----: |
| <span id="tab:d02" label="tab:d02">\[tab:d02\]</span> OLD coins (earlier studies) |  1 485 | \(+\)3.23 |                          |       |
| NEW coins                                                                         |  1 017 | \(+\)0.06 |                          |       |
| OLD \(-\) NEW, all entries                                                        |        | \(+\)3.18 | \[\(+\)1.13, \(+\)4.95\] | 0.010 |
| OLD coins, entries from 2022                                                      |  1 094 | \(+\)2.11 |                          |       |
| NEW coins, entries from 2022                                                      |    726 | \(-\)0.79 |                          |       |
| OLD \(-\) NEW, entries from 2022                                                  |        | \(+\)2.90 | \[\(+\)0.25, \(+\)5.04\] | 0.038 |
| OLD, alive today                                                                  |  1 342 | \(+\)3.21 |                          |       |
| OLD, delisted or settling                                                         |    143 | \(+\)3.44 |                          |       |
| NEW, alive today                                                                  |    885 | \(+\)0.35 |                          |       |
| NEW, delisted or settling                                                         |    132 | \(-\)1.88 |                          |       |

OLD against NEW coins. Mean net per trade in percent; interval is the 90 % week-block bootstrap interval of the difference (points); \(p\) one-sided. Rows after the first block are controls added after the result.

</div>

#### Doubts and controls.

*Period.* The OLD coins have their best year in 2021 (mean \(+\)9.4 %); but the share of entries before 2022 is 26 % for OLD and 29 % for NEW, and the gap from 2022 on is still \(+\)2.90 points (OLD \(+\)2.11 % on 1 094 trades, NEW \(-\)0.79 % on 726). The lower limit of that control is only \(+\)0.25, so it is a weak control. *Delisting.* It does not explain the gap, because OLD coins that were delisted do as well as OLD coins alive. *Multiple tests.* This is one comparison chosen after the result, with several readings tried (period, alive or dead): the \(p\) values are not corrected for that and are descriptive.

#### What we got wrong.

Nothing found. The log gave \(p=0.008\) and this recomputation gives 0.010: the figure moved with the bootstrap draws.

#### Decision.

Kept as a hypothesis only. Reading, not proof: the edge sits on the coins chosen earlier (popular, still listed, picked with hindsight), and the choice of the coin list matters more than delisting. The mechanism (hindsight in the 50-coin list, or luck on 58 coins) is not tested here. Nothing is frozen.

#### Open.

How the earlier 50-coin list was built is recorded only as “50 coins without the 8 of the main study” in the log; its criterion is not documented here. A test would draw coin lists at random from the point-in-time universe and compare, or score the forward trades of the NEW coins. Wash trading in the volume of new listings could also inflate their rank: not tested.

## Volume-weighted portfolio on the point-in-time universe

**Verdict card.** Question: Does weighting the eligible coins by liquidity, as an index fund weights by market value, give a better portfolio Sharpe ratio than equal weights? Verdict: No gain (pre-registered verdict, test V1). Sharpe 1.25 for volume weights against 0.92 for equal weights; difference \(+\)0.33, 90 % interval \[\(-\)0.10, \(+\)0.73\]; the 5th percentile must be above zero and is \(-\)0.10. Test V2: volume carries no information on the trade return (rank correlation \(-\)0.031, permutation \(p=0.12\), threshold 5 %). Decision: Nothing frozen, no portfolio rule adopted. The higher Sharpe is not an information effect; why it is high from 2022 is not tested.

#### Question and why now.

The owner asked why not weight the coins as a capitalisation index fund does, which would also reduce survivorship bias: choose \(x\) coins and give each a weight that depends on its size. The fear was the opposite one: the portfolio of D01 is equal weight over up to 50 coins, and most of those coins are small altcoins on which the breakout does worse (D02).

#### Data and protocol.

Script `run_pit_volweight.py`, same trades and same point-in-time top 50 as D01, nothing refitted, fee 0.1 % per side. Market capitalisation by date is not in the data, so the weight proxy is the mean quote volume of the 180 bars before the month, the number that already ranks the coins. Three weightings: EW (equal weight; the part not invested is cash with return zero), VW (weight proportional to the volume among the eligible coins of the month, weights sum to one) and SQRT (proportional to the square root of the volume). The portfolio return of each 4-hour bar is the weighted sum of the coin returns in a trade; bars where the total weight is at most one half are dropped, which leaves 14 970 bars. Results are in `pit_volweight.json`; the portfolio returns are in `pit_volweight_series.csv` (Sharpe, 2022+ Sharpe and annual return were recomputed from it and agree with the json). Not modelled: market impact (it would favour VW, whose weight sits on the most liquid coins) and funding (study [4.4](#st:D04-funding) charges it on the trades and on the equal-weight portfolio only, not on VW).

The EW Sharpe is 0.92 here and 0.90 in D01 for the same equal-weight idea: the 0.02 difference comes from the dropped bars with total weight at most one half. The number of trades is 2 502 in D01 and 2 504 in test V2 because V2 keeps the two trades before the BTC gate warm-up.

#### Pre-registered criteria.

Written in the docstring of the script before the first run; as for D01, the script and its results were committed together (commit 15ed9e2), so the claim rests on the header and the log. Three weightings and no other variant. V1: Sharpe of VW minus Sharpe of EW, paired week-block bootstrap (2 000 resamples of whole weeks); verdict “helps” if the 5th percentile is above zero, “no gain” otherwise; the same test is reported for SQRT. V2: Spearman correlation over all trades between the net return and the log of the coin volume at the start of its month, permutation \(p\) below 5 % means that volume carries information; also the trade-level mean weighted by volume against the plain mean. Reported and not criteria: annual return, drawdown, 2022+ Sharpe, weight of the two largest coins, weight on coins that are dead today.

#### Results.

Table [59](#tab:d03sum) gives the three portfolios. VW has the highest Sharpe (1.25), the highest annual return (17.1 %) and the smallest drawdown (\(-\)20 %). V1: the difference to EW is \(+\)0.33 with 5th percentile \(-\)0.10, so the verdict is “no gain”. A recomputation here (20 000 draws, seed 20261226) gives \[\(-\)0.10, \(+\)0.75\], the same conclusion. SQRT minus EW is \(+\)0.20 with interval \[\(+\)0.02, \(+\)0.37\]: the 5th percentile is just above zero. It is a secondary weighting and two comparisons were made, so we do not count it as a gain. V2: rank correlation \(-\)0.031 on 2 504 trades, \(p=0.12\): volume does not predict the trade return. The trade-level mean is 1.74 % when weighted by volume against 1.94 % plain, difference interval \[\(-\)1.19, \(+\)0.74\] points.

<div id="tab:d03sum">

| Weighting                                                                        | Sharpe | Sharpe 2022+ | Annual return | Max drawdown | Two largest coins | Dead coins |
| :------------------------------------------------------------------------------- | -----: | -----------: | ------------: | -----------: | ----------------: | ---------: |
| <span id="tab:d03sum" label="tab:d03sum">\[tab:d03sum\]</span> Equal weight (EW) |   0.92 |         0.38 |        13.5 % |    \(-\)23 % |               5 % |     11.3 % |
| Volume weight (VW)                                                               |   1.25 |         1.17 |        17.1 % |    \(-\)20 % |              62 % |      3.7 % |
| Square-root volume (SQRT)                                                        |   1.12 |         0.74 |        15.5 % |    \(-\)23 % |              24 % |      8.4 % |

Portfolios of D03 (point-in-time top 50, 2020-02 to 2026-11-30). Sharpe ratios on 4-hour returns; weight of the two largest coins and weight on coins that are dead today are time averages.

</div>

<div id="tab:d03years">

|                                                                      Year |        EW |   VW |      SQRT |
| ------------------------------------------------------------------------: | --------: | ---: | --------: |
| <span id="tab:d03years" label="tab:d03years">\[tab:d03years\]</span> 2020 |      1.28 | 1.90 |      1.53 |
|                                                                      2021 |      2.57 | 1.03 |      2.24 |
|                                                                      2022 | \(-\)0.82 | 0.18 | \(-\)0.42 |
|                                                                      2023 |      1.27 | 1.84 |      1.51 |
|                                                                      2024 |      1.20 | 1.54 |      1.42 |
|                                                                      2025 |      0.26 | 1.32 |      0.85 |
|                                                                      2026 | \(-\)0.67 | 0.37 | \(-\)0.36 |

Sharpe ratio by calendar year of entry bar (4-hour returns, annualised).

</div>

#### Doubts and controls.

*Is the gain an information effect?* No: V2 is null and the volume-weighted trade mean is not higher than the plain mean. VW wins because it concentrates: on average 62 % of the weight is on the two largest coins against 5 % for EW (the log reads this as mostly BTC and ETH; not verified here). It is a different, less diversified portfolio, not a better selection. *Is it stable?* VW has the higher Sharpe in 6 of 7 years (Table [60](#tab:d03years)); the exception is 2021, the best year of EW. EW is negative in 2 years, VW in 0. From 2022 the Sharpe is 1.17 for VW, 0.74 for SQRT and 0.38 for EW. The reason is *not tested*; a hypothesis only: a lower weight on noisy small-coin trades. No extra variant was run. *Survivors.* VW puts 3.7 % of its weight on coins that are dead today, EW 11.3 %: weighting by volume reduces the exposure to delisted coins. *Volume is not capitalisation* and impact is not modelled; funding is not charged on VW (D04 does it for the trades and for EW only). The proxy and the missing impact both favour VW.

#### What we got wrong.

Nothing found. The only gap is the one explained above between the two equal-weight Sharpe ratios.

#### Decision.

Verdict “no gain”; nothing frozen, the five forward freezes are unchanged, no weighting is adopted. Files: `results/pit_volweight.json`, `results/pit_volweight_series.csv`.

#### Open.

Why the 2022+ Sharpe of VW is high; a real capitalisation weight (needs market value by date); the effect of market impact on VW; the volume-weighted test with funding (D04 charges funding on the trades and on the equal-weight portfolio only).

## Funding charged on the survivorship-free trades

**Verdict card.** Question: Does the perpetual funding rate, charged on every trade of the point-in-time universe of D01, remove the gain of the frozen breakout? Verdict: Holds (pre-registered verdict). Mean net return per trade after funding \(+\)1.95 % (before: \(+\)1.94 %); the 5th percentile of the week-block bootstrap is \(+\)0.69, above zero (F1 true). Mean funding paid \(-\)0.007 point, far below the 0.5 point of F2. This mean is dominated by 7 extreme trades: the median (\(+\)0.119 point) and the trimmed mean (\(+\)0.127 point) are the figures to use. Decision: Nothing frozen. Funding does not limit the rule on this universe. The weakening found in D01 (new coins about zero since 2022) is unchanged by funding.

#### Question and why now.

D01 and D03 left funding out. A long position in a perpetual contract pays the funding rate to the shorts at each settlement when the rate is positive, and receives it when the rate is negative. The owner asked for the funding study after D03. The question is only whether the gain of D01 survives this cost; no rule is changed.

#### Data and protocol.

Scripts `fetch_funding_pit.py` (download) and `run_pit_funding.py` (analysis), on the 2 502 trades of D01. Funding comes from the monthly archives of data.binance.vision, downloaded only for the (coin, month) pairs spanned by trades and not already in `data/perp4h`: 895 files asked, 886 downloaded, 7 absent (HTTP 404), 0 rate-limit errors (3 threads, pause 0.25 s; the script stops on HTTP 403, 418 or 429); these three counts are figures from the research log, no result file kept. 310 coins have funding data. 11 trades (0.4 %) have none; their funding is counted as zero. Convention, fixed in the script header: a long trade, from the open of its entry bar \(t_{in}\) to the open of its exit bar \(t_{out}\), pays rate \(\times\) notional at every settlement \(s\) with \(t_{in}<s\le t_{out}\) (positive rate: longs pay); the notional is constant (the entry price); net return = return \(-\) sum of the rates. The statistics of Table [61](#tab:d04dist) were recomputed here from `pit_funding_trades.csv` (trades with funding data, as in the script) and agree with `pit_funding.json`; so do the group means, the by-year means and the trimmed mean.

#### Pre-registered criteria.

Written in the header of `run_pit_funding.py` before the run; as in D01 the script and its results were committed together (commit 86689ab), so the claim rests on the header and the log, not on a commit date. F1: the mean net return of all trades after funding is above zero and its week-block bootstrap 5th percentile is above zero. F2: drag = mean funding paid per trade; material if above 0.5 point. Verdict: “holds” if F1 and F2 is not material, “weakened” if F1 and F2 is material, “fails” if F1 is false. Reported and not criteria: groups after funding, funding per trade (mean, median, 5th and 95th percentile), the same 24-bar funding on all eligible bars, by year, portfolio Sharpe with and without funding. *Added after seeing the heavy tail, not criteria:* the median and the trimmed mean (limits 1 % and 99 %), and the sensitivity with a notional that follows the price (funding of each bar scaled by the open of that bar over the entry open). The pre-registered verdict uses the constant-notional mean.

#### Results.

F1: the mean net return is \(+\)1.95 % per trade (\(+\)1.94 % before funding) with 5th percentile \(+\)0.69; it is true. A recomputation here with the same design but other random draws (20 000 draws, seed 20261226) gives \(+\)0.73: the same conclusion. F2: the mean funding is \(-\)0.007 point, so not material. The mean is negative, that is, longs received funding on average, but this is not what the typical trade does: 82 % of the trades pay funding and the median trade pays \(+\)0.119 point, about one 16th of the mean gain. The trimmed mean is \(+\)0.127 point; the same 24 bars of funding on all eligible bars (not only on trade bars) give \(+\)0.049 point. Verdict: “holds”.

<div id="tab:d04dist">

| Statistic                                                                                              |    Constant notional | Price-following notional |
| :----------------------------------------------------------------------------------------------------- | -------------------: | -----------------------: |
| <span id="tab:d04dist" label="tab:d04dist">\[tab:d04dist\]</span> Mean funding paid per trade (points) |           \(-\)0.007 |               \(-\)0.133 |
| Median                                                                                                 |           \(+\)0.119 |               \(+\)0.117 |
| 5th and 95th percentile                                                                                | \(-\)0.67, \(+\)1.17 |     \(-\)0.66, \(+\)1.23 |
| 1st and 99th percentile                                                                                | \(-\)7.49, \(+\)2.28 |     \(-\)7.78, \(+\)2.49 |
| Share of trades that pay funding                                                                       |                 82 % |                     82 % |
| Mean net return after funding (%)                                                                      |            \(+\)1.95 |                \(+\)2.08 |
| Week-block 5th percentile of the net mean (%)                                                          |            \(+\)0.69 |                \(+\)0.74 |

Funding paid per trade, in points (a positive number is a cost). Left: constant notional (pre-registered). Right: notional following the price (added after seeing the tail).

</div>

Table [62](#tab:d04groups) shows the groups. Funding changes the means little in the first five rows. The largest changes are for the entries from 2022 (last two rows), where funding was negative on average: \(+\)1.16 % after funding for all coins, \(-\)0.40 % for new coins. New coins stay at \(+\)0.17 % (5th percentile \(-\)1.67) and old coins at \(+\)3.17 %; dead coins at \(+\)0.81 % with 5th percentile \(-\)1.37, still below zero. Portfolio: the equal-weight Sharpe ratio is 0.90 before and 0.90 after funding (from 2022: 0.38 before, 0.49 after), annual return 13 % and maximum drawdown \(-\)18 % after funding (json values, not recomputed here).

<div id="tab:d04groups">

| Group                                                                       | Trades |    Before |     After | Funding paid | 5th pct after |
| :-------------------------------------------------------------------------- | -----: | --------: | --------: | -----------: | ------------: |
| <span id="tab:d04groups" label="tab:d04groups">\[tab:d04groups\]</span> ALL |  2 502 | \(+\)1.94 | \(+\)1.95 |   \(-\)0.007 |     \(+\)0.69 |
| ALIVE                                                                       |  2 227 | \(+\)2.07 | \(+\)2.09 |   \(-\)0.017 |     \(+\)0.74 |
| DEAD                                                                        |    275 | \(+\)0.89 | \(+\)0.81 |   \(+\)0.074 |     \(-\)1.37 |
| NEW coins                                                                   |  1 017 | \(+\)0.06 | \(+\)0.17 |   \(-\)0.108 |     \(-\)1.67 |
| OLD coins                                                                   |  1 485 | \(+\)3.23 | \(+\)3.17 |   \(+\)0.063 |     \(+\)2.00 |
| ALL 2022+                                                                   |  1 820 | \(+\)0.95 | \(+\)1.16 |   \(-\)0.208 |     \(-\)0.33 |
| NEW 2022+                                                                   |    726 | \(-\)0.79 | \(-\)0.40 |   \(-\)0.398 |     \(-\)2.73 |

Groups before and after funding (net return per trade, %; funding in points). The last column is the week-block 5th percentile of the mean after funding.

</div>

<div id="tab:d04years">

| Year                                                                      | Trades |    Before |     After | Funding paid | Funding without extremes |
| :------------------------------------------------------------------------ | -----: | --------: | --------: | -----------: | -----------------------: |
| <span id="tab:d04years" label="tab:d04years">\[tab:d04years\]</span> 2020 |    277 | \(+\)2.72 | \(+\)2.40 |   \(+\)0.315 |               \(+\)0.315 |
| 2021                                                                      |    405 | \(+\)5.88 | \(+\)5.20 |   \(+\)0.678 |               \(+\)0.678 |
| 2022                                                                      |    296 | \(-\)1.55 | \(-\)1.48 |   \(-\)0.065 |               \(-\)0.065 |
| 2023                                                                      |    521 | \(+\)1.94 | \(+\)2.06 |   \(-\)0.119 |               \(-\)0.078 |
| 2024                                                                      |    389 | \(+\)1.96 | \(+\)1.75 |   \(+\)0.210 |               \(+\)0.210 |
| 2025                                                                      |    302 | \(+\)2.87 | \(+\)3.40 |   \(-\)0.535 |               \(-\)0.258 |
| 2026                                                                      |    312 | \(-\)1.45 | \(-\)0.75 |   \(-\)0.699 |               \(-\)0.421 |

By calendar year of entry, before and after funding (%). The last column is the mean funding paid without the trades below \(-\)20 % (points).

</div>

#### Doubts and controls.

*The heavy tail.* In 7 trades the funding is below \(-\)20 % (from \(-\)41 % to \(-\)21 %): LAB, MYX, ENSO, AIA, PIPPIN, TRB, ORCA, on coins that crashed or were squeezed. The log names the first five (LAB, MYX, ENSO, AIA, PIPPIN); the trade file shows two more (TRB, ORCA). Of the 7, 6 are from 2025 or later. Together they lower the mean funding by \(-\)0.078 point; without them the mean is \(+\)0.071 point. With a constant notional these figures are wrong for such trades (the position value moves much more than the entry value), hence the median and trimmed mean. *Is the price-following sensitivity better?* It is a sensitivity added after seeing the tail, and it is itself driven by one trade: the 2025-09-07 trade on MYX had a return of \(+\)963 %, so its funding on a price-following notional is \(-\)393 % (\(-\)39 % with constant notional). Without it, the mean funding of the sensitivity is \(+\)0.025 point instead of \(-\)0.13. The same trade is the largest gross return of the file; the constant-notional net mean without it is \(+\)1.55 %. We did not study the effect of this trade on D01 itself. *Is the 2022+ improvement a gain?* The 2022+ Sharpe rises from 0.38 to 0.49 because funding was negative on average in 2025 and 2026 (\(-\)0.53 and \(-\)0.70 point; \(-\)0.26 and \(-\)0.42 without the extreme trades), so longs received it. This depends on the market regime of these two years; it is not an edge, and in 4 of 7 years the net mean is higher after funding than before. We do not count it as a gain. *Other limits.* Constant notional; 11 trades without funding data, counted as zero; for delisted coins the funding is available only up to the last archive month; settling coins are counted as dead (as in D01); volume is used only to rank the coins.

#### What we got wrong.

The first reading in the log, “longs receive on average”, is true of the mean only because of a few trades; the typical trade pays. We also listed five extreme trades from the log where the file shows 7. Neither point changes the verdict, because the median and the trimmed mean are also far below the 0.5 point of F2.

#### Decision.

Verdict “holds”; nothing frozen, the five forward freezes are unchanged. Funding is not what limits the rule on this universe. Files: `results/pit_funding.json`, `results/pit_funding_trades.csv`.

#### Open.

A notional that follows the marked value of the position bar by bar (the sensitivity is only an approximation); funding of delisted coins after the last archive month; funding charged on the volume-weighted portfolio of D03; whether the negative funding of 2025 and 2026 persists.

## Frozen breakout on Binance spot, 2018-01 to 2019-08

**Verdict card.** Question: Does the frozen breakout rule, applied unchanged to a period that no earlier test used (Binance spot, January 2018 to August 2019), show the same gain? Verdict: No information (pre-registered verdict “inconclusive”): 197 trades, fewer than the 200 required (criterion N). Mean net return \(+\)0.50 % per trade, 90 % interval \[\(-\)3.14, \(+\)3.71\]; it contains zero and also the perpetual mean of D01 (\(+\)1.94 %). Random entries: mean \(-\)0.51 %, \(p=0.12\) against the threshold 5 %. S1, S2 and S3 are all false. Decision: Nothing frozen. The threshold of 200 trades was not changed after the result. The sample cannot separate the rule from zero, and this is not evidence for or against an edge.

#### Question and why now.

All earlier tests start in 2019-09 or later and use perpetual contracts, and waiting for forward trades is slow. A period that was never used gives a test that needs no waiting. The period, 2018 and the first eight months of 2019, is mostly a falling market, which is a hard case for a long-only rule.

#### Data and protocol.

Scripts `fetch_spot_old.py` (download) and `run_spot_old.py` (analysis). Data: 4-hour bars of the USDT spot pairs of data.binance.vision. The manifest lists 502 monthly files up to 2019-08, on 66 symbols (4.5 MB; the file count agrees with the `zips` folder); 48 of them have more than 300 bars and are used. From the research log (no result file kept): 723 USDT pairs listed among 3 788 spot symbols, 0 rate-limit errors with 3 threads and a pause of 0.25 s, about 10 minutes for the listing and 3 for the download. The rule is the frozen breakout (`breakout_events`, unchanged), long only, fee 0.1 % per side, one position per coin. The universe is point in time as in D01 but smaller: on the first bar of each month, a coin is eligible if 180 bars before it contain at least 174 non-missing bars and it ranks in the top 20 by mean quote volume; months with fewer than 20 eligible coins use all of them. Measured: the number of eligible coins per month is 0 at the lowest, 18 in the median and 20 at the highest, and 5 in the first month (statistics recomputed here from the pickles; they agree with the json). Trades: 197 on 27 coins. Spot differs from the perpetuals: there is no funding, the volume is thinner, and the numbers are not strictly comparable.

#### Pre-registered criteria.

Written in the header of `run_spot_old.py` before any result; as in D01 the script and its results were committed together (commit 9603ea4), so the claim rests on the header and the log. N: at least 200 trades, otherwise the verdict is “inconclusive”. S1: mean net per trade above zero and week-block bootstrap 5th percentile above zero. S2: random-entry control (for each coin, the same number of trades drawn among its eligible bars, 24-bar hold, same fee, 2 000 draws pooled): observed mean above the 95th percentile, that is \(p\) below 5 %; it removes the drift of a falling market. S3: the frozen BTC gate, kept minus blocked, week-block 5th percentile above zero. Verdict: “confirmed” if S1 and S2, “weakened” if one of them, “not confirmed” otherwise, “inconclusive” if N fails. S3 is reported in all cases. Reported and not criteria: half-years, eligible coins per month, equal-weight portfolio against hold, share of the three busiest coins.

#### Results.

N fails: 197 trades, 3 short of 200. The mean is \(+\)0.50 % per trade (win rate 46 %), the interval \[\(-\)3.14, \(+\)3.71\] is wide; a recomputation here with 20 000 draws and seed 20261226 gives \[\(-\)3.05, \(+\)3.58\]. S1 is false because the 5th percentile is below zero. S2: random entries on the same coins and counts have mean \(-\)0.51 % and 95th percentile \(+\)0.92 %; the observed mean is \(+\)1.0 point above their mean but not above the 95th percentile (\(p=0.12\), threshold 5 %; own recomputation: mean \(-\)0.50 %, \(p=0.12\)). S3: trades kept by the BTC gate have mean \(+\)1.23 % (128 trades), blocked trades \(-\)0.86 % (69); the difference has 5th percentile \(-\)5.44 and 95th \(+\)10.30, \(p=0.32\) (recomputed: \(p=0.32\)). The direction is the same as in D01, but the sample does not separate it from zero. Portfolio (equal weight over the eligible coins, the part not invested earns zero): Sharpe 0.21, maximum drawdown \(-\)21 %, total \(+\)3.5 %, against \(-\)0.32, \(-\)91 % and \(-\)73 % for holding the eligible coins; recomputed here from the trades and bars, agreement with the json to \(10^{-9}\).

<div id="tab:d05periods">

| Period                                                                         | Trades | Coins |      Mean | Win rate |           5th percentile |
| :----------------------------------------------------------------------------- | -----: | ----: | --------: | -------: | -----------------------: |
| <span id="tab:d05periods" label="tab:d05periods">\[tab:d05periods\]</span> ALL |    197 |    27 | \(+\)0.50 |     46 % |                \(-\)3.14 |
| 2018 H1                                                                        |     22 |     6 | \(-\)0.41 |     36 % | not computed (22 trades) |
| 2018 H2                                                                        |     52 |    18 | \(-\)2.46 |     38 % |               \(-\)12.38 |
| 2019 Jan-Aug                                                                   |    123 |    26 | \(+\)1.91 |     50 % |                \(-\)2.37 |

Trades by period of entry (net return per trade in %; last column: week-block 5th percentile of the mean).

</div>

#### Doubts and controls.

*Is the sign stable?* No. The mean is \(-\)0.41 % in the first half of 2018 (22 trades on 6 coins), \(-\)2.46 % in the second half (52 trades, 5th percentile \(-\)12.4) and \(+\)1.91 % from January to August 2019 (123 trades, 5th percentile \(-\)2.4). The positive total is carried by 2019, which holds 62 % of the trades. We have no test that explains the change; it may be a market regime, and it may be noise. *Is the portfolio result evidence of an edge?* No. The portfolio is mostly in cash, so it loses less than the hold of falling coins (\(-\)73 %); the rule did not lose money while holding did, which is expected of a rule that is mostly out of the market. The random-entry control, which is the fair comparison, does not give \(p\) below the threshold. *Compared with the perpetuals.* The perpetual mean of D01 (\(+\)1.94 %) is inside the interval, so the result does not contradict it; neither does it support it. *Concentration.* The three busiest coins carry 22 % of the trades (ETH 16, BNB 15, LTC 13). *Survivors.* Only pairs that the archive keeps are available. Of the 48 pairs used, 2 end before 2019-08: BCC (last bar 2018-11-20), BCHSV (last bar 2019-04-22); why they end is not examined here. Whether coins that disappeared in 2018 are all present is unknown, so some survivorship bias may remain. *Spot is not perpetual.* No funding, different volume and different data source; D04 does not apply.

#### What we got wrong.

The log caveat reads “universe of 6 to 20 coins”. The measured number of eligible coins is 5 in the first month and 0 in month 2018-07: in the 180 bars before that month no coin has more than 171 non-missing bars, below the 174 required, so the month is empty and has no trade. This follows from the pre-registered rule applied to gaps in the archive and we found it after the run; the rule was not changed. It reduces the sample slightly and does not change the verdict, because N already fails.

#### Decision.

Verdict “inconclusive” (no information); nothing frozen, the five forward freezes are unchanged. Files: `results/spot_old.json`, `results/spot_old_trades.csv`; `data/spot_old` is not committed.

#### Open.

The bars of 2017-08 to 2017-12, which the archive holds but the criteria exclude (the test starts in 2018-01); a check of whether the coins missing from the archive were delisted in 2018; whether the change of sign between 2018 and 2019 has a cause. Study [4.6](#st:D08-old-venues) repeats the test on 2017 to 2019 data of three other exchanges and reaches 373 trades, above the minimum; its part for 2018 and 2019 is as inconclusive as this record.

## Frozen breakout on 2017-2019 data of Bitfinex, Coinbase and Bitstamp

**Verdict card.** Question: Does the frozen breakout rule, applied unchanged to 2017 to August 2019 data of three older exchanges (Bitfinex, Coinbase, Bitstamp), with enough trades to decide, show a gain that is not chance? Verdict: Confirmed by the pre-registered rule: 373 trades on 33 coins, mean net return \(+\)4.66 % per trade, 90 % interval \[\(+\)1.69, \(+\)7.60\]; random entries \(+\)0.93 %, \(p<0.001\) (S1 and S2 true). Gate S3 not confirmed. But the result is carried by 2017 (post hoc): 124 trades at \(+\)10.68 %, while 2018 and 2019 together give \(+\)1.66 %, interval \[\(-\)1.55, \(+\)4.31\], random \(p=0.10\), which is the same picture as D05. The median trade is \(+\)0.17 %. Decision: Nothing frozen, no rule changed. We read it as “confirmed in the 2017 bubble, inconclusive in the bear market of 2018 and 2019”; the pre-registered word stays “confirmed” and is not changed. The gain outside 2017 is not separated from zero.

#### Question and why now.

D05 tested the rule on Binance spot in 2018 and 2019 and reached only 197 trades, fewer than the 200 required, so its verdict was “inconclusive”. Older exchanges also hold prices of 2017, before the Binance archive starts. The question is whether the same rule, with more coins and a longer period, gives enough trades (at least 200) to decide. The idea was written down and committed before any data was downloaded.

#### Data and protocol.

Scripts `fetch_old_venues.py` (download) and `run_old_venues.py` (analysis). The venues are Bitfinex, Coinbase (called Pro or GDAX at the time) and Bitstamp, public candle services, 3 connections in total with pauses of 3.0 s, 0.35 s and 0.5 s; the script stops all venues at once on an HTTP 403, 418 or 429 answer; none occurred (0 such errors, from the log). Kraken (its service gives only the last 720 bars), Poloniex and smaller venues were excluded in advance. Pairs are quoted in dollars (no dollar-stablecoin pair existed then for these coins); pairs quoted in coins are excluded. The files were treated as untrusted data and read only as numbers.

Pair lists matter for survivorship. Coinbase lists delisted products too: 486 dollar products were probed and 14 had bars before September 2019. Bitfinex lists only its current pairs, but its service still returns candles of removed pairs, so the candidates are the current pairs plus a list of 2017 to 2019 tickers that was written from memory before the download: 195 candidates, 119 with bars (a ticker with no candle is simply absent). Bitstamp: 118 dollar pairs, 5 with bars. After the filter of at least 300 bars and the merge of two tickers of the same coin, this gives 125 series of 4-hour bars (109 Bitfinex, 11 Coinbase, 5 Bitstamp; counts of series with bars recomputed here from the raw files and the pickles, they agree with the log). Coinbase gives hourly candles, aggregated to 4-hour bars at 00:00 UTC; volume is in the base coin and the quote volume is volume times close. One known gap: the Bitfinex Bitcoin Cash pair returns no candle from 2017-08 to 2018-11, so that coin comes from Coinbase and Bitstamp in the period.

The rule is the frozen breakout, unchanged (`breakout_events`), long only, one position per coin, fee 0.1 % per side. The universe is point in time as in D05: on the first bar of each month, a series needs at least 174 non-missing bars among the 180 bars before it; each coin is counted once, on the venue where its mean quote volume is the largest that month; the coin is eligible if it is in the top 20 of all venues. The number of eligible coins per month is 5 at the lowest and 20 in the median. Trades are those entered from 2017-01-01 to 2019-08-31 on the chosen venue; Bitcoin for the gate comes from Bitstamp. The data folder `data/old_venues` is not committed.

#### Pre-registered criteria.

Written in the header of `run_old_venues.py` before any download (commit acf1ba7; the header is identical in the final file, which we verified). The download and the analysis code were committed in 25a8b28, before any result; the result and the post hoc script came together in 12095a8. This is the first record of this chapter where the claim rests on the commit order and not only on the log. The criteria are those of D05, with the same threshold. Primary set: the three venues only; Binance is not pooled into the verdict.

<div id="tab:d08crit">

| Id              | Rule written before the run                                    | Measured                                                                         | Result        |
| :-------------- | :------------------------------------------------------------- | :------------------------------------------------------------------------------- | :------------ |
| N enough        | at least 200 trades                                            | 373 trades                                                                       | true          |
| S1 survives     | mean \(>0\) and week-block 5th percentile \(>0\)               | \(+\)4.66 %, 5th pct \(+\)1.69                                                   | true          |
| S2 beats chance | mean above the 95th percentile of random entries (\(p<5\,\%\)) | random mean \(+\)0.93 %, 95th pct \(+\)2.35 %, \(p<0.001\)                       | true          |
| S3 gate         | BTC gate, kept \(-\) blocked, 5th percentile \(>0\)            | kept \(+\)5.54 % (266), blocked \(+\)2.46 % (107); 5th pct \(-\)1.96, \(p=0.17\) | not confirmed |
| Verdict         | N, S1, S2 true                                                 |                                                                                  | confirmed     |

Pre-registered criteria of D08 and their result (net of the fee of 0.1 % per side).

</div>

Reported and not criteria: half-years, 2017 alone, coins never on Binance, overlap with the Binance test, venue, cost of 0.1 % doubled, share of the busiest coins, portfolio against hold, and Binance pooled with these venues for information. The header also contains a caveat, written before the result: 2018 is a deep bear market (Bitcoin about 73 % down) and the Binance spot test lost 2.46 points per trade in 2018 second half, so a negative S1 alone would only say that a long-only rule loses in a bear market; S2 and S3 are the informative parts.

#### Results.

All criteria below come from `old_venues.json`; the trades were recomputed from `old_venues_trades.csv`. 373 trades on 33 coins, mean \(+\)4.66 % per trade (win rate 51 %), interval \[\(+\)1.69, \(+\)7.60\] (own recomputation with 20 000 draws: \[\(+\)1.73, \(+\)7.60\]). Random entries on the same coins and bars give \(+\)0.93 %, so the rule is \(+\)3.7 points above chance, and no draw reaches the observed mean (\(p<0.001\)). The gate does not separate the trades: kept \(+\)5.54 %, blocked \(+\)2.46 %, the difference is not significant. The equal-weight portfolio has a Sharpe ratio of 1.85 and a drawdown of \(-\)26 % (total \(+\)238 %); holding the eligible coins gives 1.47, \(-\)92 % and \(+\)1306 %, so the hold earned more in total, with a far deeper fall, because the 2017 bubble is inside it. The three busiest coins carry 23 % of the trades (LTC 31, ETH 30, BTC 25). Doubling the cost to 0.2 % per side gives \(+\)4.46 % (5th percentile \(+\)1.42). Pooling Binance spot with these venues, for information, gives 392 trades and \(+\)4.34 %, interval \[\(+\)1.34, \(+\)7.35\].

<div id="tab:d08subsets">

| Subset                                                                                     | Trades | Coins |       Mean | Win rate |      5th pct |     95th pct |
| :----------------------------------------------------------------------------------------- | -----: | ----: | ---------: | -------: | -----------: | -----------: |
| <span id="tab:d08subsets" label="tab:d08subsets">\[tab:d08subsets\]</span> 2017 first half |     47 |     8 | \(+\)13.28 |     57 % |    \(+\)1.22 |   \(+\)25.11 |
| 2017 second half                                                                           |     77 |    17 |  \(+\)9.09 |     52 % |    \(+\)2.40 |   \(+\)16.38 |
| 2018 first half                                                                            |     58 |    21 |  \(+\)0.01 |     41 % |    \(-\)7.13 |    \(+\)5.88 |
| 2018 second half                                                                           |     74 |    20 |  \(+\)0.36 |     43 % |    \(-\)6.02 |    \(+\)5.82 |
| 2019 January to August                                                                     |    117 |    24 |  \(+\)3.30 |     58 % |    \(-\)0.98 |    \(+\)6.39 |
| Coins and dates of the Binance spot test (D05)                                             |    190 |    17 |  \(+\)1.63 |     50 % |    \(-\)1.49 |    \(+\)4.22 |
| All other trades                                                                           |    183 |    29 |  \(+\)7.80 |     52 % |    \(+\)2.97 |   \(+\)12.29 |
| Coins with no Binance USDT pair before September 2019                                      |     68 |    16 |  \(+\)1.99 |     46 % |    \(-\)2.57 |    \(+\)6.24 |
| Bitfinex                                                                                   |    300 |    31 |  \(+\)3.27 |     51 % |    \(+\)0.38 |    \(+\)6.16 |
| Coinbase                                                                                   |     66 |     8 |  \(+\)6.87 |     50 % |    \(+\)1.70 |   \(+\)12.62 |
| Bitstamp                                                                                   |      7 |     2 | \(+\)43.15 |     71 % | not computed | not computed |

Trades by period of entry, by overlap with D05, by coin availability and by venue (net return per trade in %; last two columns: week-block 5th and 95th percentiles of the mean). All rows are reported, none is a criterion.

</div>

#### Post hoc: the result is carried by 2017.

Written after seeing the result and marked as such: script `run_old_venues_posthoc.py`, file `old_venues_posthoc.json`. It cuts the same trades into 2017 and 2018 to 2019 and repeats the S1 and S2 computations on each part; the pre-registered verdict is not changed. The half-years of Table [66](#tab:d08subsets) already showed the pattern: \(+\)13.3 % and \(+\)9.1 % in 2017, \(+\)0.0 % and \(+\)0.4 % in 2018, \(+\)3.3 % in 2019. In 2017 alone: 124 trades (33 % of the trades) on 17 coins, \(+\)10.68 %, interval \[\(+\)3.94, \(+\)17.10\], random entries \(+\)2.07 % with \(p<0.001\); these trades make 76 % of the sum of all returns. In 2018 and 2019 together: 249 trades on 30 coins, \(+\)1.66 %, interval \[\(-\)1.55, \(+\)4.31\], random entries \(+\)0.41 %, \(p=0.10\) (our recomputation of the random control with the code of the script: \(p=0.10\)). The interval contains zero and the random \(p\) is above the 5 % threshold. Kept and blocked trades are \(+\)0.92 % (146) and \(+\)2.71 % (103): the gate does not help here, and in 2017 it cannot be judged, since only 4 of the 124 trades were blocked. The median trade of the whole sample is \(+\)0.17 % and the mean without the five largest trades is \(+\)2.79 % (from \(+\)4.66 %); the five largest trades make 41 % of the sum of the returns.

<div id="tab:d08vs">

|                                                                           |       Binance spot (D05) | Bitfinex, Coinbase, Bitstamp |
| :------------------------------------------------------------------------ | -----------------------: | ---------------------------: |
| <span id="tab:d08vs" label="tab:d08vs">\[tab:d08vs\]</span> Trades, coins |                  197, 27 |                      249, 30 |
| Mean net per trade (%)                                                    |                \(+\)0.50 |                    \(+\)1.66 |
| Interval, 5th to 95th percentile                                          | \[\(-\)3.14, \(+\)3.71\] |     \[\(-\)1.55, \(+\)4.31\] |
| Random entries: mean (%), \(p\)                                           |          \(-\)0.51, 0.12 |              \(+\)0.41, 0.10 |
| BTC gate: kept (%) / blocked (%)                                          |    \(+\)1.23 / \(-\)0.86 |        \(+\)0.92 / \(+\)2.71 |

D05 (Binance spot) and this record on the same years, 2018-01 to 2019-08 (mean in %). The right column is the post hoc part.

</div>

![Top: mean net return per trade by half-year of entry, with the 90 % week-block interval (the number of trades is written next to each point). Bottom: cumulative sum of the net returns of the trades, in points, by entry date, for all trades and without the five largest. The dotted line is 2018-01-01. No dual axis; the two panels have different quantities.](fig_d08)

#### Doubts and controls.

*Is the verdict “confirmed” a finding about the rule?* Only about 2017. The 124 trades of 2017 give \(+\)10.68 %, and the bottom panel of Figure [7](#fig:d08) shows that the cumulative sum rises mostly before 2018 (sum \(+\)1324 points in 2017, \(+\)414 points in 2018 and 2019, \(+\)1737 in total). The bubble of 2017 is a known, non-repeating event; we cannot say that the rule would earn that in another market. In 2018 and 2019 the mean is positive and above random entries, but the interval contains zero and the random control gives \(p=0.10\). *Is it independent of D05?* No. 51 % of the trades (190 on 17 coins) are on coins and dates that D05 also covers; on these the mean is \(+\)1.63 %, interval \[\(-\)1.49, \(+\)4.22\], the same as D05 (\(+\)0.50 %). The other 183 trades give \(+\)7.80 %, interval low end \(+\)2.97, but they are mostly 2017 trades. Coins with no Binance USDT pair before September 2019 (68 trades on 16 coins) give \(+\)1.99 %, interval \[\(-\)2.57, \(+\)6.24\]: not different from zero. So the 2018 to 2019 evidence of the two records is one body of evidence seen on two sets of prices, not two. *Extreme trades.* Table [68](#tab:d08top) lists the five largest. The return of each was recomputed from the stored bar prices and agrees with the file to \(10^{-9}\). The log records that these moves were compared with the known market moves of the time (Ripple in May 2017, Litecoin in December 2017, Zcash in May 2017) and that no data error was found; we did not repeat that check here. The worst trade is \(-\)54 %. A 4-day return of more than 100 % on a long position is real in the data but is not a return that an investor would easily collect (see the next point). *Thin, early markets.* The mean quote volume of the 12 bars before entry is, in the median over trades, 1 089 thousand dollars per 4-hour bar, and 83 thousand at the 10th percentile; the last column of Table [68](#tab:d08top) gives the same volume for the five largest trades, in millions of dollars. Wash trading and wide spreads in 2017 are not modelled; the fee is 0.1 % per side, and \(+\)4.46 % at twice that cost, which is a small change compared with the spread of a thin pair. The result must not be read as an amount one could invest. *Survivorship.* The Bitfinex list of candidates was written from memory; a ticker that was missed is absent, and so is a coin that these three services do not list at all. Coinbase is the cleaner source (delisted products are listed). The direction of a missing coin is unknown, but the coins that rose most in 2017 are more likely to be remembered, which may push the result up (a guess, not measured). *One venue per coin.* Each coin is read on one venue per month, and a price or volume error of that venue enters the result without a second source. Bitstamp gives only 7 trades (6 on XRP, 1 on BCH) with a mean of \(+\)43.1 %, and \(+\)6.0 % after removing the two largest; it is not a result. By venue, Bitfinex gives \(+\)3.3 % (300 trades) and Coinbase \(+\)6.9 % (66 trades). *The gate.* S3 fails and the blocked trades are not worse than the kept ones in 2018 to 2019. This differs from D01, where the gate was confirmed, and gives no new reason to change it.

<div id="tab:d08top">

| Entry (UTC)                                                                     | Series           | Entry price | Exit price |   Return | Volume |
| :------------------------------------------------------------------------------ | :--------------- | ----------: | ---------: | -------: | -----: |
| <span id="tab:d08top" label="tab:d08top">\[tab:d08top\]</span> 2017-05-04 12:00 | XRP on Bitstamp  |     0.07087 |        0.2 | \(+\)182 |   0.33 |
| 2017-12-08 20:00                                                                | LTC on Coinbase  |       128.7 |      350.5 | \(+\)172 |  32.93 |
| 2017-12-12 20:00                                                                | XRP on Bitfinex  |      0.3023 |      0.724 | \(+\)139 |   4.34 |
| 2017-05-19 08:00                                                                | ZEC on Bitfinex  |         105 |        238 | \(+\)126 |   0.06 |
| 2017-12-13 00:00                                                                | QTUM on Bitfinex |       14.53 |      28.19 |  \(+\)94 |   0.64 |

The five largest trades by net return (in %). Prices in dollars at the open of the entry bar and of the exit bar, four days later; last column: mean quote volume of the 12 bars before entry, in millions of dollars per bar.

</div>

#### What we got wrong.

Nothing in the numbers. One point of wording: the first text of the log says “confirmed”, and a reader who stops there would take it for a finding about the rule in general; the post hoc cut shows it is a finding about 2017. The pre-registered word is kept. The Bitfinex candidate list was incomplete by construction (written from memory); that was said before the download, and is not a mistake of the run.

#### Decision.

Verdict “confirmed” (pre-registered), read as confirmed in 2017 and inconclusive in 2018 to 2019. Nothing frozen, the six forward freezes are unchanged, no rule or threshold changed. It adds no reason to trust the rule in a market that does not look like 2017. Files: `results/old_venues.json`, `results/old_venues_trades.csv`, `results/old_venues_posthoc.json`; figure `fig_d08.pdf`.

#### Open.

A source of 2017 to 2019 prices on a second venue for the same coins (to test a venue error); a list of the Bitfinex tickers of the time that does not come from memory; trading costs measured from order books of that period, if any exist; whether a rule with a minimum liquidity level in 2017 keeps any gain.

## Power of the frozen forward tests

**Verdict card.** Question: If the frozen breakout has a true mean edge of \(D\) points per trade, what is the probability that its forward test accepts it at the pre-registered sample size, and what is the smallest \(D\) detected with probability 0.8? Verdict: No information in the usual sense: this is a measurement, not a pass or fail test (pre-registered decisions P1 to P4). At \(n=200\) trades the probability of ACCEPT is 0.036 for a zero edge, 0.076 for one point and 0.144 for the historical \(+\)1.94 points. The smallest edge detected with probability 0.8 is above 5 points at \(n=100\) and \(n=200\), 4.4 points at \(n=400\) and 3.2 points at \(n=800\). P2 false, P3 true, P4 triggered but not applicable. The power is an upper bound. Decision: Nothing frozen, no rule changed. From now on every report of the `frozen_pit` verdict at \(n=200\) states that a non-accept does not exclude an edge of one point per trade (P3). No second-look file is written (P4).

#### Question and why now.

The forward tests of D06 have fixed sizes: 100 trades for the 8-coin breakout (`frozen_breakout.py`) and 200 trades for the point-in-time top 50 (`frozen_pit.py`). The 8-coin test makes about 5 trades a month and the top 50 about 31.4. Before waiting for these samples, we ask what they can detect. A verdict “inconclusive” or “reject” means little if the test would reject a real edge most of the time. The study was written down and committed before any computation; it changes nothing that is frozen.

#### Data and protocol.

Script `run_forward_power.py`; result file `forward_power.json`. It reads the 2 502 survivorship-free trades of D01 (`pit_universe_trades.csv`) and keeps only their dispersion and their clustering by week; their mean is removed, so the true edge is set by hand. Steps, all fixed in the header: (1) centre the returns and add an effect \(D\) to every trade; (2) draw whole calendar weeks of trades with replacement until \(n\) trades are reached, the last week being cut, which keeps the clustering of trades in the same week; (3) apply the bootstrap part of the frozen ACCEPT rule: the sample mean is above zero and the week-block bootstrap 5th percentile of the mean (500 draws) is above zero; REJECT means a mean of zero or less; (4) grid \(n\in\{100,200,400,800\}\) and \(D\in\{0,0.25,0.5,1,1.5,2,3\}\) points, 1 000 samples per cell, seed 20261225; (5) MDE80 is the smallest \(D\) of a finer grid (step 0.1 point, from 0 to 5) with probability of ACCEPT of at least 0.8. Adding \(D\) to every trade shifts the sample mean and every bootstrap mean by exactly \(D\), so one set of samples per \(n\) gives all values of \(D\) with common random numbers. The source has 327 weeks and a trade standard deviation of 26.9 points (heavy tails).

#### Pre-registered decisions.

Written in the header of `run_forward_power.py` (commit 3efd3d4, before any computation; the header is identical in the final file, which we verified); the analysis code was committed in d976c45 and the result in 064f8f8, before this record.

<div id="tab:d09crit">

| Id | Rule written before the run                                                                       | Measured                                                                      | Outcome                   |
| :- | :------------------------------------------------------------------------------------------------ | :---------------------------------------------------------------------------- | :------------------------ |
| P1 | report: tables of ACCEPT and REJECT, MDE80, months needed                                         | Tables [70](#tab:d09power) and [72](#tab:d09mde)                              | done                      |
| P2 | ACCEPT at \(D=0\), \(n=200\) above 0.10: the bootstrap rule is too lenient                        | 0.036                                                                         | false                     |
| P3 | ACCEPT at \(D=1\), \(n=200\) below 0.8: every report must state the MDE                           | 0.076                                                                         | true                      |
| P4 | MDE80 at \(n=200\) above one point: write a second-look file before the sample reaches 100 trades | MDE80 above 5; no \(n\) of the grid gives 0.8 at \(D=1\) (0.136 at \(n=800\)) | triggered, not applicable |

Pre-registered decisions of D09 and their outcome.

</div>

#### Results.

Table [70](#tab:d09power) gives the probabilities of ACCEPT and REJECT. With no edge the false ACCEPT rate is 0.025 to 0.027 in the four sizes, below the 5 % level: the bootstrap rule is not lenient (P2 false). The REJECT rate at \(D=0\) is about one half (0.55 at \(n=200\)), as expected for a mean centred on zero, so a reject says almost nothing either. At the historical edge of \(+\)1.94 points the probability of ACCEPT is 0.091 at \(n=100\) (the 8-coin test), 0.144 at \(n=200\), 0.224 at \(n=400\) and 0.431 at \(n=800\). For the earlier coin list (3.2 points) it is 0.310 at \(n=200\) and 0.804 at \(n=800\); for the other exchanges of D08 (\(+\)1.66 points) 0.117 at \(n=200\).

<div id="tab:d09power">

| \(D\)                                                                     | Accept 100 | Accept 200 | Accept 400 | Accept 800 | Reject 100 | Reject 200 | Reject 400 | Reject 800 |
| :------------------------------------------------------------------------ | ---------: | ---------: | ---------: | ---------: | ---------: | ---------: | ---------: | ---------: |
| <span id="tab:d09power" label="tab:d09power">\[tab:d09power\]</span> 0.00 |      0.025 |      0.036 |      0.027 |      0.032 |      0.541 |      0.551 |      0.532 |      0.508 |
| 0.25                                                                      |      0.027 |      0.046 |      0.034 |      0.043 |      0.513 |      0.501 |      0.477 |      0.450 |
| 0.50                                                                      |      0.034 |      0.052 |      0.049 |      0.063 |      0.489 |      0.452 |      0.430 |      0.376 |
| 1.00                                                                      |      0.048 |      0.076 |      0.089 |      0.136 |      0.429 |      0.379 |      0.322 |      0.256 |
| 1.50                                                                      |      0.070 |      0.112 |      0.147 |      0.276 |      0.371 |      0.306 |      0.218 |      0.140 |
| 2.00                                                                      |      0.092 |      0.151 |      0.238 |      0.445 |      0.310 |      0.232 |      0.149 |      0.066 |
| 3.00                                                                      |      0.169 |      0.278 |      0.476 |      0.749 |      0.210 |      0.120 |      0.052 |      0.004 |

Probability of ACCEPT and of REJECT by true edge \(D\) (points per trade, rows) and by sample size \(n\) (columns), from 1 000 simulated samples per cell. The random-entry condition of the frozen rule is not simulated.

</div>

<div id="tab:d09ref">

| Reference effect                                                               | \(D\) (points) | \(n=100\) | \(n=200\) | \(n=400\) | \(n=800\) |
| :----------------------------------------------------------------------------- | -------------: | --------: | --------: | --------: | --------: |
| <span id="tab:d09ref" label="tab:d09ref">\[tab:d09ref\]</span> NEW coins (D01) |      \(+\)0.06 |     0.026 |     0.037 |     0.028 |     0.034 |
| Binance spot 2018-2019 (D05)                                                   |      \(+\)0.50 |     0.034 |     0.052 |     0.049 |     0.063 |
| Other exchanges 2018-2019 (D08)                                                |      \(+\)1.66 |     0.078 |     0.117 |     0.175 |     0.323 |
| All point-in-time coins (D01)                                                  |      \(+\)1.94 |     0.091 |     0.144 |     0.224 |     0.431 |
| Earlier coin list, OLD (D02)                                                   |      \(+\)3.20 |     0.194 |     0.310 |     0.522 |     0.804 |

Power at the reference effects of earlier result files (probability of ACCEPT by \(n\)). The effects are the rounded values written in the header.

</div>

Table [72](#tab:d09mde) gives the standard deviation of the sample mean and the smallest edge detected with probability 0.8. No edge up to 5 points is detected at \(n=100\) or \(n=200\); the MDE80 is 4.4 points at \(n=400\) and 3.2 points at \(n=800\), that is, about twice the historical mean of \(+\)1.94 points. At the measured rates the sample of 200 trades of the top 50 needs 6.4 months and the sample of \(800\) trades 25.4 months; the 8-coin test needs 20 months for its 100 trades and 40 months for 200 trades (3.3 years).

<div id="tab:d09mde">

| \(n\)                                                              | Sd of mean (simulated) | Sd of mean (history, post hoc) | MDE80 (simulated) | MDE80 (normal approx., post hoc) | Months, top 50 | Months, 8 coins |
| :----------------------------------------------------------------- | ---------------------: | -----------------------------: | ----------------: | -------------------------------: | -------------: | --------------: |
| <span id="tab:d09mde" label="tab:d09mde">\[tab:d09mde\]</span> 100 |                   3.77 |                           3.87 |           above 5 |                              9.4 |            3.2 |              20 |
| 200                                                                |                   2.69 |                           2.73 |           above 5 |                              6.7 |            6.4 |              40 |
| 400                                                                |                   1.87 |                           1.93 |               4.4 |                              4.7 |           12.7 |              80 |
| 800                                                                |                   1.34 |                           1.37 |               3.2 |                              3.3 |           25.4 |             160 |

Standard deviation of the sample mean (simulated, and scaled from the history), MDE80 (simulated, and normal approximation), and months needed at the measured rates (top 50 about 31.4 trades a month, 8 coins 5). The two columns marked post hoc were computed after the result.

</div>

![Probability of ACCEPT of the frozen bootstrap rule against the true mean edge \(D\), one line per sample size \(n\) (points are the grid of the header). The dashed line is the level 0.8. Dotted vertical lines: reference effects of earlier studies (NEW coins, Binance spot 2018 to 2019, other exchanges 2018 to 2019, all point-in-time coins, earlier coin list). The random-entry condition is not simulated, so the curves are upper bounds.](fig_d09)

#### Post hoc: checks and extrapolation.

Written after seeing the result and marked as such; none of it changes a decision. *Consistency with the history.* The week-block interval of the 2 502 trades in `pit_universe.json` (5th to 95th percentile) gives a standard error of the mean of 0.77 points (width divided by twice the normal quantile 1.645). Scaled by \(\sqrt{n}\) this is 2.73 at \(n=200\) against 2.69 simulated, and 1.37 at \(n=800\) against 1.34. The log gives 0.78 and 2.75 with rounded interval ends; our recomputation with the exact ends gives the values above. The two sources agree within a few percent. *Normal approximation.* If the mean is normal and the bootstrap 5th percentile is the mean minus 1.645 standard errors, ACCEPT with probability 0.8 needs \(D\) of 2.49 standard errors. This gives 3.3 points at \(n=800\) against 3.2 simulated, and 4.7 at \(n=400\) against 4.4; the approximation is a little larger and gives 6.7 at \(n=200\), which agrees with “above 5”. *Extension (P4).* The same scaling gives the size at which \(D=1\) is detected with probability 0.8: the standard error must fall to 0.40 points. This is about 8 900 trades, that is, about 284 months or 24 years at the rate of the top 50. This is an **estimate** by \(\sqrt{n}\) scaling of the standard error, not a simulation. Either way it is far beyond the grid, so P4 cannot be applied as written.

#### Doubts and controls.

*Is the power real?* It is an upper bound. The frozen ACCEPT rule also needs the random-entry control (\(p\) below 5 %), which needs prices and is not simulated; an edge detected by the bootstrap part can still fail that condition. *Is the distribution the right one?* The dispersion and the weekly clustering come from the point-in-time top 50 (2020-02 to 2026-11). The 8-coin test (100 trades) was not simulated on its own coins; its column uses the same distribution, so it is an approximation. Other markets may differ (the forward period is one market state). *Common random numbers.* The same samples serve every \(D\), which is exact because \(D\) shifts every mean by the same amount; the differences between columns of Table [70](#tab:d09power) are therefore smoother than independent simulations would give. *Does a non-accept mean no edge?* No. At \(n=200\) the test accepts the historical edge with probability 0.144. A non-accept is the expected outcome even if the edge of D01 is real. An ACCEPT, in contrast, would be strong evidence, since the false ACCEPT rate is 0.036. *Which verdict word fits this record?* We use “no information” in the verdict table because this is a measurement with no pass level, as in D07; the decisions P1 to P4 are the pre-registered part.

#### What we got wrong.

Nothing in the numbers. The decision P4 was written as if a larger \(n\) of the grid would reach the target, which was not checked before the result; it does not. The text of the log gives 0.78 for the standard error of the history, we get 0.77; this is a rounding difference.

#### Decision.

Pre-registered outcome: P2 false, P3 true, P4 triggered but not applicable. Nothing frozen, the six forward freezes and their rules are unchanged. Every report of the `frozen_pit` verdict at \(n=200\) must say that a non-accept does not exclude an edge of one point per trade, and give the MDE80 (above 5 points). No file `frozen_pit_extension.py` is written, because a second look that cannot reach its aim would only add a test. Files: `results/forward_power.json`; figure `fig_d09.pdf`.

#### Open.

Power including the random-entry condition (needs a simulation of bars, not only of trade returns); the 8-coin test simulated on its own coins; a forward measure that does not wait for 8 900 trades, such as the portfolio return or a pooled test with the history, each of which would need its own pre-registration.

## Mirror short rule (breakdown) on the point-in-time perpetuals

**Verdict card.** Question: Does the exact mirror of the frozen breakout rule (short after a volume-confirmed fall), run unchanged on the point-in-time Binance perpetuals with real funding, earn a net gain per trade that is not chance? Verdict: Not confirmed by the pre-registered rule (S1, S2 and S3 false): 2 262 trades on 295 coins, mean net return \(-\)0.84 % per trade after funding, 90 % interval \[\(-\)2.49, \(+\)0.69\]. Random short entries give \(-\)0.33 % and the rule is below them (\(p=0.915\)). NEW coins: \(-\)0.52 %. Funding is a cost for the short (\(-\)0.15 points per trade). Only 2022 and 2026 are positive. Portfolio Sharpe ratio: short \(-\)0.05, long 0.90, long plus short 0.41. Decision: Idea closed, nothing frozen, no forward test, no rule changed. The short side does not add to the long rule on these trades.

#### Question and why now.

The long rule gives no trade in falling markets: none from 2026-10-25 to 2026-12-14, while coins fell by 37 % to 46 %. A short mirror would trade in such markets. Earlier long and short tests of the project were worse than long only, but they used trend signals, not volume-spike breakdowns, so the question was open (`ideas/04_short_breakdown.md`); the prior was low. The study was written down and committed before any computation or download.

#### Data and protocol.

Scripts `run_short_breakdown.py` (stages `pairs` and `analyze`) and `fetch_funding_short.py` (download of funding). The rule is the mirror of the frozen rule with no new parameter: the signal at the open of bar \(t\) is the first crossing of the normalised 12-bar return \(z_b\) below \(-2.0\), with a volume above 1.5 times the mean of the 50 previous bars; the short is opened at the open of bar \(t\) and covered 24 bars later; one position per coin; fee 0.1 % per side. The universe is that of D01 (point-in-time top 50 by quote volume, delisted coins included, 2020-02 to 2026-11), imported unchanged. Funding uses the convention of D04 with the sign reversed: the short receives the rate times the notional at each settlement during the trade (a positive rate means that longs pay shorts), with constant notional. The existing funding files of D04 cover only the months of the long trades, so the script `fetch_funding_short.py` downloads the missing coin-months from the same source with the same politeness (3 connections, pause of 0.25 s, stop on HTTP 403, 418 or 429). Stage `pairs` wrote only the coin and bar positions of the trades, with no return computed, before the download. Result: 526 files asked, 517 received, 7 absent (HTTP 404) and 2 lost to network errors; no stop answer occurred. The counts come from the log, since no download log is kept; the 291 new files `fundshort-*.pkl` are counted here. The funding files of D04 were not changed. For 20 trades funding is missing and counts as zero. The files were treated as untrusted data and read only as numbers.

#### Pre-registered criteria.

Written in the header of `run_short_breakdown.py` before any computation (commit 3efd3d4; the header is identical in the final file, which we verified). The analysis code and the funding downloader were committed in 229990f, the result in ba41ead.

<div id="tab:d10crit">

| Id             | Rule written before the run                                                      | Measured                                                   | Result        |
| :------------- | :------------------------------------------------------------------------------- | :--------------------------------------------------------- | :------------ |
| S1 survives    | mean after funding \(>0\), week-block 5th percentile \(>0\), at least 500 trades | 2 262 trades, mean \(-\)0.84 %, 5th pct \(-\)2.49          | false         |
| S2 timing      | random short entries, observed mean above the 95th percentile (\(p<5\,\%\))      | random mean \(-\)0.33 %, 95th pct \(+\)0.20 %, \(p=0.915\) | false         |
| S3 independent | NEW coins only: mean \(>0\) and 5th percentile \(>0\)                            | \(-\)0.52 % (956 trades), 5th pct \(-\)2.59                | false         |
| Verdict        | confirmed if S1, S2, S3; weakened if S1, S2                                      |                                                            | not confirmed |

Pre-registered criteria of D10 and their result (net of the fee of 0.1 % per side and of funding).

</div>

Reported and not criteria: result before funding, funding per trade, by year, entries from 2022, coin groups, Bitcoin above or below its 50-day average, cost doubled to 0.2 % per side, weekly correlation with the long trades, portfolio Sharpe ratios. One run: no variant of \(k\), threshold, spike or holding period.

#### Results.

All criteria below come from `short_breakdown.json`; the trades were recomputed from `short_breakdown_trades.csv`. 2 262 trades on 295 coins, mean \(-\)0.84 % per trade after funding (win rate 47 %), interval \[\(-\)2.49, \(+\)0.69\] (own recomputation with 20 000 draws: \[\(-\)2.46, \(+\)0.76\]). Before funding the mean is \(-\)0.70 %, interval \[\(-\)2.36, \(+\)0.91\]. S1 is false because the mean is negative. Random short entries on the same coins and counts give \(-\)0.33 %; the rule is 0.51 points *below* chance, and 91.5 % of the random draws are at least as good as the observed mean (\(p=0.915\)), so S2 is false: after a volume-confirmed fall the price did not continue lower more often than after a random bar. NEW coins give \(-\)0.52 % (956 trades on 239 coins), interval \[\(-\)2.59, \(+\)1.53\], and OLD coins \(-\)1.08 % (1306 trades on 56 coins); S3 is false. Coins still listed give \(-\)0.84 % and delisted coins \(-\)0.86 % (230 trades): a delisting does not help the short here.

Funding is a cost for the short: the mean is \(-\)0.15 points per trade, so the return falls from \(-\)0.70 % to \(-\)0.84 %. Most trades receive funding (58 %), but the mean is negative, and the yearly means in Table [76](#tab:d10year) are the most negative in 2022 and 2026 (\(-\)0.32 and \(-\)0.41), the two years in which the short earns. For the long rule on the same universe the effect of funding is \(+\)0.007 point per trade (D04), which is small.

<div id="tab:d10cmp">

|                                                                               |                Long rule |               Short rule |
| :---------------------------------------------------------------------------- | -----------------------: | -----------------------: |
| <span id="tab:d10cmp" label="tab:d10cmp">\[tab:d10cmp\]</span> Trades (coins) |              2 502 (312) |              2 262 (295) |
| Mean before funding (%)                                                       |                \(+\)1.94 |                \(-\)0.70 |
| Funding effect per trade (points)                                             |               \(+\)0.007 |               \(-\)0.145 |
| Mean after funding (%)                                                        |                \(+\)1.95 |                \(-\)0.84 |
| Interval, 5th to 95th percentile                                              | \[\(+\)0.69, \(+\)3.26\] | \[\(-\)2.49, \(+\)0.69\] |
| Win rate                                                                      |                     48 % |                     47 % |
| NEW coins, after funding (%)                                                  |                \(+\)0.17 |                \(-\)0.52 |
| Random entries, \(p\)                                                         |             not computed |                    0.915 |
| Portfolio Sharpe ratio                                                        |                     0.90 |                \(-\)0.05 |

Long frozen rule and short mirror rule on the same point-in-time universe, after funding (D01 and D04 for the long rule). The long rule has no random-entry control on this universe in the result files.

</div>

<div id="tab:d10sub">

| Subset                                                                                   | Trades | Coins |      Mean | Win rate |   5th pct |  95th pct |
| :--------------------------------------------------------------------------------------- | -----: | ----: | --------: | -------: | --------: | --------: |
| <span id="tab:d10sub" label="tab:d10sub">\[tab:d10sub\]</span> All trades, after funding |   2262 |   295 | \(-\)0.84 |     47 % | \(-\)2.49 | \(+\)0.69 |
| All trades, before funding                                                               |   2262 |   295 | \(-\)0.70 |     47 % | \(-\)2.36 | \(+\)0.91 |
| NEW coins (never used before)                                                            |    956 |   239 | \(-\)0.52 |     49 % | \(-\)2.59 | \(+\)1.53 |
| OLD coins                                                                                |   1306 |    56 | \(-\)1.08 |     45 % | \(-\)2.56 | \(+\)0.37 |
| Coins still listed                                                                       |   2032 |   241 | \(-\)0.84 |     47 % | \(-\)2.42 | \(+\)0.68 |
| Delisted coins                                                                           |    230 |    54 | \(-\)0.86 |     47 % | \(-\)3.36 | \(+\)1.81 |
| Entries from 2022-01                                                                     |   1793 |   282 | \(-\)0.10 |     49 % | \(-\)1.79 | \(+\)1.46 |
| BTC above its 50-day average                                                             |    737 |   213 | \(-\)2.06 |     45 % | \(-\)3.90 | \(-\)0.13 |
| BTC below its 50-day average                                                             |   1522 |   241 | \(-\)0.26 |     48 % | \(-\)2.49 | \(+\)1.83 |
| Cost of 0.2 % per side, after funding                                                    |   2262 |   295 | \(-\)1.04 |     46 % | \(-\)2.58 | \(+\)0.59 |

Short trades by group, by Bitcoin gate and at doubled cost (net return per trade after funding in %; last two columns: week-block 5th and 95th percentiles of the mean). All rows are reported, none is a criterion except the first (S1) and NEW coins (S3).

</div>

#### Reported, not criteria.

*Years.* Table [76](#tab:d10year) gives the mean by year. Only 2022 (\(+\)4.27 %) and 2026 (\(+\)2.33 %) are positive; the five other years give \(-\)2.05 %, \(-\)4.44 %, \(-\)2.28 %, \(-\)2.43 % and \(-\)2.33 %. In 2022 and 2026 the long rule loses (\(-\)1.48 % and \(-\)0.75 %); in the other years it gains. The short does earn when the long loses, but not enough to help over all years, and entries from 2022 give \(-\)0.10 %, interval \[\(-\)1.79, \(+\)1.46\]. *Bitcoin gate.* With Bitcoin below its 50-day average the short gives \(-\)0.26 % (1522 trades) and above it \(-\)2.06 % (737); the difference below minus above is \(+\)1.79, interval \[\(-\)1.12, \(+\)4.63\], \(p=0.16\): not separated from zero. *Cost.* At 0.2 % per side the mean is \(-\)1.04 % (5th percentile \(-\)2.58). *Correlation.* The weekly sums of the short and of the long trades have a correlation of \(-\)0.08. *Portfolio.* The equal-weight portfolio of the short trades has a Sharpe ratio of \(-\)0.05 and a maximum drawdown of \(-\)58 %; the long portfolio has 0.90 and the long plus short portfolio 0.41. The short side halves the Sharpe ratio of the long rule instead of diversifying it, although the correlation is near zero. The sum of the short trade returns is \(-\)1905 points after funding (\(-\)1575 before).

<div id="tab:d10year">

| Year                                                                   | Short trades | Short before funding (%) | Funding (points) | Short after funding (%) | Long trades | Long after funding (%) | BTC below average |
| :--------------------------------------------------------------------- | -----------: | -----------------------: | ---------------: | ----------------------: | ----------: | ---------------------: | ----------------: |
| <span id="tab:d10year" label="tab:d10year">\[tab:d10year\]</span> 2020 |          148 |                \(-\)2.06 |       \(+\)0.008 |               \(-\)2.05 |         277 |              \(+\)2.40 |              38 % |
| 2021                                                                   |          321 |                \(-\)4.44 |       \(+\)0.003 |               \(-\)4.44 |         405 |              \(+\)5.20 |              70 % |
| 2022                                                                   |          390 |                \(+\)4.58 |       \(-\)0.316 |               \(+\)4.27 |         296 |              \(-\)1.48 |              90 % |
| 2023                                                                   |          272 |                \(-\)2.19 |       \(-\)0.085 |               \(-\)2.28 |         521 |              \(+\)2.06 |              75 % |
| 2024                                                                   |          372 |                \(-\)2.47 |       \(+\)0.041 |               \(-\)2.43 |         389 |              \(+\)1.75 |              37 % |
| 2025                                                                   |          447 |                \(-\)2.17 |       \(-\)0.162 |               \(-\)2.33 |         302 |              \(+\)3.40 |              72 % |
| 2026                                                                   |          312 |                \(+\)2.73 |       \(-\)0.409 |               \(+\)2.33 |         312 |              \(-\)0.75 |              74 % |

By year of entry: the short rule (trades, mean before funding, mean funding per trade, mean after funding, all in % or points as stated), the long rule after funding (D04, trades and mean), and the share of short trades entered with Bitcoin below its 50-day average (post hoc, from the trade file).

</div>

![Top: mean net return per trade by year of entry after funding, for the short mirror rule and for the long frozen rule on the same universe. Bottom: cumulative sum of the net returns of the short trades, in points, by entry date, after and before funding. No dual axis; the two panels have different quantities.](fig_d10)

#### Doubts and controls.

*Is the result only the long result with the sign changed?* No. The long rule gains \(+\)1.94 % per trade before funding and the mirror short loses \(-\)0.70 %; the two are not mirror images. The log reads this as the short squeezes and fast recoveries of crypto after a fall; we did not test that reading, the numbers above only show that the short is below random entries. *Does it earn in bear markets?* Only in two years out of seven. In Table [76](#tab:d10year) the share of short entries with Bitcoin below its 50-day average is 90 % in 2022 and 74 % in 2026, but also 75 % in 2023 and 72 % in 2025, years in which the short loses; so this gate does not explain why 2022 and 2026 are positive. We do not have a rule that separates them, and the gate difference is not significant. The positive years are market direction, not a timing property of the rule (a reading, not measured). *Funding or fee?* Neither explains the result: before funding the mean is already \(-\)0.70 %, with interval containing zero \[\(-\)2.36, \(+\)0.91\]. The loss comes from the entries. *Is the sample enough?* Yes for the criterion (2 262 trades against 500 required); the interval still contains zero, so the result is “no gain found” and not “a loss proved”. *Missing and absent data.* 20 of the 2 262 trades have no funding and count zero; 7 files were absent on the archive (HTTP 404) and 2 were lost to network errors. *Not modelled.* Borrowing cost and margin of a real short, forced liquidation during a squeeze, liquidity of small coins when the price falls fast, and the size limit of the order book. All of them would lower the result of the short, not raise it. *One mirror only.* A single run with the mirror of the frozen parameters; this says nothing about another breakdown rule. We did not try others, since each trial would be a new test.

#### What we got wrong.

Nothing in the numbers. The prior of the idea file was negative (earlier long and short tests worse than long only) and the result agrees with it; the study was kept because those tests were not the same signal. No post hoc computation changes the verdict; the year shares of Bitcoin below its average in Table [76](#tab:d10year) are the only post hoc item.

#### Decision.

Verdict “not confirmed” (pre-registered). Idea closed; no forward test, nothing frozen, the six forward freezes unchanged, no rule or threshold changed. Files: `results/short_breakdown.json`, `results/short_breakdown_trades.csv`, `results/pit_universe_trades.csv` (long trades); figure `fig_d10.pdf`.

#### Open.

Whether a short rule with a different signal (not a mirror of the breakout) has any gain would be a new hypothesis and a new pre-registration; this record gives no reason to start one. A cost model of a real short account (borrow, margin, squeeze liquidation) is not needed since the gross result is already negative.

## Power of two other forward measures

**Verdict card.** Question: Would a forward test on the volatility-scaled trade return (M1) or on the daily portfolio return (M2) reach 0.8 power at a realistic gain within 24 months, where the raw trade return of D09 cannot? Verdict: No information in the usual sense: this is a measurement with a pre-registered freeze rule, and no measure qualifies. At the recent effect (entries from 2022-01-01), M1 needs 2 000 trades, about 64 months, and has power 0.40 at 24 months; the raw return never reaches 0.8 within 3 000 trades (power 0.38); M2 does not reach it within 120 months (power 0.38). At the effect of the whole period M1 needs 1 550 trades (49 months) and M2 72 months. The power is an upper bound. Decision: No seventh forward test is frozen, nothing changed. As written in the header, the next step is the closing decision: watch only, the rule is not traded, the weekly forward timer continues.

#### Question and why now.

D09 showed that the frozen forward tests, which use the raw return of each trade, cannot confirm a gain of the historical size in a useful time: the standard deviation of a trade is 26.9 points, dominated by a few very volatile coins. Two other measures could be less noisy. M1 divides the return of each trade by the volatility of the coin at entry. M2 uses the daily return of the equal-weight point-in-time portfolio. We ask whether one of them reaches 0.8 power within 24 months. The study was written down and committed before any computation and changes nothing that is frozen.

#### Data and protocol.

Script `run_forward_power2.py`; result file `forward_power2.json`. It reads the 2 502 trades of D01 (`pit_universe_trades.csv`, 31.4 trades a month) and the 4-hour bars of the point-in-time top 50. The two measures are fixed in the header: (M1) \(x = \text{ret}/(s\sqrt{24})\), where \(s\) is the standard deviation of the 100 one-bar log returns before the entry, the same \(\sigma\) as the signal of the frozen rule, known at entry; (M2) the daily sum of the 4-hour returns of the equal-weight portfolio of D01 (cash when flat), 2 495 days. The test has the form of the frozen rule: ACCEPT if the mean is above zero and the week-block bootstrap 5th percentile of the mean (500 draws) is above zero. The simulation is the one of D09: values centred, an effect added, whole calendar weeks drawn with replacement until the size is reached, 1 000 samples per size, common random numbers, seed 20261225. M1 sizes go from 50 to 3 000 trades in steps of 50; M2 sizes go from 3 to 120 months in steps of 3 (a month is 30.44 days). For M1 the number of months is the number of trades divided by the measured rate. The effect of M2 is a shift of the mean daily return equal to \(S\,\sigma_d/\sqrt{365}\) for an annual Sharpe ratio \(S\). Reference effects, computed by the script from the same data: the mean of \(x\) (0.243 for all trades, 0.207 for entries from 2022-01-01) and the daily Sharpe ratio (1.06 for all days, 0.44 from 2022-01-01). The decision uses the recent value, which is the lower one.

#### Pre-registered decisions.

Written in the header of `run_forward_power2.py` (commit 1dc5219, before any computation; the code was committed in 3dcb967 before the run, and the result in 44b00b9). The header is unchanged in the final file.

<div id="tab:d11crit">

| Id | Rule written before the run                                                                                                                                                        | Measured                                                           | Outcome           |
| :- | :--------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :----------------------------------------------------------------- | :---------------- |
| Q1 | report: power by size at effect zero, at the whole-period effect and at the recent effect; size for 0.8 power; months; comparison with the raw measure                             | Tables [78](#tab:d11n80), [79](#tab:d11trade) and [80](#tab:d11m2) | done              |
| Q2 | a measure is usable only if the ACCEPT probability at effect zero is at most 0.10 at its size for 0.8 power                                                                        | M1: 0.037 and 0.038; M2: no size at the recent effect              | M1 usable, M2 not |
| Q3 | a measure qualifies if it is usable and reaches 0.8 power at the recent effect within 24 months: then ONE new forward test is frozen (M1 if equal); otherwise the closing decision | M1: power 0.40 at 24 months; M2: 0.12                              | none qualifies    |

Pre-registered outputs and decisions of D11 and their outcome.

</div>

#### Results.

Table [78](#tab:d11n80) gives the size at which each measure reaches 0.8 power. M1 reaches it at 1 550 trades (49 months) for the whole-period effect and at 2 000 trades (64 months) for the recent effect. With no edge the ACCEPT probability of M1 stays between 0.021 and 0.048 over all sizes, so the test is valid (Q2). At 24 months, about 750 trades (23.9 months at the measured rate), the power of M1 is 0.40 at the recent effect and 0.52 at the whole-period effect, below 0.8 in both cases.

Scaling helps, but not enough. The ratio of the mean to the standard deviation per trade is 0.12 for M1 (mean 0.243, standard deviation 2.02) and 0.07 for the raw return (mean \(+\)1.94 points, standard deviation 26.9). The raw return needs 2 150 trades (68 months) at the whole-period effect and does not reach 0.8 at the recent effect of \(+\)0.95 points, even with 3 000 trades (about 95 months): the power is then 0.38. M2 needs 72 months at the whole-period Sharpe ratio of 1.06, and does not reach 0.8 within 120 months at the recent Sharpe ratio of 0.44: the power is 0.38 at 120 months. The 4-hour Sharpe ratios are 0.90 and 0.38, as in D01.

<div id="tab:d11n80">

| Measure                                                                         | Effect (all) |   Size (all) | Months (all) | \(P_0\) (all) | Effect (recent) |         Size (recent) | Months (recent) | \(P_0\) (recent) |
| :------------------------------------------------------------------------------ | -----------: | -----------: | -----------: | ------------: | --------------: | --------------------: | --------------: | ---------------: |
| <span id="tab:d11n80" label="tab:d11n80">\[tab:d11n80\]</span> M1 scaled return |   \(+\)0.243 | 1 550 trades |           49 |         0.037 |      \(+\)0.207 |          2 000 trades |              64 |            0.038 |
| Raw trade return (points)                                                       |    \(+\)1.94 | 2 150 trades |           68 |         0.040 |       \(+\)0.95 |      none up to 3 000 |            none |             none |
| M2 daily portfolio (Sharpe)                                                     |         1.06 |    72 months |           72 |         0.045 |            0.44 | none up to 120 months |            none |             none |

Size and time for 0.8 power, by measure and by reference effect (whole period; entries from 2022-01-01). “\(P_0\)” is the ACCEPT probability at effect zero at that size. Power is an upper bound.

</div>

<div id="tab:d11trade">

| \(n\)                                                                    | Months | M1 zero | M1 all | M1 recent | Raw zero | Raw all | Raw recent |  |
| :----------------------------------------------------------------------- | -----: | ------: | -----: | --------: | -------: | ------: | ---------: | -: |
| <span id="tab:d11trade" label="tab:d11trade">\[tab:d11trade\]</span> 100 |      3 |   0.024 |  0.133 |     0.109 |    0.035 |   0.105 |      0.061 |  |
| 250                                                                      |      8 |   0.021 |  0.201 |     0.157 |    0.022 |   0.178 |      0.072 |  |
| 500                                                                      |     16 |   0.034 |  0.376 |     0.284 |    0.030 |   0.294 |      0.105 |  |
| 750                                                                      |     24 |   0.029 |  0.515 |     0.403 |    0.038 |   0.362 |      0.128 |  |
| 1000                                                                     |     32 |   0.038 |  0.651 |     0.508 |    0.033 |   0.452 |      0.165 |  |
| 1500                                                                     |     48 |   0.046 |  0.790 |     0.659 |    0.028 |   0.619 |      0.225 |  |
| 2000                                                                     |     64 |   0.038 |  0.927 |     0.807 |    0.034 |   0.776 |      0.272 |  |
| 2500                                                                     |     80 |   0.038 |  0.939 |     0.856 |    0.041 |   0.836 |      0.312 |  |
| 3000                                                                     |     95 |   0.038 |  0.978 |     0.927 |    0.048 |   0.896 |      0.383 |  |

Probability of ACCEPT by number of trades \(n\) (and months at the measured rate): M1 and raw return, at effect zero, at the whole-period effect and at the recent effect.

</div>

<div id="tab:d11m2">

| Months                                                        |  Zero |   All | Recent |
| :------------------------------------------------------------ | ----: | ----: | -----: |
| <span id="tab:d11m2" label="tab:d11m2">\[tab:d11m2\]</span> 6 | 0.033 | 0.161 |  0.071 |
| 12                                                            | 0.045 | 0.249 |  0.092 |
| 24                                                            | 0.027 | 0.388 |  0.121 |
| 36                                                            | 0.032 | 0.528 |  0.152 |
| 48                                                            | 0.053 | 0.667 |  0.192 |
| 60                                                            | 0.047 | 0.742 |  0.219 |
| 72                                                            | 0.045 | 0.813 |  0.268 |
| 96                                                            | 0.044 | 0.895 |  0.303 |
| 120                                                           | 0.048 | 0.939 |  0.381 |

Probability of ACCEPT of M2 (daily portfolio return) by number of months, at effect zero, at the whole-period Sharpe ratio and at the recent Sharpe ratio.

</div>

![Probability of ACCEPT at the recent effect (entries from 2022-01-01) against months of forward data, for M1, the raw trade return and M2. The dashed line is the level 0.8; the dotted line is the horizon of 24 months. For the trade measures months equal the number of trades divided by 31.4 trades a month. The random-entry condition is not simulated, so the curves are upper bounds.](fig_d11)

#### Doubts and controls.

*Is the power real?* It is an upper bound, as in D09: the random-entry condition of the frozen rule is not simulated, and the number of months of M1 assumes that the rate of trades stays at 31.4 a month. *Is the recent effect the right reference?* It is the pre-registered one, because it is the more recent and the lower. It is also estimated on fewer trades, so it is itself uncertain; with the whole-period effect M1 needs 49 months, still more than 24. Neither reference gives 0.8 power within 24 months. *Does the scaling use future information?* No: \(s\) is computed from the 100 bars before the entry, as in the frozen signal. *Is M1 a test of the same thing?* It tests the sign of a volatility-adjusted return, which weights quiet coins more than the raw return does. A positive M1 would not prove a positive raw gain. This is one more reason not to freeze it without a clear gain in time. *Common random numbers.* The same samples serve every effect, which is exact because the effect shifts every mean by the same amount; the curves are therefore smooth. *Was the outcome expected?* For M2 yes: the header estimated about 43 years from the normal formula at the Sharpe ratio of 0.38, rounded in the header. For M1 it was not computed before the run.

#### What we got wrong.

Nothing in the numbers. We hoped that scaling would bring M1 within the horizon; the ratio of mean to standard deviation rose only from 0.07 to 0.12.

#### Decision.

Pre-registered outcome: Q2 true for M1 and false for M2 (and for the raw return at the recent effect), Q3 false for all measures. No file `frozen_pit_scaled.py` or `frozen_pit_portfolio.py` is written, no seventh forward test is frozen, and the six existing forward tests and their rules are unchanged. The next step is the closing decision: watch only, the rule is not traded, the weekly forward timer continues. Files: `results/forward_power2.json`; figure `fig_d11.pdf`.

#### Open.

Power with the random-entry condition (needs a simulation of bars); a pooled test of the forward trades with the history; the rate of trades in the forward period, which sets the months of M1.

## Frozen sizing rules on coins never used

**Verdict card.** Question: Do the two frozen sizing rules (study [3.2](#st:C02-freeze-size) for rule 1, study [3.6](#st:C05-freeze-vol) for rule 2), applied unchanged to the 1 017 trades of coins that were never used to fit them, give a gain that is not chance? Verdict: Rule 1 is confirmed on the new coins (pre-registered criterion R1): gain \(+\)0.50 point per trade, 5th percentile \(+\)0.19, shuffle \(p\) 0.002, and \(+\)0.40 point within the same week, so the gain does not only come from the time overlap with the training trades. Rule 2 is inconclusive (R2): gain \(+\)0.52, 5th percentile \(+\)0.04, but shuffle \(p\) 0.084. The volatility factor is not shown: rule 2 minus rule 1 is \(+\)0.02 point, 5th percentile \(-\)0.62. The money gain is smaller and less sure than the ranking: it rests on few coins and on 2025 and 2026, and on the old coins of this universe it is near zero (\(+\)0.06). Decision: No rule changed. The forward test of the frozen sizing rules stays the decision test.

#### Question and why now.

The sizing rules were fitted and frozen on the 50 perpetuals of the earlier studies. Their walk-forward result could only be shown on the same coins. Study [4.1](#st:D01-pit-universe) built a point-in-time universe in which 1 017 of the 2 502 trades are on coins that none of these studies used (254 coins). This is the first test of the frozen rules on coins they never saw, so we ask whether the gain of the rules is still there.

#### Data and protocol.

Script `run_size_pit.py`; result files `size_pit.json`, `size_pit_trades.csv`, `size_pit_years.csv`; the curves of the figure come from `curves_size_pit.py` (`size_pit_curves.csv`). The trades are the 2 502 trades of D01 (the script checks that they equal `pit_universe_trades.csv`). Rule 1 is \(w_1 = \mathrm{clip}(p/\text{base rate}, 0, 2)\), where \(p\) is the probability of the logistic model fixed on 2026-12-23 from 11 entry features and 1 657 trades. Rule 2 is \(w_2 = w_1 \cdot \mathrm{clip}(\sigma_{\text{median}}/\sigma, 0, 2)/\text{scale}\), where \(\sigma\) is the standard deviation of the 100 previous 4-hour log returns. The scaler, the coefficients and the constants are read from the two frozen files, nothing is refitted. The features are computed at the entry bar on the point-in-time bars, with the same code as the earlier studies. As a data check, on the 1 485 trades of the old coins the probability \(p\) computed on the point-in-time bars and on the older bars agree (median difference zero, correlation 0.999999). 0 trades were excluded for a missing value. The gain is \(g = \sum (w - \bar w)\, r / n\), in points of return per trade. Its interval is a bootstrap of whole calendar weeks (2 000 draws), and the shuffle \(p\) is the share of 2 000 permutations of the weights with a gain at least as large. Seed 20261227.

#### Pre-registered decisions.

Written in the header of `run_size_pit.py` (commit 86cb2f4, before any computation on these trades; the code was committed in 4357e72 before the run, and the result in bbac3e0). The header is unchanged in the final file. The main population is the 1 017 trades of the new coins; all trades and the old coins are secondary.

<div id="tab:d12crit">

| Id   | Rule written before the run                                                                                                                 | Measured (new coins)                                     | Outcome               |
| :--- | :------------------------------------------------------------------------------------------------------------------------------------------ | :------------------------------------------------------- | :-------------------- |
| R1   | rule 1: confirmed if \(g_1>0\) and bootstrap 5th percentile \(>0\) and shuffle \(p<0.05\); rejected if \(g_1\le 0\); inconclusive otherwise | \(g_1\) \(+\)0.50, 5th percentile \(+\)0.19, \(p\) 0.002 | confirmed             |
| R2   | rule 2: the same test on \(g_2\)                                                                                                            | \(g_2\) \(+\)0.52, 5th percentile \(+\)0.04, \(p\) 0.084 | inconclusive          |
| R2b  | the volatility factor adds if \(g_2-g_1>0\) and the 5th percentile of the difference \(>0\)                                                 | difference \(+\)0.02, 5th percentile \(-\)0.62           | not shown             |
| Miss | trades with a missing feature are excluded and counted; above 10 % of the new trades both verdicts are inconclusive                         | 0 trades excluded                                        | not triggered         |
| Wk   | if a verdict is confirmed but the within-week gain is \(\le 0\), the gain may come from the time overlap                                    | within-week \(g_1\) \(+\)0.40                            | overlap not the cause |

Pre-registered criteria of D12 and their outcome.

</div>

Reported but not criteria (written in the header): the same numbers on all trades and on the old coins; by year; the mean weight and the correlation of \(p\) with the return; the Sharpe ratio of the 4-hour equal-weight portfolio for equal weight, rule 1 and rule 2. The header estimated the power before the run: with a standard deviation of the weights of 0.15 to 0.25, a gain of 0.37 point had a probability of detection of 0.37 to 0.70. The standard deviation of the weights of rule 1 on the new coins is 0.173, inside this range.

#### Results.

Table [82](#tab:d12grp) gives the three populations. On the new coins the mean return of a trade is only \(+\)0.06 %, yet rule 1 adds \(+\)0.50 point per trade, with an interval of \(+\)0.19 to \(+\)0.82 (5th to 95th percentile). Rule 2 adds \(+\)0.52, with a wider interval (\(+\)0.04 to \(+\)0.98) and a shuffle \(p\) of 0.084, above the limit of 0.05. On all trades the gains are \(+\)0.27 and \(+\)0.32; on the old coins, which are the coins of the earlier studies that stay in this universe, rule 1 gives \(+\)0.06 (interval \(-\)0.15 to \(+\)0.27) and rule 2 gives \(-\)0.20. The gain therefore comes from the new coins, and the old coins give nothing more.

<div id="tab:d12grp">

| Population                                                                | \(n\) | Mean per trade |   \(g_1\) |            5th / 95th | \(p_1\) | Within week |   \(g_2\) |            5th / 95th | \(p_2\) | Within week |
| :------------------------------------------------------------------------ | ----: | -------------: | --------: | --------------------: | ------: | ----------: | --------: | --------------------: | ------: | ----------: |
| <span id="tab:d12grp" label="tab:d12grp">\[tab:d12grp\]</span> NEW (main) | 1 017 |    \(+\)0.06 % | \(+\)0.50 | \(+\)0.19 / \(+\)0.82 |   0.002 |   \(+\)0.40 | \(+\)0.52 | \(+\)0.04 / \(+\)0.98 |   0.084 |   \(+\)0.49 |
| ALL                                                                       | 2 502 |    \(+\)1.94 % | \(+\)0.27 | \(+\)0.10 / \(+\)0.45 |   0.002 |   \(+\)0.14 | \(+\)0.32 | \(-\)0.14 / \(+\)0.75 |   0.094 |   \(+\)0.02 |
| OLD                                                                       | 1 485 |    \(+\)3.23 % | \(+\)0.06 | \(-\)0.15 / \(+\)0.27 |   0.208 |   \(-\)0.02 | \(-\)0.20 | \(-\)0.73 / \(+\)0.35 |   0.811 |   \(-\)0.30 |

Gain per trade (points) of the two frozen rules, by population. 5th / 95th: week-block bootstrap; \(p\): weight shuffle; “within week”: weights taken minus their week mean.

</div>

![Top: growth of 1 (log scale) of the 4-hour equal-weight portfolio of D01 with equal weights (grey), rule 1 (blue) and rule 2 (orange), for all coins (left) and for the new coins (right); the Sharpe ratio is in the legend and the final value at the right end. Each weighted series is divided by its mean weight in the group (0.99 for rule 1 and 0.71 for rule 2 on the new coins), so that the mean exposure is the same for the three curves; the dotted line is 2022-01-01. Fees included, funding not charged. Bottom left: win rate of the new-coin trades by fifth of the frozen probability \(p\) (computed after the result, not pre-registered). Bottom right: gain by year on the new coins. The curves are not a criterion; the criteria are those of Table [81](#tab:d12crit).](fig_d12)

The curves show what the gain means in money. On the new coins, equal weight ends at about its start with a Sharpe ratio of 0.01 (\(-\)0.56 from 2022-01-01); rule 1 gives 0.16 (\(-\)0.31); rule 2 gives 0.34 (0.02). On all coins the three Sharpe ratios are 0.90, 1.02 and 1.16 (from 2022-01-01: 0.38, 0.60, 0.98); Table [83](#tab:d12port). The Sharpe ratios are not criteria. The weights improve the portfolio, but on the new coins the portfolio itself is flat, so the improvement is a smaller loss and not a profit.

<div id="tab:d12port">

| Weights                                                                        | All, full | All, from 2022 | New, full | New, from 2022 |
| :----------------------------------------------------------------------------- | --------: | -------------: | --------: | -------------: |
| <span id="tab:d12port" label="tab:d12port">\[tab:d12port\]</span> Equal weight |      0.90 |           0.38 |      0.01 |      \(-\)0.56 |
| Rule 1                                                                         |      1.02 |           0.60 |      0.16 |      \(-\)0.31 |
| Rule 2                                                                         |      1.16 |           0.98 |      0.34 |           0.02 |

Sharpe ratio of the 4-hour equal-weight portfolio (each trade scaled by its weight), full period and from 2022-01-01. Not a criterion.

</div>

<div id="tab:d12year">

| Year                                                                   | \(n\) new |    Mean new | \(g_1\) new | \(g_2\) new | \(n\) all | \(g_1\) all | \(g_2\) all |
| :--------------------------------------------------------------------- | --------: | ----------: | ----------: | ----------: | --------: | ----------: | ----------: |
| <span id="tab:d12year" label="tab:d12year">\[tab:d12year\]</span> 2020 |       116 | \(+\)3.59 % |   \(-\)0.20 |   \(-\)0.74 |       277 |   \(-\)0.04 |   \(-\)0.20 |
| 2021                                                                   |       175 | \(+\)1.26 % |   \(+\)0.30 |   \(+\)0.14 |       405 |   \(-\)0.09 |   \(-\)0.50 |
| 2022                                                                   |       111 | \(-\)4.88 % |   \(+\)0.02 |   \(+\)0.82 |       296 |   \(-\)0.00 |   \(+\)0.47 |
| 2023                                                                   |       170 | \(+\)0.82 % |   \(-\)0.13 |   \(+\)0.03 |       521 |   \(+\)0.15 |   \(+\)0.38 |
| 2024                                                                   |       162 | \(+\)0.80 % |   \(+\)0.34 |   \(+\)0.55 |       389 |   \(+\)0.38 |   \(+\)0.64 |
| 2025                                                                   |       129 | \(+\)4.90 % |   \(+\)2.10 |   \(+\)0.29 |       302 |   \(+\)0.86 |   \(-\)0.20 |
| 2026                                                                   |       154 | \(-\)6.08 % |   \(+\)0.88 |   \(+\)2.17 |       312 |   \(+\)0.79 |   \(+\)2.97 |

Gain by year (points per trade): new coins (main population) and all coins. Rule 1 and rule 2 weights.

</div>

#### Doubts and controls.

*Is the gain only a time effect?* The new coins trade on the same dates as the training trades, so a model could gain on dates alone. The pre-registered within-week gain removes the week mean of the weights: it is \(+\)0.40 point for rule 1 on the new coins, still above zero, so the ranking works inside a week, between coins. *Is rule 2 better than rule 1?* Not shown. The difference is \(+\)0.02 point with a 5th percentile of \(-\)0.62: the interval is wide, so the data cannot separate the two rules. Rule 2 has a larger spread of weights (0.336 against 0.173), which makes its gain less sure.

*Checks made after the result (not pre-registered; recomputed from `size_pit_trades.csv`).* With returns winsorised at 1 % and 99 %, on the new coins, the gains are \(+\)0.35 for rule 1 and \(+\)0.67 for rule 2. Without the year 2025 they are \(+\)0.26 and \(+\)0.60. The Spearman correlation of \(p\) with the return is 0.124 (the correlation reported by the script is 0.082). By fifth of \(p\) the win rate rises from 0.36 to 0.51 (Table [85](#tab:d12quint), Figure [11](#fig:d12)): the model ranks the probability of a win on coins it never saw, which the walk-forward on the 50 perpetuals could only show on the same coins. The mean return by fifth does not rise in the same way. Concentration: the 5 coins with the largest contribution (MYX, AIA, JCT, LIGHT, PTB) give 65 % of the sum of the gain of rule 1, and removing the 10 largest trade contributions leaves \(+\)0.09 point. These checks were made after seeing the result and could be chosen to look good or bad; they are reported to show how much the money gain depends on a few trades.

<div id="tab:d12quint">

|                                                                  Fifth | \(n\) | Mean \(p\) | Win rate | Mean return |
| ---------------------------------------------------------------------: | ----: | ---------: | -------: | ----------: |
| <span id="tab:d12quint" label="tab:d12quint">\[tab:d12quint\]</span> 1 |   204 |      0.355 |     0.36 | \(-\)3.46 % |
|                                                                      2 |   203 |      0.446 |     0.37 | \(-\)3.10 % |
|                                                                      3 |   203 |      0.491 |     0.46 | \(+\)1.78 % |
|                                                                      4 |   203 |      0.526 |     0.45 | \(+\)4.12 % |
|                                                                      5 |   204 |      0.578 |     0.51 | \(+\)0.95 % |

New coins, by fifth of the frozen probability \(p\) (computed after the result, not pre-registered): trades, mean \(p\), win rate and mean net return per trade.

</div>

#### What we got wrong.

Nothing found in the procedure. One result was not predicted, because no prediction was written for the old coins: their gain in this universe is \(+\)0.06, below the walk-forward gain of rule 1 on the 50 perpetuals (+0.37 point), although the rules were fitted mostly on these coins.

#### Limits.

Same dates as the training trades: these are new coins, not a new period. The money gain is concentrated in a few coins and in 2025 and 2026 (Table [84](#tab:d12year)). On the old coins of this universe the gain is near zero. Rule 3 (open interest) is not tested here. Nothing in this record is frozen or changed.

#### Decision.

Pre-registered outcome: R1 confirmed, R2 inconclusive, volatility factor not shown. No rule is changed and nothing new is frozen; the forward test of the frozen sizing rules (studies [3.2](#st:C02-freeze-size) and [3.6](#st:C05-freeze-vol)) stays the decision test. Files: `results/size_pit.json`; figure `fig_d12.pdf`.

#### Open.

Rule 3 on these coins needs open-interest downloads for the 254 coins. A test on a new period (the forward data) is the only way to remove the time overlap; study [4.1](#st:D01-pit-universe) gives the universe.

## Frozen sizing rule on a period never used (2017-2019)

**Verdict card.** Question: Does the frozen sizing rule 1 (study [3.2](#st:C02-freeze-size)), applied unchanged to the 373 breakout trades of 2017 to 2019 on other exchanges, rank the trades by their return? Verdict: Rule 1 is rejected on both pre-registered criteria. The ranking: Spearman correlation of \(p\) and the return \(-\)0.050 (5th to 95th percentile \(-\)0.127 to \(+\)0.030), so C1 is rejected (\(\rho\le 0\)). The money gain: \(-\)0.22 point per trade (\(-\)0.63 to \(+\)0.16), so C2 is rejected (\(g_1\le 0\)). In 2018-2019 the order is reversed: \(\rho\) is \(-\)0.098 and the whole interval is below zero (\(-\)0.183 to \(-\)0.014). This is not a problem of power, because the estimate is negative. The model ranks coins (study [4.10](#st:D12-size-new-coins)) but not periods. Decision: Nothing is frozen and no rule is changed. The forward test of the frozen sizing rules stays the decision test, and it can fail even if study [4.10](#st:D12-size-new-coins) is right.

#### Question and why now.

Study [4.10](#st:D12-size-new-coins) showed that the frozen model ranks the trades of coins it never saw, but at the same dates as its training trades (2020 to 2026). The forward test needs more: a ranking that holds in a later period. The old exchange data of study [4.6](#st:D08-old-venues) give a period that the model never used (2017-01 to 2019-08) and exchanges that it never saw, so we ask whether the ranking carries over.

#### Data and protocol.

Script `run_size_old.py`; result files `size_old.json`, `size_old_trades.csv`, `size_old_curves.csv`. No new download. Set A (main) is the 373 trades of study [4.6](#st:D08-old-venues) on Bitfinex, Coinbase and Bitstamp (33 coins), recomputed and checked equal to `old_venues_trades.csv`. Set B (secondary, not a criterion) is the 197 Binance spot trades of study [4.5](#st:D05-spot2018) from 2018-01 (27 coins), checked equal to `spot_old_trades.csv`. B is not independent of A: 190 trades of A are on coins of B during the period of B. The two sets are never pooled. The probability \(p\) comes from the logistic model fixed on 2026-12-23 from 11 entry features and 1 657 trades, with the function of study [4.10](#st:D12-size-new-coins) (OHLCV only), no refit. Rule 1 is \(w_1=\mathrm{clip}(p/\text{base rate},0,2)\); rule 2 multiplies it by a volatility factor. The features are computed at the entry bar. 0 trades were excluded for a missing value. The ranking statistic is the Spearman correlation \(\rho\) of \(p\) and the net return of the trade. The gain is \(g=\sum (w-\bar w)\,r/n\) in points per trade. Intervals are bootstraps of whole calendar weeks (2 000 draws); the shuffle \(p\) is the share of 2 000 permutations with a statistic at least as large. Seed 20261229.

#### Pre-registered criteria.

Written in the header of `run_size_old.py` (commit f940600, before any computation of \(p\) or of the weights on these trades; the code was committed in ff048cb before the run, the result in 798b0e5). The header is unchanged in the final file. The criteria are on set A only.

<div id="tab:d13crit">

| Id   | Rule written before the run                                                                                                                    | Measured (set A)                                            | Outcome       |
| :--- | :--------------------------------------------------------------------------------------------------------------------------------------------- | :---------------------------------------------------------- | :------------ |
| C1   | ranking: confirmed if \(\rho>0\) and bootstrap 5th percentile \(>0\) and shuffle \(p<0.05\); rejected if \(\rho\le 0\); inconclusive otherwise | \(\rho\) \(-\)0.050, 5th percentile \(-\)0.127, \(p\) 0.824 | rejected      |
| C2   | money gain: the same three outcomes with \(g_1\) in place of \(\rho\)                                                                          | \(g_1\) \(-\)0.22, 5th percentile \(-\)0.63, \(p\) 0.835    | rejected      |
| Miss | trades with a missing feature are excluded and counted; above 10 % of A both verdicts are inconclusive                                         | 0 trades excluded                                           | not triggered |

Pre-registered criteria of D13 and their outcome.

</div>

Reported but not criteria (written in the header): the same numbers on B, on A in 2017 and on A in 2018-2019; the AUC of \(p\) for a positive return; win rate and mean return by fifth of \(p\); the weights; rule 2; the Sharpe ratio and the curves of the 4-hour equal-weight portfolio of A. The header also estimated the power before the run, with a standard deviation of the returns of 24.6 points. For C1 the standard error of \(\rho\) was 0.052 to 0.062, so a true \(\rho\) of 0.124 (study [4.10](#st:D12-size-new-coins)) had a probability of detection of 0.77 at best (0.64 at worst), and a true \(\rho\) of 0.08 had 0.36 to 0.46. For C2 the expected gain was 0.34 point with a standard error of 0.22 to 0.41, a probability of 0.21 to 0.46: an inconclusive C2 was the most likely outcome even if the rule works. The standard deviation of \(w_1\) on A is 0.189, inside the assumption of 0.17.

#### Results.

Table [87](#tab:d13grp) gives the four sets. On A the mean return of a trade is \(+\)4.66 % and the win rate 0.51. The ranking is absent: \(\rho\) is \(-\)0.050, the AUC is 0.478 (below one half) and the interval of \(\rho\) contains zero. The gain of rule 1 is \(-\)0.22 point, with an interval of \(-\)0.63 to \(+\)0.16 and a shuffle \(p\) of 0.835. Both pre-registered criteria are rejected, because \(\rho\le 0\) and \(g_1\le 0\). By fifth of \(p\) (Table [89](#tab:d13fif), Figure [12](#fig:d13)) the win rate goes from 0.55 in the lowest fifth to 0.49 in the highest, with 0.45 in the middle: there is no order, and the mean return is highest in the lowest fifth (\(+\)6.2 %) and lower in the highest (\(+\)3.4 %).

<div id="tab:d13grp">

| Set                                                                     | \(n\) | Mean per trade |   \(\rho\) |              5th / 95th | \(p_\rho\) |   AUC |   \(g_1\) |            5th / 95th | \(p_1\) |   \(g_2\) | \(p_2\) |
| :---------------------------------------------------------------------- | ----: | -------------: | ---------: | ----------------------: | ---------: | ----: | --------: | --------------------: | ------: | --------: | ------: |
| <span id="tab:d13grp" label="tab:d13grp">\[tab:d13grp\]</span> A (main) |   373 |    \(+\)4.66 % | \(-\)0.050 | \(-\)0.127 / \(+\)0.030 |      0.824 | 0.478 | \(-\)0.22 | \(-\)0.63 / \(+\)0.16 |   0.835 | \(-\)0.01 |   0.517 |
| A 2017                                                                  |   124 |   \(+\)10.68 % | \(+\)0.051 | \(-\)0.098 / \(+\)0.190 |      0.287 | 0.544 | \(+\)0.24 | \(-\)0.80 / \(+\)1.26 |   0.360 | \(-\)0.32 |   0.581 |
| A 2018–2019                                                             |   249 |    \(+\)1.66 % | \(-\)0.098 | \(-\)0.183 / \(-\)0.014 |      0.936 | 0.452 | \(-\)0.32 | \(-\)0.63 / \(-\)0.08 |   0.969 | \(+\)0.65 |   0.069 |
| B (Binance spot)                                                        |   197 |    \(+\)0.50 % | \(-\)0.034 | \(-\)0.166 / \(+\)0.103 |      0.682 | 0.480 | \(-\)0.16 | \(-\)0.50 / \(+\)0.14 |   0.799 | \(+\)1.36 |   0.002 |

Ranking and gain of the frozen rules on the old trades. \(\rho\): Spearman correlation of \(p\) and the return; 5th / 95th: week-block bootstrap; \(p\): shuffle; \(g_1\), \(g_2\): gain in points per trade. Only A is a criterion.

</div>

![Top: growth of 1 (log scale) of the 4-hour equal-weight portfolio of set A (373 trades) with equal weights (grey), rule 1 (blue) and rule 2 (orange); the Sharpe ratio, in total and from 2018-01-01, is in the legend and the final value at the right end. Each weighted series is divided by its mean weight (0.989 for rule 1 and 0.807 for rule 2), so that the mean exposure is the same for the three curves; the dotted line is 2018-01-01. Fees included, funding not charged. Bottom left: Spearman correlation \(\rho\) of \(p\) and the return, with the 5th to 95th percentile of the week-block bootstrap, for A, A in 2017, A in 2018-2019 and B; the grey diamond is the value on the new coins of study [4.10](#st:D12-size-new-coins) (0.124, no interval drawn). Bottom right: win rate of A by fifth of the frozen probability \(p\); the dashed line is the win rate of all trades of A. The curves are not a criterion; the criteria are those of Table [86](#tab:d13crit).](fig_d13)

The split by period shows that 2017 is not the cause. In 2017 (124 trades, mean \(+\)10.68 % per trade) \(\rho\) is \(+\)0.051, with an interval of \(-\)0.098 to \(+\)0.190 that contains zero. In 2018-2019 (249 trades, mean \(+\)1.66 %) \(\rho\) is \(-\)0.098, the AUC is 0.452, and the whole interval is below zero: the order is reversed. The gain of rule 1 is \(-\)0.32 point (\(-\)0.63 to \(-\)0.08), also below zero. On B, \(\rho\) is \(-\)0.034 (\(-\)0.166 to \(+\)0.103) and the gain \(-\)0.16; the lowest fifth wins 0.47 of its trades and the highest 0.40, with a mean of \(-\)3.1 % in the highest fifth. B gives the same picture as A.

The curves of Figure [12](#fig:d13) show the portfolio of A. The three curves end close together (growth of 3.38 for equal weight, 3.29 for rule 1 and 3.32 for rule 2) and the Sharpe ratios are 1.85, 1.83 and 2.00 (Table [88](#tab:d13port)). From 2018-01-01 they are 0.72, 0.58 and 0.96. The Sharpe ratios are not criteria and do not change the verdicts: rule 1 does not improve the portfolio of A.

<div id="tab:d13port">

| Weights                                                                        | Sharpe, full | Sharpe, from 2018 | Final growth |
| :----------------------------------------------------------------------------- | -----------: | ----------------: | -----------: |
| <span id="tab:d13port" label="tab:d13port">\[tab:d13port\]</span> Equal weight |         1.85 |              0.72 |         3.38 |
| Rule 1                                                                         |         1.83 |              0.58 |         3.29 |
| Rule 2                                                                         |         2.00 |              0.96 |         3.32 |

Sharpe ratio and final growth of 1 of the 4-hour equal-weight portfolio of A (each trade scaled by its weight divided by the mean weight), full period and from 2018-01-01. Not a criterion.

</div>

<div id="tab:d13fif">

|                                                            Fifth | \(n\) A | \(p\) A | Win A |      Mean A | \(n\) B | \(p\) B | Win B |      Mean B |
| ---------------------------------------------------------------: | ------: | ------: | ----: | ----------: | ------: | ------: | ----: | ----------: |
| <span id="tab:d13fif" label="tab:d13fif">\[tab:d13fif\]</span> 1 |      75 |   0.344 |  0.55 | \(+\)6.21 % |      40 |   0.369 |  0.47 | \(+\)1.55 % |
|                                                                2 |      74 |   0.438 |  0.54 | \(+\)4.72 % |      39 |   0.450 |  0.44 | \(-\)0.58 % |
|                                                                3 |      75 |   0.483 |  0.45 | \(+\)3.80 % |      39 |   0.491 |  0.49 | \(+\)3.22 % |
|                                                                4 |      74 |   0.526 |  0.53 | \(+\)5.14 % |      39 |   0.532 |  0.49 | \(+\)1.45 % |
|                                                                5 |      75 |   0.594 |  0.49 | \(+\)3.43 % |      40 |   0.604 |  0.40 | \(-\)3.09 % |

Sets A and B by fifth of the frozen probability \(p\): trades, mean \(p\), win rate and mean net return per trade. Not a criterion.

</div>

#### Doubts and controls.

*Is it a problem of power?* No. The header gave a probability of detection between 0.64 and 0.77 for a true \(\rho\) of 0.124, and 0.36 to 0.46 for a smaller one. Power matters when the estimate is positive and the interval is wide. Here the estimate is negative (\(-\)0.050), and in 2018-2019 the interval is entirely below zero, so the data do not show a small positive ranking that was missed. *Is it the weights?* No: the standard deviation of \(w_1\) is 0.189, as assumed, and the mean weight is 0.989. *Does the result depend on 2017?* No: A in 2017 gives \(+\)0.051 (interval across zero) and A in 2018-2019 gives \(-\)0.098. *Does rule 2 help?* Rule 2 is not a criterion here. Its gain is \(-\)0.01 point on A (shuffle \(p\) 0.517), \(+\)0.65 on A in 2018-2019 (\(p\) 0.069) and \(+\)1.36 on B with an interval of \(+\)0.47 to \(+\)2.30 and a shuffle \(p\) of 0.002. This is a reported number on a secondary set, and one more trial among many; it was not pre-registered and no rule is drawn from it. Where rule 1 loses and rule 2 gains, the volatility factor (a smaller size for a more volatile coin) does the work, but this is a reading of the numbers and not a test. *Are the data of the same quality?* No: these are spot data on other exchanges, with thinner volumes in 2017 and no funding; the hour features use UTC bars on every exchange.

#### What we got wrong.

The estimate of power in the header assumed a positive true \(\rho\) (0.124 or 0.08). The measured \(\rho\) is negative, so the question was not whether the test could detect a small ranking but whether a ranking exists. The header warned that 2017 dominates A and asked for the split by period; the split shows that 2017 does not explain the result. No error found in the procedure: the trades equal those of the earlier studies and no trade was excluded.

#### Decision.

Pre-registered outcome: C1 rejected, C2 rejected. Nothing is frozen and no rule is changed. Together with study [4.10](#st:D12-size-new-coins), the frozen model ranks across coins at the training dates but does not rank across periods: what it learned belongs to the market of 2020 to 2026. The forward test of `frozen_size.py` (forward data) stays the decision test and can fail even if D12 is right. Files: `results/size_old.json`; figure `fig_d13.pdf`.

#### Open.

The forward test of `frozen_size.py` is the only test on a later period. A test on other exchanges for the period 2020 to 2026 would separate the effect of the period from the effect of the exchange; the 2017 volumes are thin, so the 2017 trades may not be realistic.

## The frozen 8-coin breakout against the HERC+PAMR book of quant\_crypto

**Verdict card.** Question: How do the frozen 8-coin breakout (bo8) and the HERC+PAMR book of the separate repository quant\_crypto compare with Bitcoin buy-and-hold, in the backtest of the book and in its paper-trading period? Verdict: No information (a description, no criterion, nothing tested). Backtest, 2021-01-05 to 2026-07-16: the book has a Sharpe ratio of 1.78 (log returns 1.69), a CAGR of \(+\)37.9 % and a maximum drawdown of \(-\)30 %; bo8 has 1.45 (1.39), \(+\)22.7 % and \(-\)20 %; Bitcoin has 0.50 (0.21), \(+\)13.0 % and \(-\)77 %. The daily correlation is 0.29 between the book and bo8 and 0.58 between the book and Bitcoin. In the paper period (from 2026-06-10) the book is at \(-\)9.0 %, bo8 at \(+\)18.2 % and Bitcoin at \(-\)23.0 %. Neither backtest is out of sample, and only the book after 2026-07-14 is genuine paper trading. Decision: Nothing frozen, no rule changed, and no combination of the two was tested. The curves describe two strategies already studied; they do not show that one is better than the other.

#### Question and why now.

The owner also runs a portfolio in a separate repository of the same author, quant\_crypto. Its deployed object, the HERC+PAMR book, is a long-only portfolio of 4 crypto coins (BTC, ETH, BNB, XRP) and 9 tokenised stocks and ETFs (QQQ, ITA, GLD, SLV, AVGO, MRVL, ETN, ASML, HON), weighted by hierarchical equal risk contribution with a PAMR tilt, rebalanced about every 22 trading days, without leverage. The question is how the frozen breakout of this repository looks next to it and next to Bitcoin, on the same dates.

#### Data and protocol.

Script `curves_herc_bo8.py` (read its docstring); result files `herc_bo8.json` and `herc_bo8_curves.csv`. The files of quant\_crypto were read and never changed (its commit 9bb9365; the hashes of the two files read are in `herc_bo8.json`, key `sources`). The numbers of the book are quoted from them; the numbers of bo8 and of Bitcoin, and all statistics, are computed here from daily returns. *Book, backtest:* the walk-forward net daily returns of quant\_crypto (`herc_kraken_robotics_daily_net.csv`); the date \(d\) prices the crypto legs at 00:00 UTC of \(d\). *Book, paper:* the portfolio value of its paper ledger, end of day \(d\). *bo8:* the frozen 8-coin breakout of this repository (`curves_vs_btc.csv`, column bo8, fees included, funding not charged); the UTC-day returns are compounded into the dates of the book, in the backtest onto the first date of the book at or after the day plus one (because of the 00:00 UTC pricing), in the paper period onto the first ledger date at or after the day. *Bitcoin:* the open of the 00:00 UTC 4-hour bar of Binance BTCUSDT (backtest) and the column `p_BTC` of the ledger (paper). Four blocks: the backtest (2021-01-05 to 2026-07-16); the whole paper ledger (2026-06-10 to 2026-12-24); the ledger from 2026-07-14, because quant\_crypto states that its rows before that date are not valid paper evidence (a fix of its runner); and the period after the freeze of bo8 (frozen 2026-10-25 at 20:00 UTC; the block starts on 2026-10-27). The Sharpe ratio uses a year of 252 days, on simple returns (the convention of this repository) and on log returns (the convention of quant\_crypto). The code checks that the stored daily returns reproduce the stored totals. Nothing is refitted, there is no test and no criterion.

#### Results.

Table [90](#tab:d14blk) gives the four blocks. *Backtest* (1388 days): the book grows by \(+\)487.2 % (CAGR \(+\)37.9 %), bo8 by \(+\)209.0 % (\(+\)22.7 %) and Bitcoin by \(+\)96.2 % (\(+\)13.0 %). The Sharpe ratios on simple returns are 1.78, 1.45 and 0.50; on log returns they are 1.69, 1.39 and 0.21. The maximum drawdowns are \(-\)30 %, \(-\)20 % and \(-\)77 %. The daily correlation of the book with bo8 is 0.29 and with Bitcoin 0.58. *Paper ledger* (127 days): book \(-\)9.0 %, bo8 \(+\)18.2 %, Bitcoin \(-\)23.0 %; the maximum drawdowns are \(-\)22 %, \(-\)3 % and \(-\)49 %. *From 2026-07-14* (110 days): \(-\)7.1 %, \(+\)19.6 % and \(-\)23.1 %. *After the freeze of bo8* (42 days): bo8 \(-\)0.3 %, book \(-\)9.0 %, Bitcoin \(-\)40.3 %.

<div id="tab:d14blk">

| Block                                                                   | Series    | Days |        Total |        CAGR |    Sharpe | Sharpe (log) |      Max DD |
| :---------------------------------------------------------------------- | :-------- | ---: | -----------: | ----------: | --------: | -----------: | ----------: |
| <span id="tab:d14blk" label="tab:d14blk">\[tab:d14blk\]</span> Backtest | HERC+PAMR | 1388 | \(+\)487.2 % | \(+\)37.9 % |      1.78 |         1.69 | \(-\)29.6 % |
|                                                                         | bo8       | 1388 | \(+\)209.0 % | \(+\)22.7 % |      1.45 |         1.39 | \(-\)19.7 % |
|                                                                         | BTC       | 1388 |  \(+\)96.2 % | \(+\)13.0 % |      0.50 |         0.21 | \(-\)76.6 % |
| HERC paper ledger                                                       | HERC+PAMR |  127 |   \(-\)9.0 % |           – | \(-\)0.54 |    \(-\)0.68 | \(-\)22.4 % |
|                                                                         | bo8       |  127 |  \(+\)18.2 % |           – |      2.03 |         2.01 |  \(-\)3.2 % |
|                                                                         | BTC       |  127 |  \(-\)23.0 % |           – | \(-\)0.81 |    \(-\)1.06 | \(-\)49.2 % |
| Paper, valid rows                                                       | HERC+PAMR |  110 |   \(-\)7.1 % |           – | \(-\)0.45 |    \(-\)0.60 | \(-\)22.4 % |
|                                                                         | bo8       |  110 |  \(+\)19.6 % |           – |      2.35 |         2.33 |  \(-\)3.2 % |
|                                                                         | BTC       |  110 |  \(-\)23.1 % |           – | \(-\)0.95 |    \(-\)1.20 | \(-\)49.2 % |
| After the bo8 freeze                                                    | HERC+PAMR |   42 |   \(-\)9.0 % |           – | \(-\)1.41 |    \(-\)1.60 | \(-\)17.8 % |
|                                                                         | bo8       |   42 |   \(-\)0.3 % |           – | \(-\)2.64 |    \(-\)2.67 |  \(-\)0.4 % |
|                                                                         | BTC       |   42 |  \(-\)40.3 % |           – | \(-\)4.79 |    \(-\)5.05 | \(-\)45.9 % |

Total return, CAGR (backtest only), Sharpe ratio on simple and on log returns (252-day year) and maximum drawdown of the book (HERC+PAMR), bo8 and Bitcoin in the four blocks; days = number of daily returns. On the three short blocks the annualised figures are not meaningful: read the totals.

</div>

![Growth of 1 of the book (HERC+PAMR, pink), bo8 (blue) and Bitcoin buy-and-hold (grey, dashed). Top: backtest of the book on its own calendar, log scale; the legend gives the Sharpe ratio (simple, and log in brackets), CAGR and maximum drawdown, the final value is at the right end. Middle: fall from the peak. Bottom: paper-ledger period, with the end total in percent; dotted lines at 2026-07-14 (valid paper rows) and 2026-10-25 (freeze of bo8). Net of fees, funding of bo8 not charged.](fig_d14)

#### EMA view.

The curves above show the growth of 1, which hides how the quality of each strategy changes with time. This block shows the same daily returns as exponential moving averages (EMA). One daily series is built for each strategy: the backtest block before 2026-06-10, then the paper block. The exponential half-life is 63 business days. The *EMA return* is the EMA of the daily return multiplied by 252 (percent per year, simple returns). The *EMA Sharpe ratio* is the EMA of the daily return divided by the EMA standard deviation, multiplied by \(\sqrt{252}\). The first 63 days are dropped (warm-up), so the series runs from 2021-04-07 to 2026-12-24 (1427 days). Figure [14](#fig:d14b) shows the two series; Table [91](#tab:d14ema) gives the mean EMA Sharpe ratio by calendar year (2021 starts after the warm-up; 2026 ends on 2026-12-24).

![EMA view (half-life 63 business days) of the book (HERC+PAMR, pink), bo8 (blue) and Bitcoin buy-and-hold (grey, dashed). Top: EMA return in percent per year. Bottom: EMA Sharpe ratio. Black dotted line: end of the backtest block and start of the paper block (2026-06-10); blue dotted line: freeze of bo8 (2026-10-25). The last value of each line is written at its right end.](fig_d14b)

<div id="tab:d14ema">

| Year                                                                | HERC+PAMR |       bo8 |       BTC |
| :------------------------------------------------------------------ | --------: | --------: | --------: |
| <span id="tab:d14ema" label="tab:d14ema">\[tab:d14ema\]</span> 2021 | \(+\)2.85 | \(+\)2.94 | \(+\)0.88 |
| 2022                                                                | \(-\)0.22 | \(+\)0.87 | \(-\)0.81 |
| 2023                                                                | \(+\)1.15 | \(+\)0.77 | \(+\)0.95 |
| 2024                                                                | \(+\)3.00 | \(+\)1.87 | \(+\)1.83 |
| 2025                                                                | \(+\)2.65 | \(+\)1.79 | \(+\)1.00 |
| 2026                                                                | \(+\)1.95 | \(-\)0.05 | \(-\)0.58 |

Mean EMA Sharpe ratio (half-life 63 business days) by calendar year, for the book (HERC+PAMR), bo8 and Bitcoin. 2021 starts on 2021-04-07 (after the warm-up); 2026 ends on 2026-12-24.

</div>

The EMA Sharpe ratio of the book is above that of Bitcoin on 92 % of the days, and that of bo8 on 71 % of the days; the book is above bo8 on 59 % of the days. The EMA Sharpe ratio is negative on 14 % of the days for the book, 12 % for bo8 and 33 % for Bitcoin. By year (Table [91](#tab:d14ema)): in 2022 the means are \(-\)0.22 for the book, \(+\)0.87 for bo8 and \(-\)0.81 for Bitcoin; bo8 is the one that held in 2022, because it is often out of the market. In 2024 and 2025 the book is the highest (\(+\)3.00 and \(+\)2.65). In 2026 the means are \(+\)1.95 for the book, \(-\)0.05 for bo8 and \(-\)0.58 for Bitcoin, but at the end (2026-12-24) the order is reversed: bo8 \(+\)1.22, the book \(-\)0.31 and Bitcoin \(-\)1.70.

*Caveats of the EMA view.* (a) bo8 is often out of the market, so its EMA standard deviation becomes small and one trade moves its EMA Sharpe ratio a lot (the vertical steps in the figure); its rise in 2026 comes from the trades of August and September, before its freeze. (b) The EMA curves before 2026-06-10 are backtests, not out of sample, with the same caveats as above in this study. (c) The half-life of 63 days is a display choice, not tuned. There is no test and nothing is ranked.

#### Doubts and controls.

*Is either backtest out of sample?* No. The rule of bo8 was chosen on these years, and the 8 coins were chosen in 2026 (study [4.1](#st:D01-pit-universe) measures the effect of such a choice on the breakout). The stock universe of the book was also chosen in 2026, and quant\_crypto’s own repeated searches of its hyperparameters did not pass its deflated-Sharpe gate. *Were the hyperparameters of the book selected on data that the backtest covers?* Yes, according to quant\_crypto (quoted from its `research/sweep_strategy.py`, not measured here). The hyperparameters of the book (trial\_0097) were selected by an Optuna sweep whose score is \(\text{mean OOS fold Sharpe} + 0.5\,\text{holdout Sharpe} - 0.5\,\text{fold std} + 0.3\,\text{bear-fold Sharpe} - \text{overfit penalty}\) (function `_robust_score`), and the holdout starts on 2025-01-01. The holdout Sharpe ratio of 2.57 quoted by quant\_crypto therefore entered the selection and is not out of sample. The stock universe was changed on 2026-06-09 (SPY replaced by ITA and HON) with the hyperparameters kept. *What does the return of the book come from?* According to the return attribution of quant\_crypto itself (its `portfolio_management/VERDICTS.md` of 2026-07-23, quoted, not measured here), an equal-weight portfolio of the same 13 assets earns the same CAGR (38.8 % against \(+\)37.9 % for the book) with a larger drawdown (\(-\)42.7 % against \(-\)29.6 %) and a lower log-return Sharpe ratio (1.18 against 1.69). The contribution of HERC+PAMR is then risk control; the return comes mostly from the choice of assets, which was made in 2026. *Is the paper period evidence?* Only partly. Only the book after 2026-07-14 is genuine paper trading; the rows before it are not valid evidence according to quant\_crypto, and the block of 2026-06-10 is shown only for completeness. For bo8, the gain of the paper period comes from the trades of August and September, before its freeze on 2026-10-25, so it is not a forward score. The only period in which both strategies are out of sample is the last block, 42 days, in which bo8 is at \(-\)0.3 %, the book at \(-\)9.0 % and Bitcoin at \(-\)40.3 %; it is too short to say anything about either. *Are the stock prices real?* According to quant\_crypto (quoted from its `paper_trading/fetch.py` and `DEPLOYED_CONFIG.md`, not measured here), the prices are real but are those of the underlying stocks and ETFs, not of the tokens that would be traded: they come from yfinance, adjusted for dividends and splits (`auto_adjust=True`), and the crypto legs come from Binance daily klines. The xStocks tokens did not exist for most of the backtest (launched in 2025) and they pay no dividends, so the adjusted prices slightly overstate the return by the dividend yield of the underlying, as `DEPLOYED_CONFIG.md` says. The premium or discount of the token and its spread are not modelled; the backtest charges a flat cost of 0.1 % per trade. The paper ledger uses the same prices: no order is placed and no token price is recorded, so the paper period is a simulation on real prices. *Why do the two Sharpe ratios of Bitcoin differ?* The log-return Sharpe ratio penalises a volatile asset (0.50 on simple returns, 0.21 on log returns for Bitcoin; 1.78 against 1.69 for the book). Both are given; neither changes the order of the three series. *Are annualised figures on the short blocks meaningful?* No. The paper block has 127 days and the last block 42; the CAGR and the Sharpe ratio of the table on these blocks are shown for completeness and should not be quoted. *Are the two strategies comparable?* Only loosely. The book holds stocks and ETFs with a rebalance about every 22 trading days; bo8 is long crypto only when its breakout signal is on and is in cash otherwise, so it is often out of the market. The conventions of dates differ (00:00 UTC pricing for the crypto legs of the book, UTC days of bo8 mapped onto them); the cost assumptions of quant\_crypto were not examined here. *Would a combination work?* Not tested. A daily correlation of 0.29 in the backtest does not say that a mix improves either strategy out of sample, and a combination would be a new trial.

#### What we got wrong.

Nothing found in the procedure. The first reading of the paper period (bo8 at \(+\)18.2 % against the book at \(-\)9.0 %) is the one that is easy to over-read; the controls above show that it contains little forward information.

#### Decision.

No information; nothing frozen, no rule changed. Files: `results/herc_bo8.json`, `results/herc_bo8_curves.csv`, `results/herc_bo8_ema.json`, `results/herc_bo8_ema.csv` (script `ema_herc_bo8.py`, reads `herc_bo8_curves.csv`), figures `fig_d14.pdf` and `fig_d14b.pdf`.

#### Open.

A longer forward period of both strategies after 2026-10-25; a refresh of the book’s ledger from quant\_crypto; and, only as a new pre-registered trial, a combination of the two.

## Forward tests and the forward procedure

**Verdict card.** Question: What do the six frozen forward tests show after the first 60 days, and is the procedure that downloads the data and scores them correct? Verdict: Frozen, no information yet (the pre-registered verdict of each rule is “inconclusive, keep collecting”). Forward trades on 2026-12-24: breakout on 8 coins 1 of 100, gate 0 kept of 100, the three sizing rules 0 of 200 each, top 50 0 of 200. A review of the procedure found four errors; all were fixed before any forward trade on the new universes and no baseline changed. Decision: Nothing accepted, nothing rejected, no threshold changed. The tests continue with one command, run every week by a timer. The time needed is long and is the main limit of this approach.

#### Question and why now.

Chapters A to D do not prove an edge on past data, so the only test that cannot be influenced by the choice of coins, parameters and period is the forward test: the rule is written down, fixed, and scored on trades that did not exist at the time of the freeze. Six rules are frozen. The owner asked for a review of the whole procedure before the first forward trades arrive, because an error in it would not be seen later. This record gives the state, the procedure, the review and the time that the tests need.

#### Data and protocol.

Table [92](#tab:d06rules) lists the six frozen rules (files `frozen_.json`, each written once by `frozen_.py –freeze` with the code hashes, the baselines and the verdict rule). The first two use the 8 spot coins of Part I; the three sizing rules use 50 perpetuals (study C02, C05, C10); the sixth is the frozen breakout on the point-in-time top 50 of study [4.1](#st:D01-pit-universe), with live perpetual data. In each case the rule is long only with fee 0.1 % per side and funding is not charged. A forward trade counts if its entry bar is at or after the freeze bar. The rules of acceptance and rejection are in Table [93](#tab:d06accept); for the sizing rules the gain is \(\sum (w-\bar w)\,r/n\), positive when the large weights fall on the better trades. The baselines of Table [94](#tab:d06base) were measured before each freeze and are the values the forward score is compared with.

<div id="tab:d06rules">

| Rule                                                                                        | Universe                                  | Freeze           |   Needed | Forward now |
| :------------------------------------------------------------------------------------------ | :---------------------------------------- | :--------------- | -------: | ----------: |
| <span id="tab:d06rules" label="tab:d06rules">\[tab:d06rules\]</span> Breakout, 8 spot coins | 8 spot coins                              | 2026-10-25 20:00 |      100 |           1 |
| Breakout with BTC 50-day gate                                                               | 8 spot coins                              | 2026-12-14 16:00 | 100 kept |      0 kept |
| Size by logistic model                                                                      | 50 perpetuals                             | 2026-12-23 16:00 |      200 |           0 |
| Size by model and volatility                                                                | 50 perpetuals                             | 2026-12-23 16:00 |      200 |           0 |
| Size by model, volatility and open interest                                                 | 50 perpetuals                             | 2026-12-23 16:00 |      200 |           0 |
| Breakout, point-in-time top 50                                                              | top 50 by volume, delisted coins included | 2026-12-24 16:00 |      200 |           0 |

The six frozen rules and their forward trades on 2026-12-24 (run of 2026-12-24 at 18:19). Times are UTC.

</div>

<div id="tab:d06accept">

| Rule                                                                                           | Accept if                                                                                                                                                             | Reject if                                                                         |
| :--------------------------------------------------------------------------------------------- | :-------------------------------------------------------------------------------------------------------------------------------------------------------------------- | :-------------------------------------------------------------------------------- |
| <span id="tab:d06accept" label="tab:d06accept">\[tab:d06accept\]</span> Breakout, 8 spot coins | mean\_net \(>\) 0 AND week-block bootstrap 5th pct \(>\) 0 AND p\_random \(<\) 0.05                                                                                   | n \(\ge\) 100 AND mean\_net \(\le\) 0                                             |
| Breakout with BTC 50-day gate                                                                  | mean\_kept \(>\) 0 AND week-block bootstrap 5th pct of kept \(>\) 0 AND p\_random\_kept \(<\) 0.05 AND mean\_kept \(>\) mean\_vetoed                                  | n\_kept \(\ge\) 100 AND (mean\_kept \(\le\) 0 OR mean\_kept \(\le\) mean\_vetoed) |
| Size by logistic model                                                                         | gain\_per\_trade \(>\) 0 AND week-block bootstrap 5th pct of gain\_per\_trade \(>\) 0 AND p\_shuffle \(<\) 0.05                                                       | n \(\ge\) 200 AND gain\_per\_trade \(\le\) 0                                      |
| Size by model and volatility                                                                   | gain\_both \(>\) 0 AND week-block bootstrap 5th pct of gain\_both \(>\) 0 AND p\_shuffle\_both \(<\) 0.05                                                             | n \(\ge\) 200 AND gain\_both \(\le\) 0                                            |
| Size by model, volatility and open interest                                                    | gain\_oi \(>\) 0 AND week-block bootstrap 5th pct of gain\_oi \(>\) 0 AND p\_shuffle\_oi \(<\) 0.05 AND gain\_oi \(>\) gain\_vol (the second rule) on the same trades | n \(\ge\) 200 AND (gain\_oi \(\le\) 0 OR gain\_oi \(\le\) gain\_vol)              |
| Breakout, point-in-time top 50                                                                 | mean\_net \(>\) 0 AND week-block bootstrap 5th pct \(>\) 0 AND p\_random \(<\) 0.05                                                                                   | n \(\ge\) 200 AND mean\_net \(\le\) 0                                             |

Pre-registered verdict rules, as written in the json files (sizes in trades). Between the two rules the verdict is “inconclusive, keep collecting”.

</div>

#### The procedure.

One command, `update_forward.py`, does everything (script header): (1) `fetch_pit_live.py` downloads the 4-hour bars of every listed USDT perpetual, about one light request per coin; (2) the new bars are copied into `data/perp4h`, the 50 perpetuals of the sizing rules, without a new request; (3) `fetch_klines.py` updates the 8 spot coins; (4) the six `frozen_.py` scripts score the forward trades, each appends a line to its own history file; (5) one line per rule and one market line are appended to `results/forward_summary.csv`. The market line gives the Bitcoin return since the first freeze and the share of recent days with Bitcoin above its 50-day mean, so that a long period without trades is explained at once. Politeness of the downloads: one connection, pause 0.25 s, and the program stops with exit code 2 on any HTTP 403, 418 or 429, with exit code 1 on another download error. A timer of the user session (systemd, Monday 09:00, `Persistent=true`) starts `run_forward_weekly.sh`; if the computer was off, the run is made at the next start, and the missed weeks are caught up because scores use bar times and not the date of the run. After an exit code 2 the wrapper writes a file `STOPPED` that blocks every later run until it is deleted by hand, so a rate limit is never retried automatically.

<div id="tab:d06base">

| Rule                                                                                     | Baseline                                                                                                                                                                            |
| :--------------------------------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| <span id="tab:d06base" label="tab:d06base">\[tab:d06base\]</span> Breakout, 8 spot coins | before 2026-02-28: 529 trades, mean \(+\)2.75 %, 5th pct \(+\)1.63 %. Seen window 2026-02-28 to freeze: 41 trades, mean \(+\)3.17 %, 5th pct \(-\)1.62 %                            |
| Breakout with BTC 50-day gate                                                            | since 2021: 321 kept trades, mean \(+\)3.23 %; 75 vetoed, mean \(-\)0.77 %                                                                                                          |
| Size by logistic model                                                                   | walk-forward 2022 to 2026, 1404 trades: Sharpe 1.02 equal, 1.16 sized; gain per trade \(+\)0.37 point, week-block \(p=0.003\)                                                       |
| Size by model and volatility                                                             | 1426 trades: Sharpe 0.97 equal, 1.23 with volatility; gain \(+\)0.70 point (model alone \(+\)0.37), 5th pct \(+\)0.20, \(p=0.013\)                                                  |
| Size by model, volatility and open interest                                              | walk-forward 2023 to 2026, 1213 trades: Sharpe 0.96 equal, 1.23 with the tilt; gain \(+\)1.03 point (volatility rule \(+\)0.70), 5th pct \(+\)0.16, \(p=0.026\)                     |
| Breakout, point-in-time top 50                                                           | 2020-02 to 2026-11: 2504 trades on 312 coins, mean \(+\)1.94 %, 5th pct \(+\)0.72 %, random \(p=0.00\). Since 2022: 1820 trades, mean \(+\)0.95 %, 5th pct \(-\)0.56 %, \(p=0.009\) |

Baselines measured before the freezes (net return per trade; 5th pct is the week-block bootstrap 5th percentile of the mean).

</div>

#### Review of the procedure.

The review verified that the copy of the trade logic for ended coins equals `breakout_events`, that all new USDT listings since November are tokenised stocks (excluded as intended, so the absence of new coins is expected), that the sizing rules read no funding, and that the live bars equal the archive bars for Bitcoin, Ethereum and Solana (relative difference zero). It found four errors, all in the new code and none in a frozen rule: (1) a coin that leaves the exchange list between two runs lost its last days, often the fall before the delisting; they are now read from the daily archive of data.binance.vision; (2) a coin was marked as ended from stale data alone, so one failed download could score an open trade early; “ended” now also needs a status other than TRADING; (3) the download of open interest used 12 threads and did not stop on HTTP 429; it now uses 3 threads, a pause of 0.25 s and stops on 403, 418 and 429 (the frozen script is run unchanged, two module attributes are replaced); (4) the lock after an error was written for any error; it is now written only for 403, 418 and 429. The same pass found that the monthly archive lacks the last partial month of four coins; none was in the top 50 in its last months and the baselines are unchanged to the fourth decimal.

*Two cases of delisting.* (a) 143 delisted perpetuals stay in the exchange list as SETTLING and Binance goes on publishing flat bars with zero volume at the last price (one coin has 4 011 such bars); a trade open at the delisting exits at that price, in the studies and in the forward tests alike, so nothing is hidden. (b) 29 coins leave the list and their bars stop; their open trade is scored at the last close with both fees. For the sizing tests, whose scripts are frozen and drop such a trade, `update_forward.py` gives a coin that ends after the sizing freeze flat bars at its last close (function `flat_bars`); the list is `data/perp4h/flat_extended.csv` and holds 0 coins today. Test, from the research log (no result file kept): a LINK trade cut ten bars after its entry is dropped without this step and scored \(+\)1.2508 % (the expected value) with it. The file `frozen_pit.json` was written again at 16:57 UTC (the field `frozen_at` reads 17:57, local time) with the same freeze time 2026-12-24 16:00, before the 16:00 bar had closed: no forward bar was seen, there were 0 forward trades and the baselines are identical. The two history lines of the first freeze (0 trades) are kept.

#### Results.

State of 2026-12-24, last bar 2026-12-24 12:00 UTC, 60 days after the first freeze. Breakout, 8 coins: 1 trade of 100 (LINK, entry 2026-12-18 16:00, \(-\)2.71 % net). Gate: 1 trade, vetoed, so 0 kept of 100 needed. Sizing rules and top 50: no trade. Market: Bitcoin \(-\)38.4 % since the first freeze and above its 50-day mean on 0 % of the last 30 days. Trades are rare in a falling market: Bitcoin is below its 50-day mean on almost all recent days, which closes the gate, and breakouts with a volume spike are rare. The history files agree with the summary file.

The top-50 rule on the baseline: 2 504 trades on 312 coins, mean \(+\)1.94 %, 5th percentile \(+\)0.72 %, random \(p=0.00\); the trades kept by the gate (Bitcoin above its 300-bar mean) are 1 867 with mean \(+\)3.00 %, the vetoed ones have \(-\)1.15 %. Since 2022 the same rule has 1 820 trades, mean \(+\)0.95 %, 5th percentile \(-\)0.56 % and \(p=0.009\). The criterion of the forward verdict needs a 5th percentile above zero, which fails on the recent period alone, so an ACCEPT at 200 trades is not likely even if the rule still works; this expectation was written in the log before any forward trade. December 2026 was seen before the freeze and is not scored: 12 trades, mean \(-\)2.77 %, all vetoed by the gate.

<div id="tab:d06time">

| Rule                                                                                     | Baseline trades | Window             | Per year | Needed | Months |
| :--------------------------------------------------------------------------------------- | :-------------- | :----------------- | -------: | -----: | -----: |
| <span id="tab:d06time" label="tab:d06time">\[tab:d06time\]</span> Breakout, 8 spot coins | 532 trades      | 2018-11 to 2026-12 |       66 |    100 |   18.3 |
| Breakout with BTC 50-day gate                                                            | 422 kept trades | 2018-11 to 2026-12 |       52 |    100 |   23.1 |
| Size by logistic model                                                                   | 1 404 trades    | 2022-01 to 2026-12 |      282 |    200 |    8.5 |
| Size by model and volatility                                                             | 1 426 trades    | 2022-01 to 2026-12 |      287 |    200 |    8.4 |
| Size by model, volatility and open interest                                              | 1 213 trades    | 2023-01 to 2026-12 |      305 |    200 |    7.9 |
| Breakout, point-in-time top 50                                                           | 2 504 trades    | 2020-02 to 2026-11 |      367 |    200 |    6.5 |

Time needed at the historical rate of trades (rate = trades of the baseline divided by the years of its window; the window starts are read from the names of the baseline keys, the ends from the freeze files).

</div>

#### Doubts and controls.

*Time.* Table [95](#tab:d06time): the 8-coin breakout needs about 18 months for 100 trades (an earlier estimate of four months in the log was wrong), the gate about 23 months for 100 kept trades (52 kept trades a year), the three sizing rules 7.9 to 8.5 months and the top 50 about 6.5 months. These are rates of the past; in a falling market the rates are lower. After 60 days the 8-coin rule has 1 trade where the historical rate gives 10.8: trades come in groups in rising markets, so the count of a short period says little, but the first verdict is far away. *Overlap of the universes.* The 50 perpetuals of the sizing rules and the top 50 share 14 of 50 coins on the freeze month, so the three sizing tests and the top-50 test are not independent samples; the 8 spot coins share 7 of 8 with the top 50 (missing: DOT) and none with the 50 perpetuals. A trade on the same coin and bar can be counted in two tests, and the result of one does not confirm the other. *Funding.* No forward score charges funding. Study [4.4](#st:D04-funding) found a mean of \(-\)0.007 point and a median of \(+\)0.119 point per trade on the point-in-time universe, which is small; it does not cover the sizing perpetuals, and a trade on a crashing coin can pay much more. *Power.* The forward test of the top 50 needs the 5th percentile above zero with 200 trades. With the spread of the trade returns since 2022 (standard deviation 28.0 %, dominated by a few extreme trades) and a normal approximation with independent trades, the mean would have to exceed about 3.26 %. The week-block bootstrap is wider than this approximation when trades come in groups, so the true requirement is probably higher; this is an approximation, not the result of the script. *Delisting.* Trades on coins that end are scored at the last close, which is not always a price at which one could sell; a flat bar series for a SETTLING coin assumes the exit at the last traded price.

#### What we got wrong.

The four errors above, found by this review and not by the tests. An estimate of the log (about four months for 100 trades of the 8-coin test) was wrong, the right order is 18 months. Records D01 to D05 say that five forward freezes are unchanged; the sixth freeze was made after they were written.

#### Decision.

Frozen, no information yet. No threshold, rule or baseline changed; the refreeze of `frozen_pit.json` kept the freeze time and happened before any forward bar existed. Files: `results/frozen_.json`, `results/frozen__history.csv`, `results/forward_summary.csv`.

#### Open.

What to do if a verdict stays inconclusive after 18 months or more: the rules fix no end date and no maximum waiting time, and changing a threshold after seeing the data would remove the value of the test. A decision rule for stopping, written now, is not made here. The funding of the forward trades; a common analysis of the overlapping tests; whether the top-50 test and the sizing tests should be combined into one verdict (not planned).

## Cumulative return of the frozen strategies against Bitcoin

**Verdict card.** Question: How does the cumulative return of the frozen breakout strategies compare with Bitcoin buy-and-hold on all data to 2026-12-24, the forward period included? Verdict: No information (a description, no criterion). On the 8 coins since 2019 the breakout has a CAGR of 30.5 % against 37.9 % for Bitcoin, with a drawdown of \(-\)21 % against \(-\)77 % and a Sharpe ratio of 1.79 against 0.84. Since 2022 Bitcoin gives 0.9 % a year and the breakout 16.5 %. In the forward period (from 2026-10-26) Bitcoin is at \(-\)39.7 % and the breakout at \(-\)0.3 %, because it was mostly out of the market. Decision: Nothing frozen, no rule changed. The curves summarise trades already studied; they are not a new test, and the forward period is too short and too quiet to say anything about the rule.

#### Question and why now.

The owner asked to see the frozen strategies as a cumulative return against Bitcoin, with the forward period on the same graph, because the market has fallen since the first freeze and the trade counts (study [4.13](#st:D06-forward)) say little about that.

#### Data and protocol.

Script `curves_vs_btc.py`, run after `update_forward.py`; nothing is refitted and the trades come from the frozen code. Five daily net-return series, from `curves_vs_btc.csv`: Bitcoin buy-and-hold; the frozen breakout on the 8 spot coins (equal weight \(1/8\) on each coin, cash when flat); the same with the frozen Bitcoin 50-day gate; the frozen breakout on the point-in-time top 50 (perpetuals, delisted coins included, weight \(1/50\) per eligible coin of the month, cash when flat); and the same with the Bitcoin 300-bar gate. Fee 0.1 % per side, funding not charged. A trade still open at the last bar is not counted. The 4-hour returns are summed into daily returns. The eight-coin series start in 2019-01 and the top-50 series in 2020-02. Statistics (recomputed here from the csv and checked against `curves_vs_btc.json` to \(10^{-9}\)): total return; CAGR with a year of 365 days over all calendar days of the window; Sharpe ratio of the daily returns times \(\sqrt{365}\); maximum drawdown of the daily curve. The forward window starts on 2026-10-26, the first full day after the first freeze (2026-10-25 20:00); it has 60 days.

#### Results.

Table [96](#tab:d07all) gives the two long windows and Figure [15](#fig:d07) the curves. *8 coins since 2019:* Bitcoin 37.9 % a year, drawdown \(-\)77 %, Sharpe 0.84; breakout 30.5 %, \(-\)21 %, 1.79; gated breakout 24.7 %, \(-\)12 %, 1.71. The breakout has a lower CAGR and a much smaller drawdown. *Top 50 since 2020-02:* equal weight 12.6 %, \(-\)22 %, 1.05; gated 17.2 %, \(-\)13 %, 1.56; Bitcoin on the same window \(+\)26.9 %, \(-\)77 %, 0.70. *Since 2022:* Bitcoin 0.9 % a year, 8-coin breakout 16.5 %, top 50 4.1 %, top 50 gated 10.0 % (8-coin gated: 17.3 %). The gate lowers the drawdown in both pairs (\(-\)21 % to \(-\)12 % for the 8 coins, \(-\)22 % to \(-\)13 % for the top 50). It raises the Sharpe ratio for the top 50 (1.05 to 1.56) and since 2022 for the 8 coins (1.21 to 1.42), but not on all data for the 8 coins (1.79 to 1.71); the gate of the 8 coins was frozen on 2026-12-14 16:00.

<div id="tab:d07all">

| Series                                                                          | Window                              |        CAGR | Sharpe | Max drawdown |        Total |
| :------------------------------------------------------------------------------ | :---------------------------------- | ----------: | -----: | -----------: | -----------: |
| <span id="tab:d07all" label="tab:d07all">\[tab:d07all\]</span> BTC buy-and-hold | all data (from 2019-01)             | \(+\)37.9 % |   0.84 |    \(-\)77 % | \(+\)1 205 % |
| BTC buy-and-hold                                                                | since 2022 (from 2022-01)           |  \(+\)0.9 % |   0.27 |    \(-\)67 % |     \(+\)5 % |
| BTC buy-and-hold                                                                | from 2020-02 (window of the top 50) | \(+\)26.9 % |   0.70 |    \(-\)77 % |   \(+\)417 % |
| Breakout, 8 coins                                                               | all data (from 2019-01)             | \(+\)30.5 % |   1.79 |    \(-\)21 % |   \(+\)740 % |
| Breakout, 8 coins                                                               | since 2022 (from 2022-01)           | \(+\)16.5 % |   1.21 |    \(-\)21 % |   \(+\)114 % |
| Breakout, 8 coins, 50-day gate                                                  | all data (from 2019-01)             | \(+\)24.7 % |   1.71 |    \(-\)12 % |   \(+\)483 % |
| Breakout, 8 coins, 50-day gate                                                  | since 2022 (from 2022-01)           | \(+\)17.3 % |   1.42 |    \(-\)12 % |   \(+\)121 % |
| Breakout, top 50                                                                | all data (from 2020-02)             | \(+\)12.6 % |   1.05 |    \(-\)22 % |   \(+\)126 % |
| Breakout, top 50                                                                | since 2022 (from 2022-01)           |  \(+\)4.1 % |   0.41 |    \(-\)22 % |    \(+\)22 % |
| Breakout, top 50, 300-bar gate                                                  | all data (from 2020-02)             | \(+\)17.2 % |   1.56 |    \(-\)13 % |   \(+\)199 % |
| Breakout, top 50, 300-bar gate                                                  | since 2022 (from 2022-01)           | \(+\)10.0 % |   1.03 |    \(-\)13 % |    \(+\)61 % |

Cumulative statistics of the five series (daily net returns, fees included, funding not charged). Max drawdown is the largest fall of the curve from its peak.

</div>

![Growth of 1 (log scale, top) and fall from the peak (bottom) for Bitcoin buy-and-hold (grey, dashed) and the four breakout series; the 8-coin series start in January 2019 and the top-50 series in February 2020, each at 1. Daily net returns, fees included, funding not charged. The shaded band is the forward period (from 2026-10-26).](fig_d07)

Forward period (Table [97](#tab:d07fwd)): Bitcoin \(-\)39.7 % with a maximum drawdown of \(-\)47 %. The 8-coin breakout \(-\)0.3 %: it had a position on 5 of the 60 days. Its gated version and the gated top-50 version are at zero because the gate stayed closed: their Sharpe ratio is not defined. The top-50 breakout is at \(-\)6.0 %, with a position on 51 days.

<div id="tab:d07fwd">

| Series                                                                          | Days | With position |       Total | Max drawdown |    Sharpe |
| :------------------------------------------------------------------------------ | ---: | ------------: | ----------: | -----------: | --------: |
| <span id="tab:d07fwd" label="tab:d07fwd">\[tab:d07fwd\]</span> BTC buy-and-hold |   60 |            60 | \(-\)39.7 % |  \(-\)47.0 % | \(-\)4.12 |
| Breakout, 8 coins                                                               |   60 |             5 |  \(-\)0.3 % |   \(-\)0.5 % | \(-\)2.25 |
| Breakout, 8 coins, 50-day gate                                                  |   60 |             0 |       0.0 % |        0.0 % |       n/a |
| Breakout, top 50                                                                |   60 |            51 |  \(-\)6.0 % |   \(-\)7.0 % | \(-\)4.23 |
| Breakout, top 50, 300-bar gate                                                  |   60 |             0 |       0.0 % |        0.0 % |       n/a |

Forward period, from 2026-10-26: days in the window, days with a position, total return, maximum drawdown and Sharpe ratio (daily). The annualised return is not shown, because it is not meaningful on 60 days.

</div>

#### Doubts and controls.

*Is the small forward loss a result?* No. The breakout lost little because it was mostly out of the market, which is what a rule with a trend gate is built to do, and the trade count shows it (study [4.13](#st:D06-forward)). The same logic held in the spot study of 2018 (D05). It does not show that the rule has an edge; a flat curve in a falling market is also the curve of cash. *Which part is really forward?* Only the 8-coin breakout was frozen at the start of the window. The 8-coin gate was frozen on 2026-12-14 16:00 and the top-50 rule on 2026-12-24 16:00, so the top-50 loss of \(-\)6.0 % comes from trades made before its own freeze and is not a forward score of that rule; the forward score of the top 50 is still 0 trades. *Survivorship.* The 8-coin series uses coins that were chosen in 2026 and are still listed, so it may look better than a series chosen in 2019; the top-50 series does not have this bias (D01), and it is the one with the lower return, 12.6 % against 30.5 % for the 8 coins; the difference of the windows (2020-02 against 2019-01) also contributes. *Funding and cost.* Funding is not charged in any series; for the top 50, D04 found a small mean cost and a median of \(+\)0.119 point per trade. Market impact is not modelled. *Basis of the Sharpe ratios.* Here the Sharpe ratio is computed on daily returns with \(\sqrt{365}\); other records use 4-hour returns (D01: 0.90 for the top-50 equal weight, against 1.05 here), so the ratios of different records must not be mixed. The CAGR here uses a year of 365 days on all calendar days of the window. The short report reads the same file (), so its numbers are identical to these. *Time in the market.* The 8-coin breakout has a position on 41 % of the 2 915 days and the top 50 on 83 %; a smaller drawdown than Bitcoin is partly the result of this smaller exposure (A10 and the short report compare Bitcoin scaled to the same risk).

#### What we got wrong.

Nothing found. A first version of the short report computed these numbers with another convention (first non-zero day, year of 365.25 days) and printed 30.9 % instead of 30.5 % for the 8-coin breakout; it now reads the same file as this record.

#### Decision.

No information; nothing frozen. Files: `results/curves_vs_btc.csv`, `results/curves_vs_btc.json`, figure `fig_d07.pdf`.

#### Open.

The same curves with funding charged; the comparison with Bitcoin scaled to the same exposure for the top-50 series; a refresh of the curves and the table after each weekly run (the numbers of this record are those of 2026-12-24).
