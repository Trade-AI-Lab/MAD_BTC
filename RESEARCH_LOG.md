# Research Log

A running log of changes to the MAD (Moving Average Distance) crypto research
codebase: what was added/fixed, what we learned, and what to try next.

---

## 2026-10-25 (late night) — One-parameter `dz` rule (+ volume) vs ML filter

`run_regime_study.py` extended. `dz` = z[t] - z[t-1] on the entry bar (size of the crossover jump). Rule:
keep the trade if `dz` exceeds the q-quantile of `dz` over the purged training trades only (q in 0.5/0.67/0.8);
`dz67&vol` additionally requires volume[t-1] > its 50-bar mean. Same 5-asset equal-weight walk-forward OOS from 2021,
0.1%/side. DSR below uses 36 trials (2 timeframes x 3 lookbacks x 6 rules, my count) on pooled trades.

4h Sharpe / max DD / DSR:

| lookback | base | gboost | dz>q67 | dz67&vol |
|---------:|------|--------|--------|----------|
| 5  | 0.04 / -57% / 0.04 | 0.94 / -15% / 0.38 | 1.11 / -29% / 0.91 | **1.44 / -21% / 0.98** |
| 10 | 0.24 / -46% / 0.15 | 1.05 / -13% / 0.26 | 0.78 / -29% / 0.59 | 1.07 / -21% / 0.79 |
| 20 | 0.81 / -50% / 0.66 | 0.58 / -23% / 0.14 | 1.05 / -30% / 0.74 | 0.99 / -27% / 0.59 |

- **A one-parameter rule matches or beats the ML model on Sharpe**, with 79-423 trades instead of 53-100 and
  40-47% time in market. Drop-the-model criterion from the previous entry is met: gboost is not needed.
- Beats random vetoes of equal size on Sharpe at 4h: 100% / 98% / 92% (lb5/10/20, q67). Week-block bootstrap
  P(Sharpe > base) 1.00 / 0.97 / 0.85.
- **Drawdown is the weak spot.** `dz` filters keep more exposure than gboost, and their drawdown (-21% to -30%)
  is no better than random vetoes at lb10/lb20 (beats 54% / 30%); only lb5 clearly beats random on max DD
  (78%; 92% with volume). The ML model's smaller DD (-13% to -15%) came from being invested 16-28% of the time.
- **Only 4h lb5 `dz67&vol` clears the DSR bar (0.98 vs 0.95)**, and DSR is optimistic here: pooled trades
  overlap across coins and the trial count is my estimate. lb10 0.79, lb20 0.59.
- **1h fails**: lb5 Sharpe -1.06 -> -0.17/-0.22, lb10 -0.33 -> -0.22/-0.17, all negative, DSR <= 0.01. At lb10 the
  rule is no better than random vetoes (55th percentile Sharpe; drawdown worse than random). Fees dominate at 1h.
- 4h lb20 volume add-on does not help (0.99 vs 1.05 for `dz` alone): the volume gain is lb5/lb10 only.

Verdict: first filter in this project with a DSR near the bar, and it is a single rule, not a model. Still not
validated: one OOS path, same data used to pick lb5 4h as the headline, overlapping assets.

### Correction (same night): the DSR 0.98 does not survive a cluster-aware check

DSR recomputed on weekly returns of the equal-weight portfolio (n = 248-258 weeks, so no cross-asset overlap):

| 4h lookback | rule | trials 36 | trials 100 | trials 300 |
|---|---|---|---|---|
| 5  | dz67&vol | 0.75 | 0.58 | 0.40 |
| 10 | dz67&vol | 0.55 | 0.38 | 0.24 |
| 20 | dz>q67   | 0.49 | 0.33 | 0.20 |

The trade-level 0.98 was inflated by pooling overlapping trades (it treated ~320 correlated trades as independent).
Honest status: no filter passes the 0.95 gate; best is 0.75 at the 36-trial count, and I have run more than 36
configurations in this thread (more like 100). The Sharpe lift over the base rule and over random vetoes is
real in this sample, but "significant after multiple testing" is not established.

### Replication on SOL / XRP / LINK (4h rebuilt from 1h) and cumulative returns

`resample_4h.py` rebuilds 4h from the 1h pickles (checked on BTC: open exact, close within 0.36%, volume up to
18% off in the worst bar). Same rules and settings, models refit walk-forward on the new assets only. This is a
new-asset test, not a new-time test: the coins are correlated with the original five and the period overlaps.
Chart: `src/meta_labeling/cumulative_returns.png` (`plot_cumulative.py`, series in `series_*.csv`).

Sharpe, 4h, new assets (base / dz>q67 / dz67&vol / gboost):

| lookback | base | dz>q67 | dz67&vol | gboost | weekly DSR dz67&vol (36 / 100 trials) |
|---------:|-----:|-------:|---------:|-------:|------:|
| 5  | 0.43 | 0.23 | **-0.07** | -0.37 | 0.01 / 0.00 |
| 10 | 0.64 | 0.94 | 1.04 | 0.76 | 0.38 / 0.23 |
| 20 | 0.75 | 1.35 | 1.39 | 1.06 | 0.65 / 0.47 |

- **The headline did not replicate.** lb5 + volume (Sharpe 1.44, DSR 0.98 in-sample) is *worse than the plain
  rule* on the new assets (-0.07 vs 0.43), and gboost is negative there too. lb10 and lb20 do replicate in
  direction (dz rules beat base), with lb20 the strongest, the opposite of the original ordering.
- Reading: a `dz` filter helps in 4 of 6 (lookback x asset-set) cells and hurts in 1 clearly (lb5 new assets),
  and lb20 on the original assets was flat. The effect size is not stable across lookbacks. No weekly DSR is
  above 0.65.
- Cumulative growth of $1 (original five, lb5): all trades 0.77, gboost 1.47, dz 3.11, dz+volume 3.89,
  buy & hold 0.73. New assets, lb20: all trades 2.59, dz 5.20, dz+volume 5.20, buy & hold 1.42.
- Drawdown on the new assets is not reliably lower than the plain rule for `dz` filters (lb10 -41% vs -44%,
  lb20 -32% vs -44%, lb5 -30% vs -58%), but those are exposure effects as before.

Status: the filter is a plausible idea with mixed replication, not a validated strategy. Stop here unless a
genuinely new-time test (data after 2026-02) becomes available.

### Per-asset comparison vs buy & hold (`run_per_asset.py`, `per_asset.png`, `per_asset.csv`)

Rule = `dz` above the 0.67-quantile of earlier pooled trades AND volume above its 50-bar mean, 4h, lookback 5 and 10,
8 assets, walk-forward OOS from Sep 2021, 0.1%/side. **Data caveat: the 4h files for BNB, ADA and DOT end
2024-05-27 (others 2026-02-27), so their windows are shorter and not comparable with the other five.** This also
means the earlier 5-asset equal-weight results stopped including ADA/DOT after May 2024.

Growth of $1 (Sharpe, max DD) per asset:

| asset | buy & hold | rule lb5 | rule lb10 |
|-------|-----------|----------|-----------|
| BTC  | 1.52 (0.44, -77%) | **2.14** (0.87, -28%) | 1.19 (0.29, -38%) |
| ETH  | 0.65 (0.20, -81%) | **3.92** (1.20, -32%) | 1.60 (0.54, -43%) |
| BNB* | 1.76 (0.65, -72%) | 2.77 (1.42, -27%) | **3.13** (1.51, -27%) |
| ADA* | 0.21 (-0.30, -90%) | **1.13** (0.31, -41%) | 0.99 (0.18, -44%) |
| DOT* | 0.26 (-0.17, -93%) | 0.93 (0.10, -55%) | **2.30** (0.93, -33%) |
| SOL  | 0.61 (0.38, -97%) | 0.89 (0.10, -51%) | **6.56** (1.12, -53%) |
| XRP  | 1.44 (0.51, -78%) | 0.64 (-0.15, -56%) | **1.57** (0.44, -55%) |
| LINK | 0.36 (0.20, -87%) | 0.39 (-0.49, -67%) | **0.71** (0.00, -51%) |

- Final value beats buy & hold in 7/8 assets at lb5 (not XRP) and 7/8 at lb10 (not BTC).
- Sharpe beats buy & hold in only 5/8 at each lookback: lb5 fails on SOL, XRP, LINK; lb10 fails on BTC, XRP, LINK.
  Where it wins on final value but not Sharpe (SOL lb5, LINK lb5) it is mostly avoiding a crash, not earning.
- Drawdown is smaller than buy & hold on all 8 (28-67% vs 72-97%), but the rule is invested only 13-24% of the
  time, so this is mostly exposure.
- The lookbacks disagree per asset: lb5 is best on BTC/ETH/ADA, lb10 on BNB/DOT/SOL/XRP/LINK (SOL lb5 0.89 vs lb10
  6.56 on one asset, and lb10 SOL is a single-regime run-up from 2023). No lookback wins everywhere, consistent
  with the earlier instability finding. LINK is negative or flat in both.

### Next
- [x] (done above, new assets) Frozen test: fix q=0.67 + volume rule at 4h lb5/lb10 on data not used so far (post-2024 only for the quantile
      refit; SOL/XRP/LINK 4h; or a different exchange).
- [ ] Cluster-aware DSR/bootstrap (calendar-week blocks across assets) to replace the optimistic pooled DSR.
- [ ] Risk-targeted sizing to compare drawdown at equal exposure.

---

## 2026-10-25 (night) — Regime filter vs ML filter on a portfolio equity curve

`run_regime_study.py` (equity curve, drawdown, week-block bootstrap, random-veto control) and
`feature_importance.py`. Long-only MAD entries on BTC/ETH/BNB/ADA/DOT, equal weight, 0.1%/side, walk-forward
OOS from 2021 (buy & hold: Sharpe ~0.2-0.3, max DD -80%). Compared: all trades, fixed ADX>25 rule, fixed
"vol above its 500-bar median" rule, walk-forward gradient boosting (p>=0.5), gboost AND ADX.

| 4h | Sharpe base | Sharpe gboost | maxDD base | maxDD gboost | time in market gboost |
|----|------------:|--------------:|-----------:|-------------:|----------------------:|
| lb5  | 0.04 | 0.94 | -57% | -15% | 16% |
| lb10 | 0.24 | 1.05 | -46% | -13% | 28% |
| lb20 | 0.81 | 0.58 | -50% | -23% | 24% |

- **Simple regime rules do not reproduce the ML filter.** ADX>25 and the vol rule cut drawdown but do not
  lift Sharpe (4h lb5: -0.41 and -0.42 vs base 0.04). The earlier reading "gboost = a regime filter" is not
  supported by these two rules.
- **Most of the drawdown reduction is just lower exposure.** Random vetoes keeping the same number of trades
  have median max DD -16% (lb5) / -19% (lb10) vs gboost -14% / -13%: gboost beats 68% / 88% of random
  vetoes on drawdown. The Sharpe gain is not exposure: gboost beats 99% of random vetoes on Sharpe at both
  lb5 and lb10 (random median -0.05 / 0.16). Week-block bootstrap: P(Sharpe > base) 0.96 / 0.99.
- **Not robust across settings:** 4h lb20 gboost is worse than base on Sharpe (0.58 vs 0.81); 1h gboost keeps
  2-7% of trades and earns ~0 (Sharpe 0.05 / -0.05, drawdown small only because it is almost never invested).
  gboost AND ADX has the best Sharpe/Calmar in 4h lb10 and lb20 (1.27 / 1.10) but on 16-22 trades.
- **What the model uses** (permutation importance, AUC 0.59-0.63 on the last 30%): `dz` (how far z jumped on the
  entry bar, i.e. breakout speed) first, then `vol_ratio` (volume vs its 50-bar mean) and `z`. Realised-vol and
  ADX features rank low. So it prefers sharp, high-volume crossovers, not a trending/high-vol regime.

Caveats: one OOS path; the 4h lb5/lb10 cells were singled out after the earlier pooled run (selection bias,
DSR was 0.80 and 0.44); assets overlap in time; trade counts are 94-100. Not a validated strategy.

### Next on this thread
- [ ] Rule from the finding: 1-parameter filter on entry-bar `dz` (and volume ratio) instead of ML. If it matches
      gboost, drop the model.
- [ ] Freeze gboost (4h, lb5/lb10) trained on <=2023 and score 2024+ untouched; add SOL/XRP/LINK 4h data.
- [ ] Risk-targeted sizing (vol-scaled, probability-scaled) for the filtered trades; report DD at equal exposure.

### Frozen breakout vs buy & hold in the years buy & hold lost (`run_bh_lost.py`)
Full-history asset-years (65 full calendar years across 8 assets): buy & hold lost in 32. In those 32 the frozen rule made
+7.6% on average (median +8.3%, positive in 62%) against -42.0% for buy & hold, and beat it in all 32. By year: 2018 rule -8.6% vs
-54.5%, 2019 +20.5% vs -21.8%, 2022 -1.1% vs -71.7%, 2025 +20.2% vs -33.7%, 2026 +9.2% vs -22.2%. Pooled equal-weight: 2022 rule
+0.6% vs -73.4%, 2025 +15.8% vs -28.1%, 2026 (to Oct) +9.8% vs -20.4%. In the 33 asset-years where buy & hold gained, the rule beat it
in only 9% (mean +48% vs +572%: it keeps ~10% exposure). Bars where an asset sits >40% below its peak are 70% of all bars: annualised
mean return there is -11.7% for buy & hold and +14.8% for the rule. Weak spots: 2018 and the worst single asset-years
(ADA 2018 -34%, DOT 2025 -20%, SOL 2022 -12%) still lose, just far less than buy & hold. Summary: the rule is a bear-market and
sideways-market earner and a bull-market laggard; this is what a ~10%-exposure breakout overlay should look like.

---

## 2026-10-25 (cleanup) — Repo tidy

Deleted the untracked `experience/` folder (1.0 GB of per-trade files from the old optimiser runs; regenerated by the optimiser if ever needed) and removed the abandoned neural classifier
(`src/classifier_ai`, `model/`, `checkpoints/`). Their last version is in git history at commit `8ee6bf5`. Generated outputs of the meta-labeling work moved to
`src/meta_labeling/results/` (the stale per-asset pickle and the pre-refresh duplicate regime CSVs were deleted). `.gitignore` excluded every `*.json`, so the frozen-rule record
(`frozen_breakout.json`, `frozen_rule.json`) had never been committed; it is now tracked. `run_breakout.py` and `run_meta.py` changed only in the output path of one `to_csv` call, so the
code hashes in `frozen_breakout.json` were refreshed (the freeze-time hashes are kept in `code_sha_at_freeze`). Git history was not rewritten (.git is 339 MB). README rewritten for the current state.
Paths in earlier log entries (`src/meta_labeling/<file>.csv`) now live under `src/meta_labeling/results/`.

---

## 2026-10-25 (report) — Full written report

`report/2026-10-25/mad_btc_report.pdf` (source `mad_btc_report.tex`, tables built by `build_tables.py` from the study outputs, figures in
`figures/`). It documents the data and conventions, every metric (CAGR, Sharpe, max drawdown, exposure, Deflated Sharpe, random-entry p, week-block
bootstrap), how each strategy is computed (MAD, meta-labeling, dz rule, ensemble, breakout, with a worked trade), the results per strategy and
per coin (CAGR, Sharpe, drawdown, exposure, trades, year by year), the frozen rule and its pre-registered verdict, the corrections made along the
way, and consistency with herc_llm's KEPT.md / CLOSED #24, #26 (recommended status: watch-only).

---

## 2026-10-25 (freeze) — Breakout rule k=12, H=24, volume spike FROZEN

`src/meta_labeling/frozen_breakout.py`, spec in `frozen_breakout.json`, scores appended to
`frozen_breakout_history.csv`. Rule: first cross of zb>2.0 (12-bar return / (sigma_1bar over 100 bars * sqrt 12)), volume[t-1]
> 1.5x its 50-bar mean, long at the next open, 24-bar hold, 0.1%/side, no overlap per asset, same 8 assets. Code hashes
(run_breakout.py, core.py, run_meta.py) are stored; the script warns if they change. Forward scoring starts at entries on/after
**2026-10-25 20:00** (first bar after the last downloaded one). Nothing before that counts as forward.

Baselines stored at freeze: dev (entries before 2026-02-28) n=529, +2.75%/trade, win 58%, 8/8 assets positive, bootstrap
5th pct +1.6%, p_random 0.00. Seen window 2026-02-28 -> freeze: n=41, +3.17%, win 59%, 7/8 assets, bootstrap 5th pct
-1.6%, p_random 0.04 (this window was looked at while choosing the rule, so it is NOT out of sample).

Pre-registered verdict: wait for >= 100 forward trades (about 20 months at ~5 trades/month: the rule is selective).
ACCEPT if mean net > 0 AND week-block bootstrap 5th percentile > 0 AND p_random < 0.05; REJECT if n >= 100 and mean net <= 0;
otherwise inconclusive. First re-score (0 forward trades, nothing to score yet): inconclusive.

To re-score: `python src/meta_labeling/frozen_breakout.py` (fetches via `fetch_klines.py` first when run by hand:
`python src/meta_labeling/fetch_klines.py BTCUSDT ETHUSDT BNBUSDT ADAUSDT DOTUSDT SOLUSDT XRPUSDT LINKUSDT`).

---

## 2026-10-25 (follow-up round) — lookback ensemble, exposure-matched drawdown, MAD-free breakout, frozen forward test

New code: `core.py` (shared), `fetch_klines.py`, `run_ensemble.py`, `run_frozen.py`, `run_breakout.py`,
`run_breakout_checks.py`. **Data fixed:** `fetch_klines.py` appended closed 4h bars from the public Binance klines
endpoint to all 8 assets through 2026-10-25 (BNB/ADA/DOT gap 2024-05 -> now filled; originals backed up in
`data/backup_4h/`, data/ is gitignored). Everything below uses data through 2026-10-25.

### 1. Lookback ensemble (rule = dz>q67 & volume>mean50, lookbacks 5/10/20 as equal-capital sleeves)
Walk-forward OOS from 2022-06, 8 assets. Sharpe beats buy & hold on 6/8 assets for the ensemble vs 5/4/5 for lb5/10/20
alone; the across-asset spread of Sharpe falls from 0.67 (lb5) to 0.42 (ensemble). Pooled portfolio: ensemble Sharpe 1.16,
DD -27%, $1 -> 2.34 vs buy & hold 0.59, -69%, 2.13. Weekly DSR (12 trials) 0.70. So averaging does smooth the per-asset
swings, but the result is still below the 0.95 bar.

### 2. Exposure-matched drawdown: the drawdown cut is NOT edge
Rule ensemble is invested 19% of the time. Buy & hold scaled to 19% has DD -19% (rule: -27%); all-trades ensemble scaled to
the same exposure has DD -26%. A vol-managed buy & hold at 19% average exposure has Sharpe 0.45, DD -19%.
The rule's value is return per unit of exposure (ann 21.5% vs 6.6% for scaled buy & hold, Sharpe 1.16 vs 0.59),
not lower drawdown. Earlier "lower drawdown" claims should be read as exposure.

### 3. Frozen forward test (rule fixed on trades closed before 2026-02-28; thresholds in `frozen_rule.json`)
Entries 2026-02-28 -> 2026-10-25, 8 assets: all MAD trades have mean net -0.23% to -0.36% per trade; the rule keeps 106/64/33
trades (lb5/10/20) at +0.19% / +0.04% / -0.15%. Pooled ensemble: Sharpe 0.13, DD -9.7%, $1 -> 1.006, vs buy & hold
0.45, -33.5%, 1.068 and all-trades ensemble -0.39, -25%, 0.90. The filter improves on the unfiltered MAD rule (in 2 of 3
lookbacks) but does not beat buy & hold on return in this window. Eight months, ~200 trades: weak evidence either way.

### 4. MAD-free breakout (the new finding)
Event: first bar where a volatility-scaled k-bar return exceeds 2.0 (zb = log-return over k bars / (sigma_1bar * sqrt(k)),
sigma over 100 bars), entered at the next open, optional volume spike (volume[t-1] > 1.5x its 50-bar mean), held H bars, long
only, 0.1%/side, no overlap. Grid fixed in advance: k in {6,12} x H in {6,12,24} x volume {no,yes} = 12 variants, 8 assets,
2018-2026, no fitting. Control: random entries with the same count and hold per asset.

- Mean net return per trade is positive in all 12 variants, 0.4% to 2.8%, and beats 1000 random-entry draws in every
  case (p ~ 0). Volume spike adds a little (e.g. k6 H12: 1.15% -> 1.45%; k12 H24: 2.67% -> 2.78%).
- Best two: k6/H12/volume (n=924, +1.45%/trade, portfolio Sharpe 1.33, DD -22%, 8% exposure) and k12/H24/volume
  (n=570, +2.78%, Sharpe 1.41, DD -21%, 10% exposure). Equal-weight buy & hold over the same span: Sharpe 0.88, DD -83%.
- Robustness (both variants): positive on all 8 assets; positive in 7-8 of 9 calendar years (weak: 2018, 2022, and k6 in
  2025-26); still positive with 0.2%/side fees (+1.25% / +2.57%); week-block bootstrap 95% interval of mean net per
  trade [+0.9%, +2.0%] and [+1.7%, +3.8%]; MATIC (renamed/delisted, not a survivor) +3.8% / +7.7%, p 0.02-0.03.
- Weekly-portfolio DSR (12 / 100 / 300 trials): k6/H12/vol 0.99 / 0.91 / 0.82; k12/H24/vol 0.997 / 0.956 / 0.90.
  First signal in this project that clears the gate at its own grid size and nearly so at 100 trials.
- Forward window (entries after 2026-02-28, never used): k=12 variants positive (+1.1% to +3.2%/trade, 7 of 8 assets
  positive, n 41-47 for the volume versions); k=6 variants are flat to negative (-0.3% to +0.1%, 3-5 of 8 assets).
  So the slower (k=12, H=24) version holds up forward, the faster one does not.

Caveats: long-only crypto 2018-2026 is bull-dominated (the random-entry control removes drift per asset but not regime);
survivorship (7 of 8 assets survived; MATIC helps but is one asset); the forward window is 8 months; events cluster across
coins in time (the weekly-portfolio DSR and the week-block bootstrap account for that); the 12-variant grid was chosen by
me, so the 12-trial count is a lower bound for the whole project (100+ trials is the honest sensitivity).

Verdict: the breakout, not the MAD crossover, is where the signal was. MAD itself remains a weak base (log above); the dz
filter was partly picking out fast, high-volume moves. This is a hypothesis worth a clean out-of-sample test, not a validated
strategy.

### Next
- [ ] Keep `frozen_rule.json` and a frozen version of k12/H24/volume; re-run `fetch_klines.py` + `run_breakout_checks.py`
      every few weeks and score only newer entries.
- [ ] Add short side / market-state gate (BTC trend) and a volatility-based exit instead of fixed H; compare at equal exposure.
- [ ] Test on other venues/assets not in this set (more delisted coins; futures) and on 1h with higher fees.
- [ ] Portfolio sizing: fixed-risk per trade (vol-scaled) across overlapping signals.

---

## 2026-10-25 (later) — Meta-labeling iteration 2: pooled model + permutation control, END OF THREAD

`src/meta_labeling/run_meta_pooled.py`. One model per timeframe trained on events pooled over 5 assets
(BTC/ETH/BNB/ADA/DOT), time-ordered, purged by timestamp (2-day embargo), lookbacks 5/10/20, 33 cells,
DSR with 18 trials/timeframe, plus a permutation control (random veto with the same keep count, 2000 draws).

- 1h: nothing. Best DSR 0.27, permutation p-values scattered around 0.5 (noise).
- 4h gradient boosting is the only hint: lb5 thr0.5 keeps 94 of 1185 trades, mean +2.6% vs +0.07%,
  permutation p<0.001, DSR 0.80; lb10 thr0.5 mean +3.2% vs +0.55%, p=0.015, DSR 0.44. 7 of 33 cells have
  p<0.05 (about 2 expected by chance), all but one in 4h gboost.
- Still fails the 0.95 bar, and the hint looks fragile: kept-trade median is negative (-0.9%/-1.8%), win rate
  30-43%, mean falls to +1.0-1.5% without the top 3 trades, 2021 contributes most of lb5's mean, and the
  5 coins' events overlap in time so the 94 kept trades are not independent (DSR is optimistic).
  Mean is positive in every asset, which is the only robust-looking part.
- Reading: the model plausibly selects high-volatility trend regimes where the rare large winners occur,
  not better entries. That is a regime filter, not an entry-timing skill.

Verdict: the ML filter does not rescue MAD under the DSR gate. Thread ended.

### What could still be studied
- [ ] Confirm or kill the 4h gboost hint with data it has not seen: refit on 2018-2023 only, freeze, and
      score the untouched post-2024 period; or fetch more 4h assets (SOL, XRP, LINK exist at 1h only).
- [ ] Cluster-aware inference: block-bootstrap by calendar week across assets, since pooled events overlap.
- [ ] Combinatorial purged CV (CPCV) to get a distribution of OOS Sharpe rather than one path.
- [ ] Test the "regime filter" reading directly: replace the model with a rule on the top features
      (realised-vol percentile, ADX) and compare; if a 1-parameter rule matches gboost, drop ML.
- [ ] Different label: triple-barrier (profit/stop/time) and a regression on trade return instead of
      win/lose, since MAD's payoff is a few big winners (median negative, mean positive).
- [ ] Position sizing from the predicted probability (bet sizing, AFML ch.10) instead of a binary veto.
- [ ] Cross-asset/macro features (BTC dominance, funding rate, open interest, BTC regime for alts);
      none of these are in the OHLCV files.
- [ ] Fix `src/classifier_ai` (argmax on sigmoid, shuffled split) only if a sequence model is wanted;
      with 100-1000 trades per timeframe a TSMixer is not supported by the sample size.

---

## 2026-10-25 — Meta-labeling on vol-normalised MAD (ML filter): negative

`src/meta_labeling/run_meta.py`. Primary rule: long on z-cross above 0, exit on cross below, 0.1%/side.
Secondary model (logreg, HistGradientBoosting) predicts net-profitable trade from entry-time features
(z, dz, ADX, realised vol, returns, volume, hour, gap). Expanding walk-forward on trades, training trades
purged if not closed (+10-bar embargo) before the first test entry. BTC/ETH/BNB pooled, 1h and 4h,
lookbacks 5/10/20/40, thresholds 0.5/0.55/0.6; DSR with 24 trials per timeframe.

Result: best DSR 0.20 (bar 0.95). OOS kept-trade counts are 3-140 per cell. No cell is consistently better
than the unfiltered rule; the few with higher mean (4h gboost lb10: +7.9% vs +1.5%) have kurtosis 40-60,
i.e. a handful of outlier trades. TSMixer was not run: it only earns a place if gboost beats the rule.

Note on `src/classifier_ai`: it does not find entry points. It labels every bar where the rule is already
long by whether close rises over n_forward bars, with a random (shuffled) train/val split, and
`validation_step` takes argmax over a single sigmoid output, so val predictions are always 0.

---

## PROJECT CLOSED — 2026-06-06

**Status: closed. Negative result, fully documented.**

**Question:** can MAD (Moving Average Distance) be a wealthy/robust standalone
crypto trading strategy?

**Answer: No.** Every variant tried — plain MAD, neutral-band (hysteresis),
ADX-regime-gated, and a volatility-normalised single-parameter version designed
specifically to minimise overfitting — failed proper out-of-sample validation.
The Deflated Sharpe Ratio (Bailey & López de Prado) of the best configuration in
each study was < 0.36 everywhere (significance bar 0.95): after correcting for
the number of parameter searches, the returns are indistinguishable from noise.

**Why it's a *successful* project despite the negative result:**
- The research question is now answered rigorously, not abandoned ambiguously.
- It produced a reusable, honest validation stack: full-span walk-forward
  (2019–2026), consistency-penalised objective, trade-spacing-corrected Sharpe,
  and a Deflated Sharpe gate. (`deflated_sharpe_ratio` in
  `multi_optimiser_momentum_strategy.py` is the one piece worth porting
  elsewhere.)
- It confirmed the right *form* for any future momentum signal
  (volatility-normalisation), even though MAD itself is too weak to use it.

**What NOT to do next:** do not fold MAD into the `quant_crypto` HRP+PAMR
pipeline as a sleeve — the DSR evidence says it adds noise, not decorrelated
signal. The robust-portfolio direction (HRP + mean-reversion ensemble) already
exists in `quant_crypto` and should be pursued there, not rebuilt here.

This repository is archived. The dated entries below are the chronology of how
the verdict was reached.

---

## 2026-06-06 (late) — Vol-normalised 1-param MAD + Deflated Sharpe verdict

### Motivation (literature)

The recurring failure mode is that classic MAD needs a *different* (x, y,
ratio_method) per asset — the raw ratio is not scale-invariant, so the optimiser
refits noise per market. Two well-known remedies (López de Prado; Bailey;
Moskowitz/Ooi/Pedersen 2012; Harvey et al. 2018):

1. **Volatility-normalise the signal** so one rule transfers across assets.
2. **Reduce free parameters** — the False Strategy Theorem says the expected max
   Sharpe of N noise strategies grows like sqrt(2 ln N); fewer params/trials =
   smaller selection bias.

### What was built

- `indicator_momentum.vol_normalized_mad`: `z = (EMA_x/EMA_y - 1)/sigma`, a
  dimensionless MAD in volatility units.
- `vol_momentum_strategy` (+ optimiser, `vol` CLI variant): collapses 3
  hyperparameters to **ONE** (`lookback`; long window fixed at `4*lookback`,
  EMA fixed, threshold theta=1.0 fixed). Buy when z crosses +theta, sell at
  -theta — a built-in neutral zone.
- `deflated_sharpe_ratio` (Bailey & López de Prado 2014): converts an observed
  Sharpe + trial count into the probability the true Sharpe > 0. The honest
  "is this multiple-testing luck?" gate.

### Promising in-sample, but it does NOT survive proper validation

A single full-history backtest looked good (same lookback=15 on all coins gave
consistent Sharpe 0.60–0.78) — the scale-invariance *mechanically* works. But on
the proper walk-forward distribution it is middle-of-the-pack, not better:

| variant | studies with positive median OOS Sharpe | best median |
|---------|----------------------------------------:|------------:|
| plain   | 1/6 | 0.39 |
| band    | 2/6 | 0.48 |
| **vol** | **2/6** | **0.32** |
| regime  | 4/6 | 0.33 |

**Deflated Sharpe Ratio (best vol config per study, n_trials=100):**

| study      | lookback | trades | SR/trade | DSR |
|------------|---------:|-------:|---------:|----:|
| BTCUSDT_1h |       59 |    223 |    0.134 | 0.247 |
| BTCUSDT_4h |       19 |    139 |    0.172 | 0.238 |
| ETHUSDT_1h |       40 |    304 |    0.129 | 0.359 |
| ETHUSDT_4h |       45 |     63 |    0.229 | 0.084 |
| BNBUSDT_1h |       25 |    434 |    0.078 | 0.013 |
| BNBUSDT_4h |       18 |    110 |    0.142 | 0.007 |

**Every DSR is far below the 0.95 bar** (max 0.36). And the winning lookback
still varies 18–59 across studies — vol-normalisation made the *signal* more
comparable but did not produce a stable optimal *lookback*.

### Definitive verdict: MAD has no standalone edge in crypto

This is the rigorous confirmation of the earlier intuition. Across plain, band,
regime, AND the vol-normalised 1-parameter version — the variant specifically
designed to minimise overfitting — **no configuration passes the Deflated Sharpe
test.** The observed Sharpes are within what pure noise would produce given the
search. MAD is not a tradeable standalone alpha in this universe.

What the exercise *did* establish (worth keeping):
- The methodology now catches overfitting honestly (full-span WFO +
  consistency-penalised objective + trade-spacing Sharpe + DSR). Any future
  signal can be judged on the same bar.
- Vol-normalisation is the right *form* for any future momentum component, even
  though MAD itself is too weak.

### Next — stop tuning MAD; change the question
- [ ] Move from "find alpha in one signal" to **portfolio construction over many
      weak, decorrelated signals** — where the robustness lives.
- [ ] Hierarchical Risk Parity (de Prado 2016): no return forecasts, no
      per-asset tuning, allocates on correlation structure alone.
- [ ] Add a structurally different signal family (mean-reversion: OLMAR / PAMR,
      Li & Hoi) so the ensemble is genuinely decorrelated.
- [ ] Keep DSR + (eventually) CPCV as the standing acceptance gate.

---

## 2026-06-06 (evening) — Neutral-band MAD + verdict on MAD as a strategy

### Neutral-band (hysteresis) variant

Added `band_momentum_strategy` (+ `optimiser_band_momentum_strategy`, `band`
CLI variant) to attack plain MAD's one clear flaw — threshold whipsaw, where the
ratio wobbling around 1.0 triggers rapid buy/sell flips (visible in the plain
ETH 4h 2025 zoom: ~93 signals vs ~39 for the ADX variant). The band adds a
single dead-band δ: buy at ratio > 1+δ, sell at ratio < 1−δ, hold in between.
One extra parameter vs the regime variant's two. `band=0` reduces to plain MAD,
so the optimiser only adopts a band if it helps out-of-sample.

Mechanically it does what it should (full-history ETH 4h, fixed MAD params):
trades 93 → 51–65, max drawdown 41.5% → ~36%, but final return *falls*
(32k → 23–32k). It trades return for stability — no free lunch.

### Three-way verdict — plain vs band vs regime (BTC/ETH/BNB, full-span WFO)

Distributional OOS Sharpe (median / 90th-pct across all finite trials):

| study      | plain med/p90 | band med/p90 | regime med/p90 |
|------------|--------------:|-------------:|---------------:|
| BTCUSDT_1h |  −0.50 / −0.13 | −0.33 / +0.11 |  −0.26 / +0.47 |
| BTCUSDT_4h |  −0.01 / +0.54 | −0.14 / +0.39 |  +0.13 / +0.58 |
| ETHUSDT_1h |  −0.25 / +0.17 | −0.13 / +0.38 |  +0.00 / +0.49 |
| ETHUSDT_4h |  +0.39 / +0.79 | +0.37 / +0.60 |  +0.33 / +0.92 |
| BNBUSDT_1h |  −0.28 / +0.12 | −0.17 / +0.37 |  −0.01 / +0.52 |
| BNBUSDT_4h |  −0.08 / +0.55 | +0.48 / +0.93 |  +0.30 / +1.10 |

Tally vs plain MAD:
- median-Sharpe wins: band 4/6, regime 5/6
- p90-Sharpe wins:    band 4/6, regime 6/6
- studies with *positive* median Sharpe: plain 1/6, band 2/6, regime 4/6
- best median Sharpe overall: plain 0.39, band 0.48, regime 0.33

### Verdict: MAD is (nearly) dead as a standalone crypto strategy

The evidence across this whole session points one way:

1. **Plain MAD has positive median OOS Sharpe in only 1 of 6 studies.** On its
   own it is essentially a coin flip vs buy-and-hold — not a money-maker. This
   matches the user's intuition that "MAD is a dead strategy."
2. **Both filters (band, regime) help — but marginally, and at a cost.** They
   lift more studies into positive territory (band 2/6, regime 4/6) and improve
   the tails, but the median Sharpes remain small (≤ ~0.5) and the filters
   roughly *halve* the number of evaluable configs (more fragile selection).
3. **Even the best configs do not survive Merton stress testing** (robustness
   0.17–0.49, earlier section) and the top-WFO trials are the least robust.

So: MAD + a filter is a mild *risk-reducer* (smaller drawdowns, slightly better
risk-adjusted tails), not an alpha source. As a standalone edge it is dead. Its
only credible future is as **one weak, decorrelated component inside an ensemble**
(equal-weight signal vote / portfolio of sleeves), where its trend-following
behaviour can complement mean-reversion and other signals — never as the
strategy itself.

### Next
- [ ] Stop tuning MAD variants. Treat MAD as a fixed, low-weight component.
- [ ] Build the equal-weight signal vote (MAD + TSMOM + mean-reversion), the
      first genuine *combination* rather than another MAD filter.
- [ ] Bring in a structurally different signal family (mean-reversion) — the
      diversification, not the MAD tuning, is where any real edge will come from.

---

## 2026-06-06 (pm) — Full-span walk-forward, objective hardening, regime vs plain

### Walk-forward now spans the entire dataset (2019–2026)

The previous WFO was badly under-using the data: it started the first
validation window at `data_start + 12 months` and then took only `n_splits=5`
windows of `val_months=3`, covering just **15 months** (2019-04 → 2020-07) of an
**~8-year** dataset (2018-04 → 2026-02). All evaluation happened in the early,
thin-data period.

Fix: `generate_wfo_windows` no longer hardcodes a fold count. `n_splits=0/None`
(now the default) generates as many rolling folds as fit, so the WFO runs from
~2019 right up to 2026 (**27 folds** on 1h).
- Files: `src/multi_optimiser_momentum_strategy.py`,
  `src/configs/optimiser_momentum_config.toml`

### Per-timeframe windows + 1d dropped

Spanning all data exposed a deeper issue: **a 3-month validation window is too
short on higher timeframes** — the MAD long-MA (`y≈80`) needs ~80 bars just to
warm up, so short folds get consumed by NaN dropping and produce too few trades.
Measured fraction of folds with ≥5 trades (BTCUSDT, `x=10 y=80 tema`):

| Timeframe | Windows                 | Folds | Folds ≥5 trades | Median trades |
|-----------|-------------------------|------:|----------------:|--------------:|
| 1h        | train 12 / val 3        |    27 |          26 ✅  |            16 |
| 4h        | train 18 / val 6        |    12 |           8 ✅  |             5 |
| 1d        | any window size         |   ≤27 |           0 ❌  |             0 |

- **1h** is the only timeframe with robust statistics out of the box.
- **4h** became evaluable only after widening to train 18 / val 6 (was 3/27
  folds, now 8/12).
- **1d is structurally hopeless**: daily MAD generates ~0–1 crossovers per fold
  *regardless of window size* (even a 12-month daily window gave ~1 trade) — the
  long MA is too smooth to cross often. **Daily was dropped from the grid.**

Added `[wfo.per_timeframe.<tf>]` config overrides (1h: 12/3, 4h: 18/6) wired
into the optimiser so each timeframe gets an appropriately sized window.

### Objective hardening (kills the degenerate "winners")

The morning relaunch produced absurd top scores (e.g. DOTUSDT_1d "IR≈26,946")
from folds with 2–3 trades whose excess-return std collapses toward zero. Added
to `trading_optimisation`:
- `MIN_TRADES_PER_FOLD = 5` — folds with fewer return rows are rejected (`-inf`).
- `IR_CAP = 3.0` — the information ratio is clipped to ±3 so a single lucky fold
  cannot dominate the cross-fold mean.

Verified: capped values now sit at exactly 3.0 on 4h; the degenerate daily
"winners" are gone.
- Files: `src/multi_optimiser_momentum_strategy.py`

### Merton stress test wired for the regime strategy

`_merton_path_worker` now applies *all* Optuna params generically (handling the
`y = x + offset`), so it works for both plain and regime strategies (the latter
adds `adx_window` / `adx_threshold`). The Merton CLI takes a `plain|regime` arg.
- Files: `src/strategy_utils/merton_stress_test.py`

### Result — Regime-gated MAD vs plain MAD (fresh full-span WFO)

> **RETRACTED — the Sharpe numbers in the first version of this table were
> wrong.** `compute_sharpe_ratio` annualised trade-to-trade returns with a
> hardcoded `sqrt(365)`, but `evolution_df` has one row *per trade* (irregularly
> spaced, often ~3 weeks apart), not one row per day. The annualisation factor
> was therefore off by a trade-frequency-dependent amount, producing absurd
> Sharpe values (−16 to +14). See the bug fix below. A corrected comparison on
> BTC/ETH/BNB is being regenerated and will replace this section.

**Sharpe bug fix.** `compute_sharpe_ratio` (in both
`multi_optimiser_momentum_strategy.py` and `renderer_strategy.py`) now infers
the annualisation factor from the actual mean spacing of the `Time` column
(`periods_per_year = 365 / mean_days_between_trades`) instead of assuming daily
rows. Verified on a BTCUSDT 4h fold that previously read −13.5: corrected values
now fall in the sane −3 to +1 range. The IR objective was *not* affected (it
compares portfolio vs buy-and-hold at the same row spacing, so the bad factor
largely cancels); only the recorded/plotted Sharpe was distorted.

What still holds from the (invalidated) table: the *IR objective* and the WFO
mechanics are sound, and the **direction** of the regime effect (it removes
whipsaw trades and tightens drawdowns) was independently confirmed on a
single-window backtest earlier. The magnitude/Sharpe claims await the corrected
re-run.

### Corrected comparison — Regime vs plain MAD (BTC/ETH/BNB, fixed Sharpe)

Both variants re-run on BTC/ETH/BNB × {1h, 4h} with the corrected Sharpe.
Distributional comparison (median / 90th-pct OOS Sharpe across all finite
trials — resistant to single-trial cherry-picking):

| study      | plain ShMed | regime ShMed | plain ShP90 | regime ShP90 |
|------------|------------:|-------------:|------------:|-------------:|
| BTCUSDT_1h |       −0.50 |       −0.26  |       −0.13 |        0.47  |
| BTCUSDT_4h |       −0.01 |        0.13  |        0.54 |        0.58  |
| ETHUSDT_1h |       −0.25 |        0.00  |        0.17 |        0.49  |
| ETHUSDT_4h |        0.39 |        0.33  |        0.79 |        0.92  |
| BNBUSDT_1h |       −0.28 |       −0.01  |        0.12 |        0.52  |
| BNBUSDT_4h |       −0.08 |        0.30  |        0.55 |        1.10  |

- **Median OOS Sharpe: regime > plain in 5/6 studies.**
- **Top-decile OOS Sharpe: regime > plain in 6/6 studies.**
- The values are now in a believable range (≈ −0.5 to +1.1), unlike the
  retracted table. The regime edge is **real but modest** — most median Sharpes
  sit near zero. Plain MAD alone is not a money-maker; the gate consistently
  nudges the distribution up, especially on 4h.

### Merton stress test — regime strategy does NOT survive synthetic paths

Ran the Merton jump-diffusion stress test on the top-10 WFO trials of each
regime 4h study (`robustness` = fraction of synthetic paths beating
buy-and-hold; 3,500 path-evaluations per coin):

| Coin (4h) | Best robustness | Observation |
|-----------|----------------:|-------------|
| BNBUSDT   |            0.49 | best trial ≈ coin flip vs B&H |
| BTCUSDT   |            0.23 | top-WFO trials rank low |
| ETHUSDT   |            0.17 | all top trials WFO=3.0, robustness ≤0.17 |

Two clear conclusions:
- **Robustness is low (0.17–0.49) everywhere** — regime-gated MAD beats B&H on
  synthetic paths well under half the time. As a *standalone* strategy it does
  not pass stress testing.
- **The highest-WFO-score trials are NOT the most robust** in any coin — the
  classic overfitting signature, which Merton successfully exposed. Selecting
  params by historical OOS score alone would pick overfit configs.

**Net:** the regime gate is a genuine *improvement component* over plain MAD,
but neither is a finished edge. This motivates the next combination steps
(equal-weight signal vote, portfolio of sleeves) rather than shipping MAD+ADX.

### Merton demoted from selection gate → optional tail-risk tool

On reflection, Merton is the wrong tool for *param selection* of a momentum
strategy, for two reasons:

1. **Model mismatch.** Merton paths are jump-diffusion: increments are
   essentially independent (no trend persistence, no regime structure). MAD is a
   *trend* strategy that exploits serial correlation — which Merton paths do not
   have by construction. A momentum strategy on a near-random-walk *should* score
   ~0.5, so the low robustness (0.17–0.49) is partly a model artifact, not pure
   overfitting. This weakens Merton as selection evidence here.
2. **Cost vs. value.** The one genuine signal it gave (best-WFO ≠ most-robust)
   can be obtained more cheaply and more credibly from the WFO folds themselves,
   on *real* data.

**Replacement — consistency-penalised WFO objective.** `_score_on_windows` now
returns `mean_OOS_IR * consistency`, where `consistency` is the fraction of
valid folds that beat buy-and-hold. A spiky "one lucky fold" config is scaled
down by its low consistency; a config positive across most folds keeps its
score. This bakes the overfitting guard directly into the objective, on real
data, for free. Added `MIN_VALID_FOLDS = 3` so a config that only trades in one
or two folds is rejected outright. Verified: best objective dropped from a spiky
3.0 (IR cap) to a modest ~0.0–0.5, reflecting MAD's true (weak) consistency.

**Merton's remaining role:** optional crash / tail-risk scenario tool (the
`crash`, `high_vol` scenarios answer "does this blow up in a jump?", which WFO
cannot if the history lacks a big crash). It is no longer part of the
param-selection loop.

### Next
- [ ] (done) Replace Merton-as-gate with the consistency-penalised WFO
      objective; keep Merton optional for tail-risk only.
- [ ] Equal-weight signal vote: MAD + time-series momentum + a mean-reversion
      signal (zero fitted weights).
- [ ] Portfolio of sleeves (generalize `launcher_multi_strategy`).
- [ ] Apply the trade-spacing annualisation fix anywhere else Sharpe-like
      metrics are computed on `evolution_df`.

---

## 2026-06-06 — Bug fixes, full WFO relaunch, and regime-gated MAD

### Context

The repository tests whether the Moving Average Distance signal
(`MA_short / MA_long`, crossing 1) from Avramov, Kaplanski & Subrahmanyam (2021)
can produce a wealthy strategy on crypto. The honest standing answer remains
*"it may be possible"* — a single MAD crossover is heavily arbitraged and does
not reliably beat buy-and-hold on its own. The focus of this session was
(1) making the evaluation trustworthy and (2) taking the first low-overfitting
step toward combining MAD with other logic.

### Bugs fixed

1. **WFO Sharpe was hardcoded to `NaN`.**
   In `optimiser_momentum_strategy.objective`, the recorded Sharpe (and final
   portfolio in the WFO branch) were `np.nan`, so the saved CSV had no usable
   risk-adjusted metric. `_score_on_windows` now returns
   `(mean_OOS_IR, mean_OOS_Sharpe, mean_final_portfolio)` across the valid
   out-of-sample folds; the objective still *maximises* the information ratio
   but records real Sharpe / portfolio for reporting. The non-WFO branch now
   computes Sharpe too.
   - Files: `src/multi_optimiser_momentum_strategy.py`

2. **Envelop strategy used the wrong price on the sell side.**
   In `envelop_strategy.loop_simulation`, the entry price ternary used
   `envelop_down_*` for *both* buy and sell. Sell entries now use
   `envelop_up_*`, consistent with `col_condition = "high"` on sells.
   - Files: `src/strategy_utils/launcher_strategy.py`

3. **Envelop strategy crashed on save.**
   `envelop_strategy.loop_simulation` called `save()` directly without first
   building the `RSI_Portfolio/Buy_and_Hold` column (which `core_img` requires),
   raising `KeyError`. It now delegates to the base `save_data()`, which builds
   the column, honours `_suppress_save`, and only writes profitable runs.
   - Files: `src/strategy_utils/launcher_strategy.py`

4. **MAD price column made explicit / configurable.**
   The MAD ratio was silently computed on `open`. This is the safe choice for
   the trade-on-open engine (no lookahead), so the default is preserved, but it
   is now explicit via `config['strategy']['price_column']` (default `"open"`;
   set `"close"` to follow the paper's close-based MAD).
   - Files: `src/strategy_utils/launcher_strategy.py`

### New feature — Regime-gated MAD (MAD + ADX)

Plain MAD crosses 1 constantly in sideways markets and bleeds to fees and
whipsaws. We added a **trend-strength regime filter** so MAD only trades when a
trend is actually present.

- `indicator_momentum.adx()` — Average Directional Index (0–100); ADX > ~25
  conventionally means "trending".
  - File: `src/strategy/momentum.py`
- `regime_momentum_strategy` — subclasses `momentum_strategy`; a MAD crossover
  is acted on only when `ADX > adx_threshold`, otherwise the current position is
  held. Reuses all MAD / simulation / save machinery and adds only **two
  parameters** (`adx_window`, `adx_threshold`) to keep the overfitting surface
  small.
  - File: `src/strategy_utils/launcher_strategy.py`
- `optimiser_regime_momentum_strategy` — searches the MAD params plus the two
  ADX params, scored through the existing WFO / information-ratio machinery.
  - File: `src/multi_optimiser_momentum_strategy.py`

**Sanity check (BTCUSDT 4h, 2022-01 → 2023-06, a hard bear-ish window, same MAD
params `x=10 y=80 tema`):**

| Strategy   | Trades | Final ($) | Max DD |
|------------|-------:|----------:|-------:|
| Plain MAD  |     19 |     867.2 |  32.3% |
| Regime MAD |     15 |    1107.7 |  32.3% |
| Buy & Hold |      — |     588.8 |  60.3% |

The gate removed 4 whipsaw trades and turned a loss into a gain vs plain MAD,
while both far undercut B&H's drawdown. (One window proves the *mechanism*, not
edge — that is what WFO + Merton are for.)

### Results from the full WFO relaunch

Re-ran the full grid — 6 coins × 3 timeframes = 18 Optuna studies, 300 trials
each, 5-fold walk-forward (12mo train / 3mo val). Completed cleanly, no errors.

Key observation, directly relevant to the overfitting question:

- **The daily timeframe produces degenerate, untrustworthy metrics.** E.g.
  `DOTUSDT_1d` reported an "information ratio" of ~26,946 and "Sharpe" ~1,142.
  These are artefacts of folds with only 2–3 trades and near-zero return
  variance (the IR/Sharpe denominator collapses toward 0). They are *not* edge.
- **The trustworthy results are the ones with a sane Sharpe (~1)** — e.g.
  ADAUSDT_1d (1.11), BTCUSDT_1d (1.11), DOTUSDT_4h (1.28), ADAUSDT_4h (1.18),
  ADAUSDT_1h (1.63). Higher-frequency timeframes give enough trades for the
  statistics to mean something.
- **IR and Sharpe disagree by design.** Several configs show positive IR (beats
  buy-and-hold relatively) with strongly negative Sharpe (loses money
  absolutely) — common in bear markets. Selection should weigh both.

---

## Possible improvements / TODO

### Evaluation robustness (highest priority — these guard against overfitting)
- [ ] **Cap the objective / require a minimum trade count per fold.** Reject
      folds with too few trades so degenerate "IR=26946" winners cannot top the
      study. Optionally clip IR to a sane range (e.g. [-3, 3]).
- [ ] **Wire `regime_momentum_strategy` into the Merton stress test**
      (`strategy_class=regime_momentum_strategy`) to check synthetic-path
      robustness, not just historical OOS.
- [ ] **Plateau check on (x, y).** Trust a *region* of nearby parameters that
      all work (the robustness/clustering plots), not a lone spike — a spike is
      almost certainly overfit.
- [ ] **Report drawdown and trade count in the saved CSV**, alongside Sharpe,
      so selection is on risk-adjusted terms, not final value.
- [ ] **Cross-validation / purged k-fold** in addition to walk-forward.

### Strategy combination (the path beyond single-signal MAD)
Ordered by increasing power *and* increasing overfitting risk:
- [ ] **Regime-gated MAD — full-grid WFO run** and compare OOS Sharpe vs plain
      MAD across all 18 studies (done for the mechanism; not yet at full scale).
- [ ] **Equal-weight signal vote** — MAD + time-series momentum (sign of past-N
      return) + a mean-reversion signal (RSI / Bollinger / envelop), trade on
      agreement. Zero fitted weights → lowest overfitting risk.
- [ ] **Portfolio of sleeves** — run MAD, envelop, and a mean-reversion strategy
      as separate capital sleeves and sum equity curves. Generalize
      `launcher_multi_strategy` (which already does multi-*asset*) to
      multi-*strategy*. Decorrelated sleeves → higher combined Sharpe.

### Engineering / hygiene
- [ ] **Envelop trade math produces absurd portfolio values** (~1e22 in tests) —
      a pre-existing numerical bug in `envelop_strategy.loop_simulation`,
      separate from the save fix. Needs a proper review of the buy/sell sizing.
- [ ] **`save_df` merges with stale historical CSVs**, so old pre-fix rows keep
      `NaN` Sharpe. Consider versioning the output or clearing on a fresh run.
- [ ] **Fee model is hardcoded** (0.1% momentum, 0.06% envelop). Move to config.
- [ ] **Finish the TRIX strategy** (noted in README).

### Open research questions
- Does MAD edge survive realistic fees + slippage on the higher-frequency
  timeframes where the statistics are trustworthy?
- The README notes each asset needs its own (x, y) because of differing
  volatility — would **volatility-normalizing** the MAD ratio make a single
  parameter set transfer across coins?
- Is the goal "beat B&H on return" (rarely achievable in a bull run) or "match
  return at much lower drawdown" (achievable, and what the data so far supports)?

## 2026-10-26 - Findings imported from herc_llm

Collected into `herc_findings/`: the ghost-filtered Donchian BTC/ETH sleeve (worst fall 33.1 % against 81.5 %, re-run here and reproduced), its month-end brake,
the cci_20_100 / taker_50 drawdown filters, and the closed list (hourly rules lose to cost, take-profit and state switching add nothing, 600+ rules tried with no deflated pass).
Reading for the frozen breakout: judge it against an exposure-matched hold, at 10/20/30 bps, as a small sleeve. Full text: herc_findings/FINDINGS.md.

## 2026-12-23 - Walk-forward optimisation of the breakout (`src/meta_labeling/run_walkforward.py`)

The report picks (k, H, volume) from the 12-variant grid after seeing the whole sample. Here the variant is re-chosen at each refit date by train-window
Sharpe only (expanding window, first test block 2020, 8 coins, 0.1 %/side), then traded on the next block. Same OOS bars for all rows. Outputs: `results/walkforward_*.csv`.

| OOS 2020-01 to 2026-12-14 | CAGR | Sharpe | Max DD | Exposure | Weekly DSR |
|---|---|---|---|---|---|
| WFO, 12 variants (yearly = half-yearly refit) | 30.5 % | 1.38 | -34.5 % | 15 % | 0.985 (12 trials), 0.88 (100) |
| WFO, 96 variants (k, zb, H, volume) | 27.6 % | 1.02 | -49.1 % | 22 % | 0.49 (96), 0.48 (100) |
| Frozen rule fixed (hindsight) | 30.6 % | 1.66 | -21.3 % | 10 % | - |
| Green rule fixed (hindsight) | 39.8 % | 1.68 | -25.8 % | 14 % | - |
| Equal mix of 12 variants | 22.6 % | 1.51 | -21.1 % | 9 % | - |
| Buy and hold, 8 coins | 51.1 % | 0.93 | -83.1 % | 100 % | - |
| Buy and hold x WFO exposure | 10.1 % | 0.93 | -19.3 % | 15 % | - |

- 12-variant WFO picked (k=6, H=24, volume) in every block (train Sharpe 1.4-2.2), never the frozen k=12 rule. OOS per year: +84, +107, -12, +29, +46, +11, -8 %.
- The edge survives selection on the 12-variant grid (Sharpe 1.38 against 0.93 for B&H, 2x return of exposure-matched B&H) but loses ~0.3 Sharpe against the fixed rules, and 2026 is negative (-8 %).
- Widening the search to 96 variants removes the statistical evidence (DSR 0.49): selection chooses unstable variants (k=3, zb=1.5), 2022 -41 %, drawdown -49 %.
- Equal mix of all variants (no selection) is the most robust: Sharpe 1.51, drawdown -21 %.
- Not covered: the MAD dz rule and ML filters were already walk-forward (dz threshold from earlier closed trades, purged folds). Survivorship bias is unchanged.

### 2026-12-23 (later) - Top-N averaging in the walk-forward, report section, external paper

`run_walkforward_topn.py`: trade the equal-weight mean of the top-N variants by train Sharpe (N = 1, 5, 10, 20; DSR counts grid x 4 trials).
Grid 12: Sharpe 1.38 / 1.58 / 1.54 / 1.51, max DD -35 / -29 / -23 / -21 %, 2026 -8 / -3 / -2 / -3 %. Grid 96: Sharpe 1.02 / 1.42 / 1.48 / 1.43, worst year -41 / -22 / -21 / -25 %, DSR 0.31 / 0.71 / 0.75 / 0.71.
Averaging fixes most of the fragility of the greedy selector but the 96-grid DSR stays under 0.95. Results: `results/walkforward_topn.csv`. Report: new section "Walk-forward optimisation of the breakout" (PDF rebuilt, 17+ pages).

Paper "MAD-Velocity" (L. Arrington, July 2026, self-hosted PDF, not peer reviewed): daily S&P 500 / SPY, 20-day MAD, long only. Its claims are gross of costs, use a per-deployed-day CAGR (flatters a partly invested rule),
the only significant result is a McNemar p = 0.021 among ~7 variants (no multiple-testing correction), the index headline (13.4 % vs 10.9 %) is 4 weak sub-variants of one idea with no out-of-sample split, and the thresholds are "fixed before" but not walk-forward.
It does not test crypto and does not contradict this project: its own forecast adds nothing beyond the state, consistent with MAD having no standalone edge here.

### 2026-12-23 (later) - MAD-Velocity signal applied to crypto (`run_velocity.py`)

Paper parameters untouched (w=20d, W=255d, k=5d, s>=0.5, exit when z falls from >1 to <=1), long only, 0.1 %/side, 8 coins equal weight, 2019-06 to 2026-12. True daily bars and 4h bars with windows x6. 6 trials for DSR.
Daily: confirmed re-cross Sharpe 0.74, CAGR 28.5 %, max DD -68 %, exposure 66 % (DSR 0.78); velocity gate 0.59, 17.7 %, -61 %, 55 % (0.62); anticipatory 0.64, 22.3 %, -78 %, 81 % (0.68).
Buy and hold 0.73 / 29.3 %; exposure-matched B&H 24-29 % CAGR with -58 to -74 % DD. 4h scaled: Sharpe 0.43-0.53, worse. 5 of 8 calendar years positive for every variant.
Verdict: no edge over exposure-matched buy and hold; the velocity gate is the worst variant (same ordering as the paper's index result), drawdowns stay -58 % to -80 %. Closed; the breakout (short hold after a volatility-scaled move) remains the only signal here.

### 2026-12-23 (later) - Meta-labeling of the breakout events (`run_breakout_meta.py`, `run_breakout_meta_checks.py`)

Primary rule unchanged (k=12, H=24, with and without volume); a model only vetoes entries. Features at entry (zb, volume ratio, vol ratio, returns, ADX, hour, last 24 returns / sigma). Models: logistic, gradient boosting, MLP (sklearn, 5 seeds; torch is not installed and ~560 events do not support a deep sequence model). Keep if P(win) >= training base rate (one rule, not tuned).
Yearly walk-forward 2021-2026, train events purged (exit + 2 days before block), 6 trials for DSR. Results in `results/breakout_meta.csv`.
- Green rule (561 test events, mean net 2.6 %, Sharpe 1.51): logit keeps 288, 3.0 %, Sharpe 1.41, p_random 0.19; gboost 275, 2.6 %, 1.20, p 0.52; MLP 184, 4.7 %, 1.69, p 0.000.
- Frozen rule (404 events, 2.7 %, Sharpe 1.47): logit 209, 3.7 %, 1.51, p 0.049; gboost 220, 2.5 %, 1.13, p 0.65; MLP 117, 4.1 %, 1.35, p 0.064.
- The MLP green result does not survive checks: with seeds +5 / +10 / +20 the kept mean falls to 2.4 / 2.1 / 2.8 % and Sharpe to 0.84 / 0.91 / 1.55 (all <= unfiltered 1.51). A random veto with the same kept count has a drawdown as small (-12 % vs -13 %), so the drawdown cut is exposure.
Verdict: no reliable gain from a learned veto on the breakout; the first MLP seed set was a lucky draw. Same conclusion as for MAD trades (section 4.2 of the report). Not committed (the user commits).

### 2026-12-23 (later) - Report section on the model veto
Added "Letting a model veto the breakout trades" (figure `report/2026-10-25/figures/ai_decisions.png`: BTC entries kept/vetoed, all trades by date, growth of $1 per group; tables by year and by seed set; script `report/2026-10-25/build_decision_fig.py`, decisions in `results/breakout_meta_decisions.csv`).
Extra fact from the figure: kept trades $2.81, vetoed $2.05, all trades $5.58 over 2021-2026, so the veto halves total wealth; vetoed trades still average +1.6 %. Seed sets 5-24 keep 34-52 % of the same trades as seeds 0-4. PDF rebuilt (20 pages).

### 2026-12-23 (later) - Model veto on 1-hour breakout events (`run_breakout_meta_1h.py`)
Rules in clock time: A k48/H96 (747 events, 535 since 2021), B k24/H48 (1357, 981). 1h data end 2026-02-27 (ADA, DOT 2024-05-27). Same walk-forward, 6 trials.
A unfiltered Sharpe 1.50 (4h: 1.51). A: logit 3.2 % kept mean, Sharpe 1.60, p 0.07; gboost 1.17, p 0.76; MLP 0.76, p 0.96 (seed Sharpes 0.76/0.43/0.91/1.46). B unfiltered 1.04: logit 0.92, gboost 1.15 (p 0.34), MLP 1.23 (p 0.15; seeds 1.23/0.36/0.69/1.53).
More events do not make the veto work. Report section updated (PDF rebuilt). Results: `results/breakout_meta_1h.csv`. Not committed.

### 2026-12-23 (later) - Market-state gates on the breakout (`run_market_state.py`, `run_market_state_wf.py`)
Entry rule unchanged (k=12, H=24; green = no volume, frozen = volume); a gate allows or blocks the entry, state read at the close of the previous bar. 6 gates written before the run, each in both directions: BTC > SMA200d, BTC > SMA50d, coin > own SMA200d, breadth (>50 % of coins above own SMA50d), high BTC vol (30d vs 1y median), BTC > 20 % below 1y high. No fitted parameter. 24 trials (first test), 26 (walk-forward).
Full sample (events from 2018-11-04; green 723 trades, mean 2.5 %, Sharpe 1.44, DD -26 %): trend gates "on" keep trades at 3.2-3.6 % vs 0.5-1.4 % blocked (btc50: 3.4 % vs -0.1 %), p_random <= 0.016, Sharpe 1.61-1.77, DD -12 to -20 %, better in 5/7 to 7/8 years. Every "off" side is bad (kept mean -0.1 to 1.4 %). hivol: no effect (p 0.5). btcdd "on" worse. Frozen rule: same ordering (p 0.002-0.02).
The four trend gates are correlated (0.28-0.74 over trades), so not four independent confirmations.
Walk-forward 2021-2026 (gate chosen yearly on earlier trades by mean net, purged): green Sharpe 0.94 vs 1.39 unfiltered, frozen 0.74 vs 1.36: the selection picks hivol/btcdd (noise) in 2021 and in every frozen year; in 2022 it picked btc50-on and kept trades averaged -3.2 % vs -0.6 % all. Fixed btc50-on (2021+, chosen after seeing the full-sample table): Sharpe 1.71, DD -20 %, return 30 %/yr vs 29 %, p_random 0.003, DSR 0.98 (26 trials, correlated variants); frozen 1.59 vs 1.36 (p 0.010).
Verdict: breakout trades pay more when BTC is above its trend (qualifies the "bear-market earner" claim: trades below the trend average about zero). The gate removes losers, not winners, but it was chosen after the fact and the automatic walk-forward selection does worse than no gate. Hypothesis, not validated. Next: freeze "BTC > SMA50d" and score on new bars.
Report: new section "Filtering the breakout by market state" (tables from results/market_state_gates.csv, market_state_wf.csv, market_state_wf_choices.csv; PDF 23 pages). Not committed (the user commits).

### 2026-12-23 (later) - Freeze of the market-state gate (`frozen_gate.py`, `results/frozen_gate.json`)
Hypothesis frozen: frozen breakout (k=12, H=24, volume) taken only if BTC close > SMA(50 days) at the previous bar. Freeze timestamp 2026-12-14 16:00 (just after the last local bar; the gate was chosen after seeing all earlier data). `frozen_breakout.py` and its json are untouched.
Baselines: 2018-11 to freeze: 422 of 532 trades kept, mean 3.22 % vs 0.00 % vetoed (bootstrap 5th pct 2.0 %); since 2021: 321 kept, 3.23 % vs -0.77 %.
Pre-registered verdict at 100 forward kept trades (about 2 years): ACCEPT if kept mean > 0, week-block bootstrap 5th pct > 0, p_random < 0.05 and kept mean > vetoed mean; REJECT if kept mean <= 0 or <= vetoed mean; else inconclusive. Score: `python frozen_gate.py` after `fetch_klines.py`. Code hashes stored; first run 0/100 forward trades.

### 2026-12-23 (later) - Same study on 50 other coins (`export_perp_4h.py`, `run_newdata.py`)
Data: quant_crypto/data/perp_universe_1h (Binance USDT perpetuals, 1h, 2020-2026-09-30) rebuilt as complete 4h bars (needs pyarrow: run the exporter with the quant_crypto venv; 4h pickles in the session scratchpad, not versioned). Universe: 50 coins, without the 8 of the main study and PAXG/XAU/XAG; includes LUNA (ends 2022-05), MATIC (2024-09), EOS (2025-05) and many recent listings. Rules, gates, costs unchanged (0.1 %/side); perpetual funding NOT modelled. The daily 900-perp universe was not used (daily bars, the rule is 4h). Trades from 2021 (gate warm-up).
- Breakout, no gate: green 2173 trades, mean 2.3 %, Sharpe 1.30, DD -15 %, 24 %/yr, exposure 10 %; frozen 1596, 1.40, -10 %, 22 %. Equal-weight B&H same coins: Sharpe 0.88, DD -81 %; at 10 % exposure 7.4 %/yr, DD -12 %.
- Fixed gate BTC > SMA50d (frozen in frozen_gate.json): kept 3.3 % vs blocked -0.3 % (green), 3.9 % vs -0.5 % (frozen); week-block bootstrap of kept - blocked 5th pct +1.4 / +1.9 points, p 0.006 / 0.002; Sharpe 1.45 / 1.57; DD -12 % / -9 %; same return per year. btc200, breadth, own200 pass the permutation test but not the week-block bootstrap (p 0.09-0.28); only the 50-day gate transfers.
- By year (green kept vs blocked): 2021 7.5 vs 2.6 %, 2022 -0.8 vs 0.1, 2023 2.2 vs 2.1, 2024 2.9 vs 2.2, 2025 1.1 vs -2.1, 2026 7.1 vs -4.7. 2021-2023 alone: not significant (p 0.17 green, 0.06 frozen); 2024-2026: p 0.003 / 0.008.
- Walk-forward gate choice (yearly, earlier trades): Sharpe 1.21 (green), 1.17 (frozen), below no gate (1.30, 1.40); picks hivol in 2022-2025.
Caveat: same dates and same BTC series as the main study, so a second universe, not a second period. Verdict: breakout and the 50-day gate confirmed in aggregate on new coins, concentrated in 2021 and 2024-2026; the forward test (frozen_gate.py) stays the decisive evidence. Report: section "The same study on 50 other coins" (PDF 25 pages).

### 2026-12-23 (later) - Real funding of the perpetuals (`export_perp_funding.py`, `run_newdata_funding.py`)
Binance funding rates of the 50 coins (quant_crypto/data/perp_universe, mixed 1/2/4/8 h intervals), charged to longs per bar held (rate x notional 1; settlement at entry open counts, at exit open not; missing settlements cost nothing). `run_newdata.py` now has `main(sfx)`; outputs `results/newdata_*_funding.csv` (real) and `_fundingpay.csv` (pay-only: negative rates ignored).
Funding per trade (green, 2173 trades): median +0.11 % paid, 81 % of trades pay; 50 trades (TRB, PIPPIN, STORJ, AXS, ARPA, ...) receive more than 2 % each (squeezes with funding down to -0.3 %/interval), so the mean is a credit (-0.07 %). Blocked trades (BTC < SMA50) receive 0.5 % on average, kept trades pay 0.1 %.
Green: no gate Sharpe 1.30 -> 1.32 (real) / 1.19 (pay-only); BTC50 gate 1.45 -> 1.40 / 1.34; kept-blocked bootstrap 5th pct +1.4 -> +0.8 / +1.3 points, p 0.006 -> 0.013 / 0.008. Frozen: no gate 1.40 -> 1.44 / 1.30; gate 1.57 -> 1.53 / 1.47; p 0.002 -> 0.009 / 0.003.
Verdict: funding does not remove the breakout or the gate; the real rates shrink the gate's advantage because falling-market trades earn funding; the pay-only variant barely changes it. The credits come from thin altcoins, so the pay-only case is the prudent one. Report section 9 updated (table 26, PDF 25 pages).

### 2026-12-23 (later) - MAD on other asset classes (`export_other_assets.py`, `run_otherassets.py`)
Request: research on MAD with other assets. Data from quant_crypto/data: 35 US ETFs (trad_etf, 2005-2026-07, equities/bonds/commodities/currencies; DBMF excluded, only 2019+) and 40 continuous futures (futures_cont, 2000-2026-07), DAILY bars (L = 5/10/20/40 days). Same vol-normalised z, long while z > 0 (trade at the open), also a long/short variant. Class = equal-capital portfolio. Fee 0.05 %/side (sensitivity 0 / 0.02 / 0.1 %). Nothing fitted; the 5 specs (4 lookbacks + ensemble 5/10/20) x 2 sides are all counted (DSR N = 10 per class). Futures are unadjusted front-month series (roll gaps in returns); CL bars with non-positive price (2020-04-15..30) removed.
Control: circular shift of each asset's position vector (keeps exposure, trade count and durations; 1000 draws): p_mean on the mean return, p_sharpe on the Sharpe.
- Long-only, 14 classes x 5 specs = 70 rows: p_mean < 0.05 in 0; p_mean > 0.95 (worse than random timing) in 16 (equity ETFs 4 of 5, grains, softs, energy L20/L40, futures all 0.95-0.98). p_sharpe < 0.05 in 4 (chance: 3.5): ETF bonds L10 (0.045), equity-index futures L10/L20/L40 (0.04/0.04/0.01, best Sharpe 0.68). Per asset (75 assets, 500 draws): 0 at L20 and 2 with the ensemble beat their null at 5 % (3.8 expected).
- ETF all (35), L20: Sharpe 0.72 vs B&H 0.60, exposure 62 %, DD -11 % vs -37 %; gross 4.5 %/yr vs 4.8 % for random timing (p_mean 0.77, p_sharpe 0.07); weekly DSR 0.95 (only tests Sharpe > 0). Equity ETFs: DD -18 % vs -56 %, p_mean 0.97. Futures all: Sharpe 0.49 vs 0.79, p 0.98.
- Long/short is worse: ETF all L20 Sharpe 0.21 (long-only 0.72), futures -0.19; no p < 0.05 for either statistic.
- Costs (ensemble, long-only): ETF all Sharpe 0.70 / 0.66 / 0.60 / 0.50 at 0 / 0.02 / 0.05 / 0.1 %; futures 0.51 / 0.47 / 0.42 / 0.32.
Verdict: same as crypto. No timing information in ETFs or futures; drawdown reduction = lower exposure. dz rule and model veto NOT run on these assets. Outputs results/otherassets_{summary,costs,peras}.csv. Report: new section 10 "MAD on other asset classes" (table 27, PDF 28 pages), summary bullet and reproduce row added.

### 2026-12-23 (later) - Literature review, then long-horizon trend with volatility targeting (`run_tsmom.py`)
Review (search extracts only, papers not read in full): MAD originates in Avramov-Kaplanski-Subrahmanyam 2023 as a CROSS-SECTIONAL equity predictor (21d/200d average distance), not a time-series signal; no test of the vol-normalised time-series form found. Time-series momentum (Moskowitz-Ooi-Pedersen 2012, Hurst-Ooi-Pedersen) strong on futures with a 12-month signal and volatility-scaled positions; Levine-Ooi-Pedersen: crossovers and TSMOM are linked; sceptical Manchester paper. Bitcoin MA rules: Detzel 2018 positive and lower drawdown; Bakker, Kyriakou (Glasgow, 7846 rules, 12 coins), Wei: little genuine profit after data-snooping. Faber timing: lower drawdown, return mostly from long bonds.
Test specified before running: signals ts252, ts126, mad63 (vol-normalised MAD, L = 63, slow window 252), ens (mean of the three signs); long-only and long/short (8 rows per class, DSR N = 8); size = 10 % annual vol target / 60-day vol (cap 3), signal and size updated every 5 bars; cost 0.05 %/side on position change (0.1 % shown); benchmark = same sizing, signal fixed long. Control: ONE common circular shift of the class's signal matrix (1000 draws; sizes and returns fixed), stricter than the independent per-asset shifts of run_otherassets.py (those treat assets as independent, so their p-values are somewhat optimistic; the conclusion there was negative anyway).
- All 75 assets, long-only: ts252 Sharpe 0.97 vs benchmark 0.89, DD -6 % vs -15 %, vol 2.7 %; p_mean 0.047, p_sharpe 0.066; ts126 0.89 (p_sharpe 0.074); mad63 0.83 (0.33); ens 0.92 (0.08). Benchmark itself is strong: constant volatility lifts the ETF Sharpe 0.60 -> 0.75 (futures 0.79 -> 0.76).
- 60 long-only rows: p_mean < 0.05 in 5, p_sharpe < 0.05 in 1 (chance ~3 / ~3, rows overlap); 12 classes with ts252: Sharpe above benchmark in 6, drawdown lower in 12. Futures all ts252: 0.83 vs 0.76 (p 0.025 / 0.041).
- Long/short is below long-only everywhere (ALL ts252 0.64 vs 0.97; futures 0.45; ts126 on futures 0.04), below the benchmark; mean-return timing p 0.036 (ALL ts252) but not on the Sharpe (0.05 / 0.12 for ts126).
Verdict: long horizon + vol targeting gives a clear risk gain (lower DD, high Sharpe) and borderline timing evidence on the pooled 75 assets (p about 0.05), none in separate classes; MAD is the weakest signal, plain return signals do better. Not an edge to rely on; the benchmark (vol-targeted buy and hold) carries most of the Sharpe. Report: section 11 (table 28, PDF 29 pages), summary bullet, reproduce row. Outputs results/tsmom_summary.csv.

### 2026-12-23 (later) - 12-month signal with volatility targeting on crypto (`run_tsmom_crypto.py`)
Same specification as run_tsmom.py (run_tsmom.py now takes the windows as globals W12/W6/LM, REB, FEE, BPY; its results are unchanged, checked by diff of results/tsmom_summary.csv). Crypto: windows in calendar days (365, 182, MAD L = 91), 365 bars/year, size and signal updated every 7 bars, 10 % vol target per coin, cost 0.1 %/side (0.05 % shown), daily bars from complete 4h bars; groups BTC, the 8 coins (2018-05 to 2026-12-13, spot), 50 perps (signals from 2021, funding not modelled). Same common-shift control and vol-targeted always-long benchmark.
- BTC, 12-month long-only: Sharpe 0.76 vs benchmark 0.61, DD -13 % vs -24 %, same return 6.4 %; p_mean / p_sharpe 0.23 / 0.23. 8 coins: 0.86 vs 0.65, DD -9 % vs -17 %, return 4.8 % vs 5.7 %; p 0.19 / 0.18; DSR 0.86. None of the 12 long-only rows (3 groups x 4 signals) has p < 0.05.
- 50 perps: 12-month 0.33 vs benchmark 0.36 (halves 0.02 / 0.56), 6-month 0.18, MAD 0.08, p > 0.7; long/short Sharpe -0.11 to -0.42.
- Long/short worse on the 8 coins (0.59 for 12-month vs 0.86 long-only). Turnover about 0.5 x position/year, so costs irrelevant (Sharpe changes < 0.01 between 0.05 and 0.1 %).
Verdict: same as ETFs/futures: lower drawdown at about the same return, no timing evidence that can be told from chance (8 years = few cycles, low power); fails on the 50 young coins. Not comparable with the breakout (Sharpe 1.3-1.4, 10 % exposure). Report: subsection 11.1 (table 29, PDF 30 pages), summary bullet extended, reproduce row.

### 2026-12-23 (later) - Synthesis table and equity curves (`synthesis_series.py`, `report/build_synthesis.py`, report section 12)
Request: put in the report every strategy tested with CAGR, Sharpe and curves, plus the techniques to retain. Daily net-return series of each strategy rebuilt with the existing study code (nothing refitted; run_breakout/core/run_market_state untouched): `python synthesis_series.py crypto <perp4h dir>` and `trad <other dir>` -> results/synthesis_series_{crypto,trad}.csv; table tables/synthesis.tex and figures/synthesis_curves.png from build_synthesis.py. Metrics on DAILY returns (365 / 252 per year), so Sharpe differs up to ~0.1 from the 4h values of earlier sections (e.g. frozen breakout 1.51 daily vs 1.39 at 4h); 8-coin data run to 2026-12-14.
- 8 coins: green breakout CAGR 34 %, Sharpe 1.51, DD -24 % (EW B&H 36 %, 0.79, -82 %); since 2021 gate raises Sharpe 1.58 -> 1.76 (green), 1.63 -> 1.71 (frozen), CAGR 34 -> 30 %, 25 -> 23 %. 50 coins: green 1.37 -> 1.55 with gate, frozen 1.50 -> 1.70, B&H 0.88 / DD -81 %.
- MAD all trades (5/10/20): full sample Sharpe 1.19 vs 0.79 but from bear years (2018 -21 % vs -49 %, 2022 -38 % vs -73 %) while lagging in bull years; since 2022-06 CAGR 13 % vs 19 %, Sharpe 0.53 vs 0.59. dz+volume rule 1.17, DD -27 %, vol 18 % vs 61 %.
- Trend 12m (vol target): 75 ETF/fut Sharpe 0.99 vs 0.91 (DD -6 % vs -15 %, CAGR 2.7 vs 3.4 %); 8 coins 0.92 vs 0.70; 50 coins 0.36 vs 0.39.
Recommendation written in the report: retain the breakout (watch-only), the gate only as a hypothesis until forward verdict, the 12-month vol-targeted trend as a risk tool, vol targeting / exposure-matched benchmarks / permutation, bootstrap, DSR, freeze-then-forward; drop MAD alone, model veto, dz alone, long/short, yearly gate selection, wide variant searches.

### 2026-12-23 (later) - Robustness section: walk-forward curves and stability (`wfo_curves.py`, `report/build_robust.py`, report section 13)
Request: more cumulative-return curves, and an explanation of robustness at least through the walk-forward optimisation. `wfo_curves.py` (imports run_walkforward, does not modify it) rebuilds the yearly walk-forward out-of-sample daily series (grid12, grid96; best, top 5, top 10; frozen fixed; green fixed; mix of 12; B&H and B&H scaled to WFO exposure) -> results/wfo_series.csv. Check: CAGRs equal the report's WFO table (30.5, 27.6, 31.4, 24.9, 37.1, 34.9 %).
Daily-return metrics (4h Sharpe in section 5 is lower): 12-grid best CAGR 30.6 %, Sharpe 1.46, DD -33 % (final 6.4x), top 5 1.69; 96-grid best 27.6 %, 1.03, DD -49 % (5.4x), top 5 1.48, top 10 1.52; frozen fixed 1.85, DD -21 %; B&H 51 %, 0.93, DD -82 %; B&H at WFO exposure 10.2 %, 0.92.
Stability table (build_robust.py -> tables/robust.tex; Sharpe on halves, positive calendar years, worst year, worst rolling 12 m): breakout green 8 coins 1.82 / 1.15, frozen 1.69 / 1.30, green 50 coins 1.61 / 1.11 (positive 6 of 6 years); WFO 12-grid 1.89 / 1.01; MAD all trades 1.75 / 0.43; B&H 1.14 / 0.32; gate rows improve in the second half (green 1.60 / 1.96); 12-month trend 0.95 / 0.89 (8 coins), 1.13 / 0.83 (75 ETF/futures). Second-half weakness is common to nearly every strategy, partly market.
Verdict: breakout robust to yearly re-selection on a small grid, to 50 unseen coins and funding, Sharpe above 1 in both halves; not robust to a wide search; edge smaller recently; gate has no out-of-sample evidence (yearly gate selection fails). Report: section 13 (figures wfo_curves.png and strategy_panels.png with 12 panels, table 31, evidence ranking), summary bullet, reproduce row; PDF 38 pages.

### 2026-12-23 (later) - Model on the breakout trades of 50 coins: veto and position sizing (`run_newdata_meta.py`, `_checks.py`, `_gate.py`)
Request: repeat the model veto on the 50 coins (about 2 200 trades), then a model that sets the position size. Same features / models (logit, gradient boosting, MLP 5 seeds) / yearly walk-forward / keep rule as run_breakout_meta.py; events = those of run_newdata.py (coins with >= 200 days of history; 2021 block unscored: < 100 training trades) -> test 2022-2026-09: 1 924 green, 1 404 frozen trades. Sizing rules written before the run: prop w = clip(p/b, 0, 2), steep w = clip(1 + 5 (p - b), 0, 2), b = training win rate. 18 combinations counted for the DSR. Controls: random veto / shuffled weights (2000), then week-block bootstrap (trade-level controls are optimistic: same-week trades on many coins are correlated).
- Veto: green Sharpe 0.90 -> logit 1.17 (p 0.014), gboost 0.80, MLP 1.05 (p 0.024); frozen 1.02 -> 1.19 / 1.02 / 0.92. MLP over 4 disjoint seed sets: week p 0.05-0.19 (green), 0.008-0.31 (frozen). Unreliable, as on 8 coins.
- Sizing (logit, MLP): green MLP Sharpe 0.99-1.02 (prop), 1.08-1.14 (steep) vs 0.90, week p 0.001-0.012 in all 4 seed sets; frozen 1.09-1.11 / 1.12-1.16 vs 1.02, p 0.005-0.040; gboost nothing (p > 0.07). Gain 0.2-0.7 points per trade on a 1.8-2.1 % mean; score-return correlation 0.05-0.09; mean weight 0.92-0.99. Mostly 2025-2026, about zero 2023-2024.
- Gate overlap: fixed BTC>SMA50 gate alone 1.06 (green) / 1.19 (frozen); model gives lower weight when the gate is off (0.79-0.95 vs 0.95-0.99); size + gate 1.11-1.19 / 1.24-1.32; gain inside the gate-on trades week p 0.03-0.15.
- Sensitivity: first run that also included the first 200 days of each coin (2 386 trades) gave no sizing gain for green (p 0.19-0.64), frozen MLP kept it (0.002). The result depends on the sample.
Verdict: veto still unreliable; sizing by logit / MLP is a small seed-stable gain (Sharpe +0.1 to +0.25), recent, overlapping the gate, one universe, 18 trials: a hypothesis, not frozen, not validated. Not tested on the 8 coins or forward. Report: subsection 7.1 (tables 18-20 region), summary bullet, retain table row, reproduce row; PDF 41 pages. Outputs results/newdata_meta{,_checks,_years,_gate}.csv.

### 2026-12-23 (later) - Freeze of the model position-sizing rule (`fetch_perp_klines.py`, `frozen_size.py`)
Request: freeze the sizing rule of 7.1 as was done for the BTC>SMA50 gate. Data: the 61 perp 4h files are now in `data/perp4h` (gitignored); `fetch_perp_klines.py` appends the closed 4h bars from Binance USDT-perp public klines (`--check` on 5 BTC bars: equal timestamps, relative differences <= 1e-16); bars extended to 2026-12-23 12:00.
Frozen at 2026-12-23 16:00 (`results/frozen_size.json`): frozen breakout (k=12, H=24, volume) on the 50 perps, StandardScaler + logistic (C=0.1) trained once on 1657 trades (t_out + 2 d < freeze, base rate 0.4822, first trade 2020-07-23), size w = clip(p/b, 0, 2) ("prop"; "steep" dropped as the simpler rule), no gate, no veto, funding not modelled, fee 0.1 %/side per unit weight; code SHA hashes of run_newdata, run_newdata_meta, run_breakout_meta, run_breakout, run_meta, core stored. Scoring from stored coefficients, checked equal to sklearn predict_proba (max diff 0).
Baseline (walk-forward 2022-2026, 1404 trades, in sample for the choice): Sharpe 1.02 -> 1.16, gain/trade +0.37 point, week p 0.003, corr 0.09.
Pre-registered verdict: min 200 forward trades (about 8 months); accept if gain/trade > 0, week-block bootstrap 5th pct > 0 and shuffle p < 0.05; reject if n >= 200 and gain <= 0. First score: 0 forward trades, inconclusive. Update: `fetch_perp_klines.py` then `frozen_size.py`.
Caveats: overlaps the BTC gate, gain concentrated in 2025-2026, depends on the sample. Report: subsection "Third freeze" (sec:freezesize), retain-table row, summary bullet, reproduce row.

### 2026-12-23 (later) - Execution costs: spread, latency, market impact (`fetch_exec_1m.py`, `run_exec_cost.py`, `report/build_exec.py`, report 13.4)
Request: test the effect of slippage before any new signal. 1-minute Binance perp klines (first 30 min of every entry and exit 4h bar) for the 1659 frozen-rule trades of the 50 perps (3318 downloads, none missing, cache data/exec1m/exec1m.pkl, gitignored). Spread = Corwin-Schultz (likely overstated), latency = fill at 1st-minute close or 5-min VWAP vs the 4h open: measured. Impact = Y*sigma_day*sqrt(Q/ADV), Y 0.5 / 1, Q = capital/50: MODELLED (no order book).
Measured (2022-2026 Sharpe 1.06, +2.03 %/trade after 0.1 %/side): entry fill at 1-min close +0.03 %, 5-min VWAP +0.07 % (p90 +0.6 %); CS full spread 0.11 % entry, 0.06 % exit. Spread + 5-min VWAP = 0.13 %/side extra -> Sharpe 0.94.
With impact (spread + lat5 + impact), Sharpe Y=0.5 / Y=1: Q=$10k 0.92 / 0.89; $100k 0.87 / 0.79; $1M 0.71 / 0.48; $10M 0.21 / -0.51. Flat extra cost: +0.5 %/side Sharpe 0.56, +1.0 % Sharpe 0.06 (break-even).
By ADV tercile mean trade +2.1 % (low, median ADV $37M), +2.7 % (mid), +1.1 % (high): edge not confined to illiquid coins.
Verdict: the edge survives realistic costs at small/medium size (capital up to ~$5M), does not scale to ~$50M+; impact coefficient is the main uncertainty; funding not included. Report: subsection "Execution costs" (sec:exec), summary bullet, reproduce row.

### 2026-12-23 (later) - Control: model sizing against a plain volatility weighting (`run_volsize.py`, `report/build_volsize.py`, report 7.2)
Request: test the size by volatility targeting of the breakout (no model) as a control of the frozen model sizing. Frozen-rule trades of the 50 perps, 1426 walk-forward test trades 2022-2026 (data to 2026-12-23; equal-weight Sharpe 0.97). Weights normalised to mean 1: vol = clip(m/sigma, 0, 2) (sigma = std of 100 previous 4h returns, m = median sigma of the block's training trades), model = clip(p/b, 0, 2) (logit walk-forward), both = product.
Results: Sharpe equal 0.97, vol 1.11 (gain +0.36 pt/trade, week p 0.097, shuffle 0.029), model 1.11 (+0.39, 0.002, 0.000), both 1.23 (+0.70, 0.011, 0.000). Mean return by sigma tercile +3.2 / +2.3 / +0.6 %. corr(model weight, vol weight) 0.02; model gain inside sigma terciles +0.37 pt, week p 0.002 -> not a volatility proxy. Gains positive in each year 2022-2026 for all three.
With the $5M-capital cost scenario (spread + 5-min fill measured, impact modelled Y 0.5 / 1): Sharpe equal 0.79 / 0.73, vol 0.95 / 0.89, model 0.94 / 0.88, both 1.08 / 1.01.
Verdict: volatility weighting alone is as good as the model on Sharpe, weaker on significance; the two are nearly independent and the product is best. The product is a fourth weighting chosen after seeing the parts: hypothesis, NOT frozen; the frozen rule (frozen_size.json) is unchanged. Report: subsection 7.2 (sec:volsize), reproduce row.

### 2026-12-23 (later) - Second frozen sizing rule: model x volatility (`frozen_size_vol.py`)
Request: freeze the product of 7.2 as a second rule, parallel to the first. Same freeze time 2026-12-23 16:00, same trades, same stored logistic model (frozen_size.json unchanged). w = clip(p/b,0,2) * clip(m/sigma,0,2) / c; m = 0.01901 (median sigma of the 1657 training trades), c = 1.1842 (mean product over the 1426 walk-forward test trades), max weight 2.31. `results/frozen_size_vol.json` stores code hashes (incl. frozen_size.py and the hash of frozen_size.json).
Baseline (walk-forward 2022-2026, 1426 trades, in sample for the choice of the product): Sharpe 0.97 equal, 1.11 model, 1.23 product; gain/trade +0.70 pt (week boot 5th pct +0.20, p 0.013) vs +0.37 for the model.
Pre-registered verdict at 200 forward trades: accept if gain > 0, boot 5th pct > 0, shuffle p < 0.05; reject if gain <= 0; volatility factor retained only if gain(product) > gain(model alone) on the same trades. First score: 0 forward trades. Scoring path checked on 2025+ trades (in sample, not evidence): runs, n=528. Update: fetch_perp_klines.py, frozen_size.py, frozen_size_vol.py. Report: subsection "Fourth freeze" (sec:freezesizevol).

### 2026-12-23 (later) - Control: does a better volatility forecast improve the volatility factor? (`run_volforecast.py`, `report/build_volforecast.py`, report 7.3)
Request: test offline a volatility forecast (idea from quant_crypto/supervised: volatility is the only replicated predictable quantity) and plug it in the model x volatility weights; frozen rules untouched.
Forecast: target = log realised vol over the next 24 4h bars (the holding period), 50 perps pooled, 480 659 bars, yearly walk-forward 2021-2026 (train targets ended 2 d before block), ridge (alpha 10) on HAR (1 d, 1 w, 1 m, 4 m), + EWMA and Parkinson range, + volume dispersion and BTC EWMA vol. Null = best EWMA (half-life 18 of 6/18/60/180), all recalibrated by regression; lag control = every feature lagged 1 more bar (nulls too).
Results: MSE of log vol: frozen sigma(100) 0.185 (-10 % vs EWMA), EWMA18 0.168, HAR 0.159 (+5.6 %), HAR+range 0.156 (+7.5 %), +volume/BTC 0.155 (+7.8 %); week-block 5th pct of the error difference > 0; with lag 1: +5.5 / +7.3 / +7.5 %. IC 0.640 (EWMA) -> 0.660-0.672. Volume dispersion adds only 0.3 pt (the quant_crypto volume effect on vol-of-vol does not carry here). On the 1 618 entry bars IC 0.645 -> 0.653-0.663, MSE 0.202 -> 0.188-0.196 (not tested alone).
Sizing, same 1 426 trades: Sharpe both-frozen-sigma 1.23, EWMA18 1.26, EWMA60 1.26, HAR 1.26, HAR+range 1.25, full 1.24; gain +0.70 / +0.76 / +0.76 / +0.71 / +0.71 / +0.68 pt; difference vs frozen sigma -0.03 to +0.06 pt, week p 0.18-0.62 (none significant); $5M costs Y0.5/1: 1.08/1.01 -> 1.08-1.11 / 1.01-1.04. Weights correlation with frozen 0.95-0.96. Oracle (realised future vol over the hold) loses: Sharpe 0.09, gain -1.87 pt (Spearman future vol vs trade return +0.21: winners are high-vol trades) - not an upper bound.
Verdict: better volatility forecast is real (replicates the quant_crypto result at 4h, 50 coins) but brings no measurable gain to the breakout sizing; second frozen rule unchanged, nothing newly frozen. 5 forecasts x 7 weightings on the same trades. Report: subsection 7.3 (sec:volfc), summary bullet, retain-table row, reproduce row.

### 2026-12-23 (later) - Reinforcement learning considered, not run (report 7.3, retain table)
Opinion recorded after 7.3: RL for the sizing is a contextual bandit on 1 426 trades (~200 weeks), same problem as the logistic model; non-linear models did not beat the logistic one, a better volatility forecast gave no sizing gain, quant_crypto RL ablation K=1 negative (D -0.136, ~99 h GPU). Next candidate instead: a new information source (taker-buy volume, open interest, funding) with lag control and freeze; exit-time hazard model as supervised alternative. Waiting for the forward verdicts (200 / 100 trades). Report: sentence in 7.3 verdict, retain-table row "Not run".

### 2026-12-23 (later) - Aggressive (taker) buy volume as a model input (`fetch_taker.py`, `run_taker.py`, `report/build_taker.py`, report 7.4)
Request: test taker-buy volume as an input feature. Data: field 9 of Binance perp 4h klines for the 50 coins (data/perp4h_taker, gitignored; stored volume equal except 1 bar in 15 000; no event with a missing value). Features written before the run, known at the close of the bar before entry: tbz1 (taker share of the signal bar), tbz6 (6-bar mean share), flow12 (net taker flow over the 12 breakout bars / volume), each z-scored against the 100 previous values.
Model: frozen logistic (11 features) vs 14 features, yearly walk-forward, same 1 426 trades. Controls: features lagged 1 more bar; 100 draws of 3 random normal features.
Results: Sharpe model 1.11 -> 1.10, product with volatility 1.23 -> 1.22; gain +0.39 -> +0.37 pt (change -0.02, week p 0.68; lag 1: -0.03); 70 % of random draws give a change >= the observed one (random mean 0.00, sd 0.04 pt). Rank correlation feature-return: +0.001 / +0.008 / -0.016, terciles flat (+2.0 / +2.0 / +2.1 %), sign changes by year. Logistic coefficients small (-0.10, +0.11, -0.08).
Verdict: no information in 4h taker share for sizing; nothing frozen, no rule changed. Not excluded: faster time scale (1-minute flow, order book), open interest, funding as inputs (untested). Report: subsection 7.4 (sec:taker), summary bullet, retain row "Drop", reproduce row.

### 2026-12-23 (later) - Funding and open interest as model inputs (`fetch_oi_funding.py`, `run_oi_funding.py`, `report/build_oi_funding.py`, report 7.5)
Request: test open interest and funding as inputs. Data: funding = quant_crypto perp_universe settlements (exported to data/perp4h/fund-*.pkl, extended to 2026-12-23 with the public fapi; 0.5 % of events missing). Open interest is NOT in the quant_crypto / herc_llm data folders: downloaded from the public data.binance.vision daily 'metrics' archives (5-minute, last record per 4h bar; altcoin archives start Dec 2021-early 2022, so 1 435 of 1 659 events have it; 1 213 walk-forward trades 2023-2026). All variants trained and tested on the same events.
Features written before the run (known at the entry open): fund_last, fund_3d (z vs 100 previous settlements), fund_lvl; oi_chg6 (24 h log change, z), oi_chgbo (12-bar window, z), oi_rel (level vs 100-bar mean). Logistic 11 vs 14/17 features; lag-1 control; 100 draws of 3 / 6 random features.
First run (all events, missing filled 0, no cut): OI model worse than random (change of gain -0.12 pt; heavy tails to 38; 233 events without OI filled with zero in training). Second run (reported): z-scores cut at +-5, events without OI removed from every variant.
Results: Sharpe model 1.11 (ref), +funding 1.11, +OI 1.09, +both 1.09, lag1 1.10; product 1.23 / 1.23 / 1.21 / 1.22 / 1.23. Change of gain (week p): funding -0.02 (0.56), OI -0.01 (0.54), both -0.01 (0.52); product 0.00 / +0.06 (0.28) / +0.06 (0.29). Random draws do better in 65 % (funding), 47 % (OI model), 5 % (OI product, 1 of 6 comparisons). Frozen model trained on all events: +0.03 pt, so the restriction costs nothing.
Rank correlations with the trade return: OI change 24 h -0.15, 12-bar -0.14, level -0.15, negative in every year 2023-26 (oi_chg6 -0.15 / -0.11 / -0.23 / -0.17); terciles +3.4 / +2.2 / +1.2 %; partial given the model p -0.13 / -0.12 / -0.13 (corr with p -0.28); largest logistic coefficient (-0.30). Funding +0.06 / -0.01 / -0.03, signs change.
Post hoc (designed after seeing the correlations, eighth weighting on these trades): weights x {1.5, 1, 0.5} by walk-forward tercile of oi_chg6. Gain +0.32 pt model (p 0.11), +0.33 pt product (p 0.05); by year product +0.19 / +0.19 / +0.93 / +0.24, model +0.12 / +0.41 / +1.11 / -0.10; Sharpe 1.13 and 1.23 (almost unchanged; gain from few large trades, mostly 2025); $5M costs product 1.11 / 1.05.
Verdict: funding no information; OI no gain through the logistic (it learns the sign, the effect is on the size - not tested). Tercile tilt = hypothesis, not frozen; can be frozen as a third rule and scored forward if wanted. Nothing frozen, no rule changed. Report: subsection 7.5 (sec:oifund), summary bullet, retain rows (Drop; Hypothesis), reproduce row.

### 2026-12-23 (later) - Third frozen sizing rule: model x volatility x open-interest tilt (`frozen_size_oi.py`)
Request: freeze the tercile tilt of 7.5 for a forward test. Same freeze time (2026-12-23 16:00), same trades; frozen_size.json and frozen_size_vol.json unchanged (hashes stored, plus run_oi_funding.py, run_taker.py, fetch_oi_funding.py). w = clip(p/b,0,2) * clip(m/sigma,0,2) * tilt / c3; tilt 1.5 / 1 / 0.5 for oi_chg6 (z, cut +-5) <= 0.513 / <= 2.342 / above (terciles of the 1 435 events with OI closed before the freeze); c3 = 1.2146 (mean of the product over the 1 213 walk-forward trades with OI); max weight 3.93; missing OI -> tilt 1, counted.
Baseline (in sample, tilt designed after the data): Sharpe 0.96 equal, 1.23 rule 2, 1.23 rule 3 (1.24 fixed cuts); gain +0.70 pt (rule 2) vs +1.03 pt (yearly cuts; +1.06 fixed), week boot 5th pct +0.16, p 0.026. Tilt shares 34 / 34 / 32 %.
Pre-registered verdict at 200 forward trades: accept if gain > 0, boot 5th pct > 0, shuffle p < 0.05 AND gain > gain of rule 2 on the same trades; reject if n >= 200 and gain <= 0 or <= gain of rule 2. First score: 0 forward trades. Forward OI read from the public daily archive (fetch_oi_funding.oi(trades), trades scored only once closed); fapi openInterestHist was rejected (snapshot stamped at the entry open differs by 5 minutes, WLD example flipped tercile). Scoring path checked on trades since 2026-06 (in sample, not evidence): runs, n=155.
Update: fetch_perp_klines.py; frozen_size.py; frozen_size_vol.py; frozen_size_oi.py. Report: section "Fifth freeze" (sec:freezesizeoi), 7.5 wording, retain row, reproduce row.

### 2026-12-23 (later) - Out-of-sample test of the open-interest tilt on 8 other coins (`fetch_oi_oos.py`, `run_oi_oos.py`, report 7.5)
Request: validate the tilt (rule 3) on coins not in the 50-perp sample, gently on Binance (user afraid of being kicked). No open interest exists in the quant_crypto / herc_llm data folders (code only), so the 8 original coins (BTC ETH BNB ADA DOT SOL XRP LINK, spot 4h bars local, none in the 50) were used; their OI downloaded from data.binance.vision daily metrics, 3 threads, 0.15 s pause per request, automatic stop on repeated errors (about 7 000 requests, 0 errors, no throttling). Archives start Dec 2021-Jun 2022 (BTC Jan 2021).
Criteria written in the script before the run: frozen cuts (0.513 / 2.342) and multipliers 1.5/1/0.5, no refit; confirmed if Spearman(oi_chg6, ret) < 0 with one-sided permutation p < 0.05 AND tilt gain > 0 with week-block boot 5th pct > 0.
Results: 304 of 570 events (to 2026-02-27). rho -0.016 (p 0.38) vs -0.15 on the 50 coins; by year +0.22 / -0.09 / -0.15 / +0.02 / +0.20 (2022-26); terciles +1.1 / +3.0 / +0.2 % (n 114 / 123 / 67); tilt gain +0.04 pt, boot5 -0.26 pt, week p 0.41, shuffle p 0.40. Power: SE of rho ~0.06, a true -0.15 detected ~80 %.
Verdict: NOT confirmed. Rule 3 stays frozen and is scored forward, but confidence is lower (effect possibly specific to small coins, spot-vs-perp mismatch, or chance among the weightings tried). Files results/oi_oos.json, results/oi_oos_trades.csv. Report: paragraph in 7.5, summary bullet, retain row, reproduce row.

### 2026-12-24 - Long/short ratio of the top traders on the 8 original coins (`fetch_toptrader.py`, `run_toptrader.py`, report 7.5)
Request: test the top-trader long/short ratio on the 8 coins. Data: same data.binance.vision daily metrics archives as the OI test (3 threads, 0.15 s pause, auto-stop; ~7 000 requests, 0 errors); kept ta/tp (top traders by accounts / positions) and also ga (all accounts) and tk (taker ratio) in data/perp4h_ls (gitignored), the last two NOT tested.
Features written before the run: log ratio level and 24 h change (z vs 100 previous bins, cut +-5), accounts and positions = 4 features; two-sided, threshold 0.05/4; 'signal' also needs the same sign in every year with >= 40 trades and with the feature lagged one more bar.
Results (262 trades, 2023-2025 years >= 40): rho +0.04 (p 0.49), -0.03 (0.66), -0.04 (0.46), -0.01 (0.93); lag-1 +0.10, -0.03, +0.02, -0.03; tercile means not monotonic; yearly signs change (tp_lvl -0.03 / -0.26 / +0.06). corr(ta_lvl, tp_lvl) 0.20. Power: SE ~0.06, |rho| 0.15 found about half the time at the corrected threshold.
Verdict: no information; nothing frozen, no rule changed, not extended to the 50 coins. Report: paragraph in 7.5, retain row (Drop), reproduce row.

### 2026-12-24 (later) - Report rewritten with the herc_llm report skill (`report/2026-12-24/`)
Request: redo the report with the report skill of herc_llm. New folder: mad_btc_report.tex (English, `cours.sty`), numbers script `build_report.py` (all prose numbers are macros in `mad_btc_macros.tex`, read from results/*; no new computation, no new trial), 6 figures (MAD, growth/drawdown/calendar years vs BTC and a BTC control at the same volatility, walk-forward, gate, sizing, execution), 6 toy drawings, tables copied from 2026-10-25 for the appendix plus `tab_freezes.tex`.
Structure: one question per section, `idee` box -> figure -> `analyse` box; 10 retained points; limits; appendix with glossary, definitions with hand-checked examples, secondary tables, errors found, reproduce, state on 2026-12-24 (0 forward trades for all five freezes). Net beside gross: 0/10/20/30 bps (gross per trade is estimated = net + 0.2 pt). Not computed: Sortino/Calmar/Omega. References written from memory, not checked (Bailey-Lopez de Prado 2014, Lopez de Prado 2018, Moskowitz-Ooi-Pedersen 2012, Hurst-Ooi-Pedersen 2017, Corwin-Schultz 2012, Toth et al. 2011, Pardo 2008). The 2026-10-25 report is kept unchanged.

### 2026-12-24 (later) - All-accounts and taker long/short ratios on the 8 original coins (`run_ls_others.py`)
Request: test the taker ratio. Data: already in data/perp4h_ls (ga = all-accounts count ratio, tk = taker volume ratio); no download. Same protocol as run_toptrader.py, criteria written in the script header before the run: 4 features (ga_lvl, tk_lvl, ga_chg6, tk_chg6; z vs 100 previous bins, cut +-5), two-sided, threshold 0.05 / 4 = 0.0125, same sign in every year with >= 40 trades, lag-1 check; same cut (trades closing before 2026-02-28).
Results (298-304 trades, 2022-2025): rho -0.008 (p 0.88), -0.051 (0.39), -0.043 (0.45), -0.018 (0.75); lag-1 +0.03, -0.03, +0.02, -0.11 (p 0.07); tercile means not monotonic (e.g. tk_lvl 1.8 / 2.2 / 1.0 %); yearly signs change (ga_lvl -0.37 in 2022, +0.13 in 2025); corr(ga_lvl, tk_lvl) -0.02.
Verdict: no information (0 of 4 hints, 0 signals). Nothing frozen, no rule changed, not extended to the 50 coins. File results/ls_others.json. Report not updated (the 2026-12-24 PDF has one sentence on the top-trader ratio only).

### 2026-12-24 (later) - Detailed report (76 pages) and the report-detailed skill (`report/2026-12-24/mad_btc_report_detailed.pdf`)
- Two PDFs from one source: `mad_btc_report.pdf` (19 pages, unchanged) and `mad_btc_report_detailed.pdf` (76 pages, switch `\ifdetailed`). Part II holds 39 studies in three chapters (A MAD and learning on MAD, 14 studies; B breakout, 11; C sizing, costs, freezes, 14), each with a verdict card and 8 parts (question, protocol, pre-registered criteria, results, doubts and controls, errors, decision, open).
- Written by three Sonnet subagents (one chapter each, own `build_detail_{A,B,C}.py`, macros `detail_*_macros.tex`, `studies_*.json`); `build_detailed.py` writes the verdict table, runs the lint and writes the AI twin `mad_btc_report_detailed.md`.
- Lint: 0 blocking; 81 warnings (unused macros, digits inside formulas and column specs). Build: 0 errors, 0 overfull, 0 undefined.
- Known weak points: numbers found only in this log are marked "figure from the research log, no result file kept" (all of A01-A05, parts of A09/A10, B02, B06, B07, B10, C01, C09, C11, C07 reinforcement-learning figures); log and result files differ by 0.01 to a few points in places (B04 lost-year buy-and-hold mean -42 % in log vs -49.9 % in table; 8-coin buy-and-hold Sharpe 0.88 in log is the 50-coin value, 0.79 for 8 coins; funding counts 2173 vs 2214 recomputed). The text states both values. Chapter B did not cover the lookback ensemble, exposure-matched drawdown and dz forward test (covered in A10).
- Skill `report-detailed` installed in herc_llm `.claude/skills/` (not committed there: that repo has unrelated changes) and linked from `report`. Methodology: studies registry, claims status, verdict cards, blocking lint, per-chapter Sonnet writers, AI twin.
- `studies_*.json` are ignored by `.gitignore` (`*.json`): added with `git add -f`.

### 2026-12-24 (later) - Survivorship-free universe: the frozen breakout on every liquid Binance USDT perpetual, delisted included (`fetch_universe.py`, `run_pit_universe.py`)
Request: build a universe without survivorship bias. Data: data.binance.vision monthly 4h klines, all USDT perpetual symbols ever listed (935 listed, 685 kept after removing 248 tokenised stocks / commodities and stablecoin or metal underlyings; 22 650 files, 185 MB, 3 threads, 0.25 s pause, 0 rate-limit errors; 41 files with non-ASCII symbol names needed URL quoting). Data to 2026-11-30 (last complete month). Status on 2026-12-24 from exchangeInfo: 170 of 685 are DEAD (delisted, or SETTLING = delisting announced). Files in data/perp_pit (not versioned).
Protocol (criteria written in the script header before the first run): frozen rule unchanged (breakout_events), point-in-time top 50 by mean quote volume of the 180 bars before each month, trades from 2020-02. C1 ALL mean > 0 and week-block bootstrap 5th pct > 0 with >= 1500 trades; C2 same on NEW coins (never used in earlier studies); C3 alive - dead bias material if 5th pct > 0.5 pt; C4 BTC>SMA50 gate kept - blocked 5th pct > 0. Verdict: confirmed if C1 and C2, weakened if C1 only.
Results (measured): ALL 2 502 trades on 312 coins, mean +1.94 % net (week-block 5th pct +0.71): C1 true. ALIVE +2.07 % (2 227), DEAD +0.89 % (275, 5th pct -1.37). C3: alive - dead +1.19 pts, 90 % [-0.93, +3.48]: not material. NEW coins (1 017 trades, 254 coins): mean +0.06 %, 5th pct -1.76, median -2.3 %: C2 false. OLD coins (the 58 of earlier studies, 1 485 trades): +3.23 % (5th pct +2.00). C4: gate kept +3.00 % (1 867) vs blocked -1.15 % (635), diff 5th pct +0.53, p 0.03: confirmed. By year ALL: 2020 +2.7, 2021 +5.9, 2022 -1.6, 2023 +1.9, 2024 +2.0, 2025 +2.9, 2026 -1.5 %; 2022 on only: +0.95 % (5th pct -0.53); NEW 2022+: -0.79 %. Equal-weight portfolio over eligible coins: Sharpe 0.90 (2022+: 0.38), 13 %/yr, max DD -23 % (earlier 50-coin Sharpe 1.40 is not comparable: other coins, other period, no point-in-time selection). Variants: top 100 +1.68 % (5th pct +0.60); 0.2 %/side +1.75 % (5th pct +0.47); top 10 +3.97 % on 522 trades (NEW coins in top 10: tiny n, +28.9 %, not interpretable). 82-97 % of the point-in-time top 50 are still alive today (by year).
Post hoc (not a criterion, after seeing the result): OLD - NEW +3.18 pts per trade, 90 % [+1.15, +4.91], p 0.008. The edge sits on the coins chosen earlier (popular, still listed, picked with hindsight), not on the delisted ones per se: selection of the coin list matters more than delisting. NEW coins by year: +3.6, +1.3, -4.9, +0.8, +0.8, +4.9, -6.1 %.
Verdict: weakened. Pre-registered verdict 'weakened' (C1 yes, C2 no). The rule keeps a positive expectancy on a point-in-time universe, but the earlier per-trade gains (2.0-3.2 %) were inflated by the choice of coins; on coins never looked at the gain is about zero in 2022-2026, and the portfolio Sharpe falls to 0.38 since 2022. The gate is confirmed on this universe. Nothing is frozen, no rule changed. Caveats: SETTLING counted as dead (information known only at the end), monthly eligibility, entry ranks use quote volume (wash trading not modelled), funding not modelled, a coin in a trade at delisting is not liquidated separately (last bar used), the 5 forward freezes are unchanged. Files: results/pit_universe.json, results/pit_universe_trades.csv.

## 2026-12-24 (later) - Volume-weighted portfolio on the survivorship-free universe (`src/meta_labeling/run_pit_volweight.py`)
Question (user): weight the point-in-time top 50 by liquidity like a cap-weighted index fund instead of equal weight. Market capitalisation per date is not in the data: proxy = mean quote volume of the 180 bars before the month (the ranking variable). Same trades as run_pit_universe.py (2 502 + 2 after the BTC gate warm-up: n 2 504 in V2), nothing refitted. Pre-registered in the script header: EW, VW (weight ~ volume), SQRT (weight ~ sqrt volume); V1 = Sharpe(VW) - Sharpe(EW) week-block bootstrap 5th pct > 0 ('helps'); V2 = Spearman(log volume, trade return) permutation p < 0.05.
Measured: EW Sharpe 0.92 (2022+ 0.38), CAGR 13.5 %, max DD -23 % (0.92 here vs 0.90 in the earlier study: bars with total weight <= 0.5 dropped, same trades). VW Sharpe 1.25 (2022+ 1.17), CAGR 17.1 %, DD -20 %; SQRT 1.12 (2022+ 0.74), CAGR 15.5 %, DD -23 %. VW - EW +0.33, 90 % [-0.10, +0.73] -> V1 'no gain' (pre-registered verdict). SQRT - EW +0.20, 90 % [+0.02, +0.37] (5th pct just above 0; secondary weighting, 2 comparisons made). V2: rho -0.031, p 0.12 -> volume does not predict the trade return; volume-weighted trade mean 1.74 % vs plain 1.94 %, difference 90 % [-1.19, +0.74] pts.
Reading: the Sharpe gain of VW is not an information effect (V2 null, trade-level mean not higher). VW puts on average 62 % of the weight on the two largest coins (EW 5 %), so it is mostly the BTC/ETH breakout, which is also why the 2022+ Sharpe is 1.17: few coins, few trades, not explained further here (hypothesis: lower weight on noisy small altcoin trades; not tested, no extra trial run). Weight on coins dead today: 3.7 % (VW) vs 11.3 % (EW). Caveats: volume is a proxy for capitalisation, market impact not modelled (would favour VW, capacity), funding not modelled, SETTLING counted as dead. Nothing frozen. Files: results/pit_volweight.json, results/pit_volweight_series.csv.

## 2026-12-24 (later) - Survivorship-free universe added to both reports
Short report (20 pages): new Section 6 with figure fig_pit and macros from results/pit_universe.json (numbers script build_report.py); resume, question list, contributions, eleven points, limits, next step, reproduce line and state updated. Detailed report (81 pages, 41 studies): chapter D (D01 point-in-time universe, D02 post-hoc selection effect, marked hypothesis) written by a Sonnet agent, build_detail_D.py, verdict table and lint rebuilt (0 blocking, 85 warnings). Both PDFs: 0 errors, 0 undefined references, 0 overfull boxes. Not done: Haiku reread / comprehension test on the detailed PDF; 7 bibliography entries from memory unchecked; numbers found only in this log (portfolio 13 %/yr, DD -23 %, alive share 82-97 %, download counters) are marked as such. The volume-weighted portfolio (previous entry) is in neither report yet. The D02 bootstrap recomputed with 20 000 draws gives +3.18 pts, 90 % [+1.13, +4.95], p 0.010 against the entry above (+3.18, [+1.15, +4.91], p 0.008): bootstrap noise.

## 2026-12-24 (later) - Volume-weighted portfolio added to both reports
Short report (20 pages): one point added to Section 6, macros from results/pit_volweight.json (build_report.py), conclusion point 9 and reproduce line updated. Detailed report (84 pages, 42 studies): record D03-volume-weighted (about 2 pages, Sonnet agent), with a Sharpe-by-year table (VW above EW in 6 of 7 years, 2021 the exception); the paired bootstrap recomputed with 20 000 draws gives [-0.10, +0.75] for VW (script: [-0.10, +0.73]) and [+0.03, +0.37] for SQRT (script: [+0.02, +0.37]): noise. 'Mostly BTC and ETH' for the two largest weights comes from the log and is marked unverified in the record. Both PDFs: 0 errors, 0 undefined, 0 overfull; lint 0 blocking, 85 warnings. Still open: Haiku comprehension test, 7 unchecked references.

## 2026-12-24 (later) - Frozen breakout on a period never used: Binance spot 2018-01 to 2019-08 (`src/meta_labeling/fetch_spot_old.py`, `run_spot_old.py`)
Why: all earlier tests start in 2019-09 or later on perpetuals; waiting for forward trades is slow. Data: data.binance.vision spot 4h, 723 USDT pairs listed (3 788 spot symbols), only 502 monthly files with month <= 2019-08 on 66 symbols (48 with > 300 bars used); 0 rate-limit errors (3 threads, 0.25 s pause), ~10 min listing + 3 min download. Frozen rule unchanged (breakout_events), point-in-time top 20 by 180-bar quote volume (the 2018 universe is small: months with fewer than 20 eligible coins use all of them; eligible per month min 0, median 18, max 20), 0.1 %/side. Criteria written in the script header before the run (N >= 200 trades, S1 mean > 0 with week-block 5th pct > 0, S2 random-entry p < 0.05, S3 gate).
Measured: 197 trades on 27 coins, mean net +0.50 % per trade, week-block 90 % [-3.14, +3.71], win rate 46 %. By period: 2018 H1 -0.41 % (22 trades), 2018 H2 -2.46 % (52, 5th pct -12.4), 2019 Jan-Aug +1.91 % (123, 5th pct -2.4). S2 random entries on the same coins and counts: mean -0.51 %, 95th pct +0.92 %, observed +0.50 %, p 0.122. S3 gate: kept +1.23 % (128) vs blocked -0.86 % (69), diff 5th pct -5.44, p 0.315. Equal-weight portfolio: Sharpe 0.21, max DD -21 %, total +4 % against hold of the eligible coins Sharpe -0.32, max DD -91 %, total -73 %. Busiest coins ETH 16, BNB 15, LTC 13 trades.
Verdict (pre-registered): inconclusive, because N = 197 is below the 200 trades required (S1 false, S2 false, S3 false as well). Reading: the point estimate is positive and above random entries (+1.0 pt), the interval is far too wide to separate it from zero or from the +1.9 % found on perpetuals since 2020; the rule did not lose money in a market where holding lost 73 % (strategy total +4 %, mostly flat), which is expected of a rule that is mostly out of the market and is not evidence of edge. The threshold was not changed after the result. Caveats: spot (no funding, thinner volume), universe of 6 to 20 coins, deadness after 2019-08 unknown, the archive keeps few delisted pairs (one pair ends 2018-11). Nothing frozen. Files: results/spot_old.json, results/spot_old_trades.csv; data/spot_old is not committed (data/ is ignored).

## 2026-12-24 (later) - Funding charged on the survivorship-free trades (`src/meta_labeling/fetch_funding_pit.py`, `run_pit_funding.py`)
Data: monthly funding archives of data.binance.vision for the (coin, month) pairs spanned by the 2 502 trades and not covered by data/perp4h/fund-*.pkl: 895 files asked, 886 downloaded, 7 absent (404), 0 rate-limit errors (3 threads, 0.25 s pause); 310 coins with funding, 11 trades (0.4 %) without funding (counted as 0). Convention fixed in the script header: a long pays rate x notional at every settlement s with t_in < s <= t_out, constant notional, net = ret - sum of rates. Criteria written before the run: F1 mean net after funding > 0 with week-block 5th pct > 0; F2 drag > 0.5 point is material; verdict holds / weakened / fails.
Measured: mean funding per trade -0.007 pt (longs receive on average), median +0.119 pt, 5th/95th pct -0.67/+1.17, positive in 82 % of trades; the mean is pulled down by a few trades on crashing or squeezed coins with funding of -20 % to -40 % (LAB, MYX, ENSO, AIA, PIPPIN), where a constant notional is wrong. Trimmed mean (1 %-99 %) +0.127 pt. Same 24-bar funding on all eligible bars: +0.049 pt. After funding: ALL +1.95 % per trade (5th pct +0.69; before +1.94 %), OLD +3.17 %, NEW +0.17 % (5th pct -1.67), ALL 2022+ +1.16 % (5th pct -0.30), NEW 2022+ -0.40 %. By year (before -> after): 2020 +2.72 -> +2.40, 2021 +5.88 -> +5.20, 2022 -1.55 -> -1.48, 2023 +1.94 -> +2.06, 2024 +1.96 -> +1.75, 2025 +2.87 -> +3.40, 2026 -1.45 -> -0.75. Equal-weight portfolio Sharpe 0.90 -> 0.90 (2022+ 0.38 -> 0.49), 13 %/yr, max DD -18 %.
Sensitivity added AFTER seeing the heavy tail (not a criterion): notional following the price: mean funding -0.13 pt, median +0.117, 1st/99th pct -7.8/+2.5; net mean +2.08 %, 5th pct +0.74.
Verdict (pre-registered): holds (F1 true, F2 not material). Reading: funding is not what limits the rule on this universe (the typical trade pays about 0.12 pt, a sixteenth of the mean gain); the average hides a few extreme negative-funding trades, so the median and the trimmed mean are the safer figures. The weakening found before (new coins about zero since 2022) is unchanged by funding. Caveats: constant notional, 11 trades without funding, funding of delisted coins up to the last archive month, SETTLING counted as dead, volume as ranking. Nothing frozen. Files: results/pit_funding.json, results/pit_funding_trades.csv.

## 2026-12-24 (later) - Funding and spot 2018-2019 added to both reports
Short report (20 pages): section 6 gets two bullets (funding: holds; spot 2018-2019: inconclusive), limits/reproduce/state lines updated. Detailed report (90 pages, 44 studies): records D04 (funding) and D05 (spot 2018-2019) written by a Sonnet agent, D01/D03/chapter intro point to D04. Corrections found while writing them: 7 trades (not 5) have funding below -20 % (also TRB, ORCA); the price-following sensitivity is driven by one MYX trade (+963 % return), and the constant-notional net mean without it is +1.55 %; funding stays negative in 2025-2026 even without the extreme trades (-0.26 and -0.42 pt), so the 2022+ Sharpe rise 0.38 -> 0.49 is regime, not edge; in the spot study July 2018 has 0 eligible coins (174-bar requirement), so "6 to 20 coins per month" in the entry above is wrong: the minimum is 0 (5 in the first month). No verdict changed.

## 2026-12-24 (evening) - Sixth frozen forward test (point-in-time top 50) and one command for all forward tests (`src/meta_labeling/fetch_pit_live.py`, `frozen_pit.py`, `update_forward.py`; idea 01)
Why: the five frozen tests had 0 forward trades; the 8-coin breakout test gets about 5 trades a month (529 trades before 2026-02-28, 41 from 2026-02-28 to its freeze), so its 100 trades need about 18-20 months (estimate; an earlier "about 4 months" was wrong). The point-in-time top 50 gave about 30 trades a month and is the universe that matters after the survivorship study. 0 trades since 2026-10-25 is the market, not a bug: the 8 coins fell 37-46 % from 2026-10-25 to 2026-12-14 and the highest zb was 2.13 (ETH, volume ratio 0.69, below the 1.5 spike).
Data: fetch_pit_live.py copies the archive history of data/perp_pit (to 2026-11-30) once and appends complete 4h bars from the public USDT-perpetual klines endpoint (limit 499, one connection, 0.25 s pause, stop on 403/418/429, 60 s pause if used weight > 1200). REST bars equal the archive bars (BTC, ETH, SOL: same times, relative difference 0 on close, volume, quote volume). First run: 656 live perpetuals, 0 rate-limit errors. Two fixes during the run: symbols with Chinese characters (5 coins, one of them a top-volume coin in 2025) crashed the URL; they are now URL-encoded instead of excluded, because an excluded coin would have been marked 'ended'; and no request is sent when no complete bar can exist.
Freeze (results/frozen_pit.json, freeze_ts 2026-12-24 16:00 UTC, git 1475d36): rule, universe, delisting and scoring as in the script header; nothing fitted. A coin whose last bar is more than 2 days before the universe's last bar has ended and its open trade is scored at the last close (so a delisting cannot hide a loss). Pre-registered verdict: at >= 200 forward trades ACCEPT if mean net > 0 AND week-block bootstrap 5th pct > 0 AND random-entry p < 0.05; REJECT if mean <= 0; otherwise inconclusive.
Baselines (measured at the freeze): 2020-02 to 2026-11: 2 504 trades, 312 coins, mean +1.94 %, bootstrap 5th pct +0.72 %, random p 0.00 (the PIT study had 2 502, +1.94 %, +0.71: the difference is trades near 2026-11-30 that are now closed). Since 2022: 1 820 trades, mean +0.95 %, 5th pct -0.56 %, random p 0.009: on the recent period alone the bootstrap criterion already fails, so the forward ACCEPT is not likely even if the rule still works (expectation written before any forward trade). December 2026 (seen before the freeze, not scored): 12 trades, mean -2.77 %, all vetoed by BTC < SMA300. Eligible coins in 2026-12: 50.
update_forward.py: fetch_pit_live.py; copy of the new bars into data/perp4h (no request; the 3 metal perps not in the live set are asked directly, 3 requests; delisted coins skipped); fetch_klines.py for the 8 spot coins; the six frozen scripts; one line per rule in results/forward_summary.csv plus a market line. Any fetch error stops everything (exit 2). It replaces fetch_perp_klines.py, which continues after an error.
First run (data to 2026-12-24 12:00 UTC): 8-coin breakout 1/100 forward trades (LINKUSDT, entry 2026-12-18 16:00, -2.71 % net); BTC gate 0/100 kept (that trade vetoed); sizing rules 0/200 each; top-50 test 0/200 (just frozen; 0 pending among eligible coins). Market: BTC -38.4 % since 2026-10-25 20:00, above its 50-day mean on 0 % of the last 30 days.
Weekly command: `cd src/meta_labeling && ../../.venv/bin/python update_forward.py`. Funding is not charged in any forward score (study D04: not material). frozen_size_oi.py downloads open interest from the daily archive only when forward trades exist.
Scheduling (same day): systemd user timer mad-forward.timer (~/.config/systemd/user/, Linger=yes so it runs without a login), every Monday 09:00 with Persistent=true: a run missed while the PC is off is done at the next start, and missed weeks are caught up by the fetch scripts (scores use bar times, not the run date). Wrapper src/meta_labeling/run_forward_weekly.sh waits up to 5 min for the network, logs to data/forward_logs/, and after a download stop (exit 2) writes data/forward_logs/STOPPED, which blocks all later runs until deleted by hand. Test run under systemd: exit 0.

## 2026-12-24 (evening) - Review of the forward procedure: four errors fixed, frozen_pit refrozen with the same freeze_ts
Request: verify that no error slipped into the forward work. Checked and correct: the copy of the trade logic for ended coins equals breakout_events (t <= busy, skip if t + H >= n); all new USDT listings since 2026-11 are tokenised stocks (excluded as intended, so 0 new coins is right); the sizing rules read no funding; REST bars equal archive bars.
Facts found (measured): Binance has two kinds of delisting. (a) 143 delisted perpetuals stay in exchangeInfo as SETTLING; archive and endpoint go on with flat zero-volume bars at the last traded price (OMG: 4 011 flat bars since 2025-01-31), so a trade open at the delisting exits at that price, in the study and forward alike: not an error. (b) The 29 coins whose bars stop are all absent from exchangeInfo.
Errors and fixes: (1) a coin leaving exchangeInfo between two weekly runs would lose its last days (often the fall before the delisting): fetch_pit_live.py now takes them from the daily archive (data.binance.vision, from the last bar until a missing day at least 3 days old; ended_done.csv). The same pass found that the monthly archive lacks the last partial month of 4 coins (AERGO +138 bars to 2026-07-23, BDXN +162 to 2026-04-27, BTCST +174 to 2026-07-29, SXP +6 to 2026-06-01); none was in the top 50 in its last months, so the study and all baselines are unchanged (checked: identical to the 4th decimal). For the other 25 the next day is absent from the archive, which confirms their history is complete. (2) frozen_pit.py marked a coin as ended from stale data alone, so one failed download would score an open trade early: ended now also requires 'not TRADING in the latest exchangeInfo'. (3) frozen_size_oi.py calls fetch_oi_funding.oi(), 12 threads and retries after a 429, as soon as forward trades exist: update_forward.py runs it unchanged with the download function replaced (3 threads, 0.25 s pause, stop on 403/418/429; tested on one file). (4) Any download error gave exit 2 and the weekly lock: now exit 2 (lock) only for 403/418/429, exit 1 (retried next week) for other errors (tested with two simulated errors).
Refreeze: frozen_pit.json deleted and rewritten at 16:57 UTC with the same freeze_ts 2026-12-24 16:00 UTC (the 16:00 bar was not closed: no forward bar seen, 0 forward trades), same baselines and eligible list; only the delisting text and the code hashes changed. The two history lines of the first freeze (n = 0) are kept.
Known limit, not fixed (frozen scripts): frozen_size*.py drop the open trade of a perp4h coin whose bars stop (case b), as breakout_events does.
Follow-up (same evening, user request): the limit of frozen_size*.py is fixed in the data, not in the frozen scripts (hashes unchanged, no warning). update_forward.sync_perp4h: a perp4h coin that leaves exchangeInfo after the sizing freeze (2026-12-23 16:00) and whose bars stop gets flat zero-volume bars at its last close up to the universe's last bar, the convention Binance itself uses for SETTLING coins and already present in the study data; listed in data/perp4h/flat_extended.csv. Coins ended before that freeze (EOS, LUNA, MATIC) are not extended, so history, models and baselines are unchanged. Test: a LINK trade cut 10 bars after its entry is dropped without the fix and scored at close[-1]/open[entry] with fees (+1.25 %) with it; no signal on the flat part. Today: no perp4h coin in that case (file empty), forward scores unchanged.

## 2026-12-24 (night) - Forward tests and cumulative-return curves against BTC added to both reports (`src/meta_labeling/curves_vs_btc.py`)
New script curves_vs_btc.py: daily net returns of the frozen strategies on all data to the last bar (2026-12-24 12:00), forward period included, nothing refitted (trades from breakout_events, run_market_state.build/port, frozen_pit.all_trades/gate; equal weight 1/8 or 1/50 per eligible coin, cash when flat, fee 0.1 %/side, funding not charged, trades open at the last bar not counted). Results/curves_vs_btc.csv and .json. Measured (daily Sharpe, sqrt 365): 8 coins from 2019: BTC 37.9 %/yr, DD -77 %, Sharpe 0.84; breakout 30.5 %, -21 %, 1.79; with BTC 50-day gate 24.7 %, -12 %, 1.71 (the gate lowers the drawdown, not the Sharpe, on all data). Top 50 point in time from 2020-02: breakout 12.6 %, -22 %, 1.05; with BTC 300-bar gate 17.2 %, -13 %, 1.56; BTC on that window 26.9 %, -77 %, 0.70. Since 2022: BTC +0.9 %/yr, 8-coin breakout +16.5 %, top 50 +4.1 %, top 50 gated +10.0 %. Forward from 2026-10-26: BTC -39.7 %, 8-coin breakout -0.3 % (one trade, LINK), both gated versions 0.0 % (no trade), top 50 -6.0 % (trades before its own freeze). The breakout lost little because it was out of the market; expected in a fall, not a proof of edge. Check: the 8-coin forward -0.3 % equals the LINK trade -2.71 % / 8.
Short report (22 pages): section 9 rewritten (six rules, update_forward.py and the Monday timer, forward state, the two delisting cases, figure 8 with the curves and the forward zoom), table of freezes with row 6 and the gate count read from its history file, conclusion point 11, limits, next, reproduce and state updated. Detailed report (98 pages, 46 studies): records D06 (forward tests and procedure) and D07 (curves against BTC) written by a Sonnet agent; chapter D intro no longer says nothing is frozen. Numbers computed by the agent and not given before (estimates from past rates, window starts assumed from the baseline names): 100 trades on 8 coins in about 18 months, gate 100 kept in about 23 months, sizing rules 7.9-8.5 months, top 50 6.5 months; 10.8 8-coin trades expected in 60 days against 1 observed; the 50 perpetuals and the top 50 share 14 coins. A first version of the short report used another CAGR convention (first non-zero day, 365.25-day year: 30.9 % instead of 30.5 %); it now reads curves_vs_btc.json like D07.

## 2026-12-25 - Entry by limit order (idea 06): no clear difference, and skipping the missed signals loses 0.6 point per signal (`src/meta_labeling/run_limit_entry.py`)
Question: can a limit buy below the open cut the entry cost of the frozen breakout on the 50 perpetuals without losing the best trades? Data: 1-minute bars of the first 30 minutes of every entry bar (data/exec1m, already cached, no download): 1 659 signals, 2020-07-23 to 2026-12-18 (idea 06 said 2022-2026: wrong, the cache covers all run_newdata events).
Pre-registration (script header, committed in 5b786f7 BEFORE the first run): limit at open x (1 - c x s), s = std of the 100 previous 4h log returns (median 1.9 %), c in {0, 0.1, 0.25}, valid 30 minutes; strict fill = a minute low below the limit, optimistic = low <= limit; not filled: A = market at the close of minute 30, B = skip. Baseline = market at the close of minute 1. Fees 0.1 %/side for the verdict, maker 0.02 / taker 0.05 reported. Primary: c = 0.1, A, strict, 0.1 % fees; verdict from the week-block bootstrap of the difference per signal. Change against idea 06: its offset (0.5 x Corwin-Schultz half-spread) was computed on the same 30 minutes, i.e. data after the order; replaced by the volatility of earlier bars.
Measured: baseline +2.573 % per signal (study price at the 4h open: +2.601 %, so a 1-minute delay costs only 0.03 point). Primary: fill rate 84 %, +2.552 %, difference -0.021 point (5th/95th pct -0.059/+0.018): verdict NO CLEAR DIFFERENCE. Portfolio Sharpe (4h): study 1.32, baseline 1.31, primary 1.30.
Adverse selection, strong: at c = 0.1 the filled signals make +2.15 % per trade and the missed ones +5.05 % (c = 0.25: +1.75 % against +4.45 %, fill 68 %). The breakouts that do not come back to the limit are the best ones. So variant B (skip) loses 0.58 point per signal at c = 0.1 and 1.00 at c = 0.25 (both 95th pct < 0); variant A only recovers the trade at a worse price.
With maker/taker fees: c = 0, A, strict +0.027 point (5th pct +0.001): this is the fee saving (0.03 point), not a price gain. c = 0 optimistic is trivial (the open itself always touches the limit, fill 100 %) and says nothing.
Reading: entry cost at small size is already small (0.03 point for 1 minute of delay); a limit order cannot gain much and must never skip a signal. The cost that limits capacity is impact at large size (run_exec_cost.py), which this test does not address. Not frozen. 24 numbers (6 variants x 2 fill rules x 2 fee sets) reported, only the primary decides. Limits: no order book or queue position, spread not charged to market orders (favours the baseline), 30 minutes of data. Files: results/limit_entry.json, results/limit_entry_trades.csv.

## 2026-12-25 - Limit-order result added to both reports

- Short report (22 pages): Section 8 (execution) gets an item "A limit order does not help" and Table 2 (`tables/tab_limit.tex`, offsets 0 / 0.1 / 0.25 x s: fill, mean of filled and missed signals, difference then market and difference skip, 90% intervals); macros `le*` read from `results/limit_entry.json` by `build_report.py`; `run_limit_entry.py` added to Reproduce.
- Detailed report (101 pages, was 98): record C15 "Entry by limit order instead of market order" placed after C03 (written by a Sonnet agent), tables `C_le_variants.tex` (24 variants) and `C_le_adverse.tex`, figure `fig_c15.pdf`, verdict "negative". Extra numbers computed from `limit_entry_trades.csv`: median study return of filled -0.95% vs missed +1.75%, share positive 47% vs 55%; 5 of 24 variant intervals above zero, 8 below.
- Both builds: 0 errors, 0 undefined references, 0 overfull boxes.

## 2026-12-25 - Coin age (idea 05, closed) and pre-registration of idea 03

**Idea 05, step 1 (descriptive, post hoc)** - `run_coin_age.py`, header committed before the first run (ea8b398; a call bug in the bootstrap, `boot_diff` returns a tuple, was fixed in 28d5fb7 after a first launch that crashed before any output). Trades of the frozen top-50 point-in-time breakout (run_pit_universe.events, unchanged), age = entry minus the first 4h bar in data/perp_pit; 28 trades of BTC/ETH/BCH left out (listed before the archive start, bucket ambiguous). 2 476 trades.

| Age at entry | Trades | Coins | Mean | 90% interval | OLD | NEW |
|---|---|---|---|---|---|---|
| < 6 months | 481 | 218 | +4.14 % | [+0.70, +8.09] | +7.70 % (144) | +2.61 % (337) |
| 6-12 | 441 | 152 | +1.71 % | [-0.43, +3.87] | +4.90 % (211) | -1.21 % (230) |
| 12-24 | 526 | 141 | +1.06 % | [-0.68, +2.75] | +3.28 % (285) | -1.56 % (241) |
| >= 24 | 1 028 | 115 | +1.53 % | [+0.18, +2.84] | +2.13 % (819) | -0.80 % (209) |

- Age >= 12 minus < 12 months: ALL -1.60 pt [-4.01, +0.68]; NEW only -2.27 pt [-6.15, +0.84]. Median age OLD 27.9 months, NEW 10.3.
- Pre-registered trigger for step 2: T1 monotone (false), T2 diff 5th pct > 0 (false), T3 NEW diff > 0 (false). **Idea 05 closed, nothing frozen.**
- Reading: maturity does not explain the OLD-NEW gap. In every age bucket OLD beats NEW by 3 to 6 points, so the gap is the hand selection of the earlier coin list (coins chosen in 2026 among those that did well), not age. If anything young coins do better (wide interval: pumps of new listings).

**Idea 03 pre-registered** - header of `src/meta_labeling/run_old_venues.py` (no code, no download yet): frozen rule on Bitfinex, Coinbase and Bitstamp, USD/USDT pairs, 2017-01 to 2019-08, top 20 point-in-time with one venue per coin and month; same criteria as the Binance spot test (N >= 200, S1, S2 random entry, S3 gate with Bitstamp BTCUSD); Binance not in the verdict; Kraken and Poloniex excluded in advance; the period and venues are not extended to reach 200.

## 2026-12-25 - Frozen breakout on 2017-2019 data of Bitfinex, Coinbase, Bitstamp (idea 03)

Pre-registration: header of `run_old_venues.py` (commit acf1ba7, before any download); download and analysis code committed in 25a8b28 during the download, before any result. `fetch_old_venues.py`: 3 threads (one per venue), pauses 3 s / 0.35 s / 0.5 s, no HTTP 403/418/429. Bitfinex: 195 candidate tickers (current pairs + 2017-2019 tickers listed from memory before the download), 119 with bars; Coinbase: 486 USD products probed (delisted included), 14 with bars before 2019-09; Bitstamp: 118 USD pairs, 5 with bars. Built 125 series of 4h bars (USD pairs; no USDT pair existed then for these coins). Known gap: Bitfinex tBCHUSD returns no candle for 2017-08 to 2018-11 (only the later BAB ticker), so BCH comes from Coinbase/Bitstamp then.

**Pre-registered result** (top 20 point-in-time, one venue per coin and month, 2017-01 to 2019-08, 0.1 %/side): 373 trades on 33 coins, mean **+4.66 %**, week-block 90 % [+1.69, +7.60]; random entries on the same bars +0.93 %, p 0.000; BTC gate kept +5.54 % (266) vs blocked +2.46 % (107), diff 5th pct -1.96 -> S3 not confirmed. N, S1, S2 true -> **verdict: confirmed**. Portfolio Sharpe 1.85 (maxdd -26 %) vs hold of eligible coins 1.47 (maxdd -92 %). 0.2 %/side: +4.46 %. Busiest 3 coins (LTC, ETH, BTC) 23 % of trades; eligible coins per month min 5, median 20.

Reported subsets: 2017 H1 +13.3 % (47), 2017 H2 +9.1 % (77), 2018 H1 +0.0 % (58), 2018 H2 +0.4 % (74), 2019 Jan-Aug +3.3 % (117); overlap with the Binance spot test (same coins, 2018-2019) +1.63 % [-1.49, +4.22] (190 trades), no overlap +7.81 %; coins without a Binance USDT pair +1.99 % [-2.57, +6.24] (68); Bitfinex +3.27 % (300), Coinbase +6.88 % (66), Bitstamp +43 % (7, XRP 2017 and BCH Dec 2018). Pooled with Binance (information) 392 trades, +4.34 % [+1.34, +7.35].

**Post hoc** (`run_old_venues_posthoc.py`, written after the result, verdict unchanged): median trade +0.17 %, mean without the 5 largest +2.79 %. 2017 alone: 124 trades, +10.68 % [+3.94, +17.10], random p 0.000. **2018-2019 alone: 249 trades, +1.66 % [-1.55, +4.31], random +0.41 %, p 0.10; gate kept +0.92 % vs blocked +2.71 %.**

Reading: the pre-registered verdict is *confirmed*, but the gain comes from the 2017 bubble and a few very large trades (XRP May 2017, LTC Dec 2017, ZEC May 2017); in the 2018-2019 bear market the rule is positive and above random entries, but not significant, the same as the Binance spot test (+0.50 %, p 0.12). The BTC gate does not help on this period. Extreme trades were checked against known market moves (no data error found). Nothing is frozen, no rule changed.

Reports (2026-12-25): idea 03 result added to both reports. Short report (`mad_btc_report.pdf`, 22 pages): new item in the point-in-time section, conclusion, next steps and reproduce list updated. Detailed report (`mad_btc_report_detailed.pdf`, 105 pages): new record D08 (`st:D08-old-venues`, pages 87-91, written by a Sonnet subagent, verdict category "no information" because the confirmed verdict rests on 2017), with figure `fig_d08.pdf` and tables `D_ov_*.tex`. Extra numbers from the record: 2017 trades make 76 % of the sum of returns, the 5 largest trades 41 %.

## 2026-12-25 - Pre-registration of two studies: power of the forward tests (idea 08) and symmetric short rule (idea 04)

Written before any computation or download; the criteria are in the script headers and are not changed after the result.

- **Idea 08, power of the forward tests** (`run_forward_power.py`): resample whole weeks of the 2 502 point-in-time trades, centred, plus an effect D; apply the bootstrap part of the frozen ACCEPT rule (the random-entry condition is not simulated, so the power is an upper bound). Grid n 100/200/400/800, D 0 to 3 points, 1 000 samples per cell. Decisions fixed now: P2 says the bootstrap rule is too lenient if P(accept | D=0, n=200) > 0.10; P3 obliges every report of the frozen_pit verdict at n=200 to state the MDE if P(accept | D=1, n=200) < 0.8; P4: if MDE80(200) > 1 point, a separate second look `frozen_pit_extension.py` is committed before the forward sample reaches 100 trades (the n=200 verdict stays the official first one).
- **Idea 04, short breakdown** (`run_short_breakdown.py`): exact mirror of the frozen rule (zb first below -2, volume spike 1.5, short 24 bars, 0.1 %/side), point-in-time top 50 perps 2020-02 to 2026-11, funding received by the short (missing months downloaded by a new `fetch_funding_short.py`, polite). Criteria: S1 mean net after funding > 0 with week-block 5th pct > 0 and >= 500 trades; S2 random short entries p < 0.05; S3 NEW coins mean > 0 with 5th pct > 0. Verdict confirmed (S1, S2, S3) / weakened (S1, S2) / not confirmed.

Also committed at the user's request: `results/frozen_breakout_history.csv` (forward updates 2026-11-16 to 2026-12-24; first forward trade, -2.71 %).

## 2026-12-25 - Result: power of the forward tests (idea 08)

`run_forward_power.py`, `results/forward_power.json` (pre-registered header unchanged; one run, 2 s). Implementation note: adding D shifts the sample mean and every bootstrap mean by exactly D, so one set of 1 000 samples per n gives all D with common random numbers.

- Dispersion: trade sd 26.9 points (heavy tails), 327 weeks; sd of the sample mean 3.77 pt at n=100, 2.69 at 200, 1.87 at 400, 1.34 at 800 (agrees with the history: interval [+0.71, +3.26] at n=2 502 gives about 0.78 pt, scaled to n=200 about 2.75).
- P(accept) at n=200: D=0 0.036, D=1 0.076, D=1.94 (ALL point-in-time) 0.144, D=3.2 (OLD list) 0.31. At n=100 (8-coin test): D=1.94 0.091.
- MDE80: none below 5 points at n=100 and n=200; 4.4 at n=400; 3.2 at n=800. Months needed at 31.4 trades/month (point-in-time): 6.4 for 200, 25 for 800.
- P2 false (false accepts 3.6 % at D=0, the bootstrap rule is not lenient). P3 true: every report of the frozen_pit verdict at n=200 must say that a non-accept does not exclude an edge of 1 point, nor even the historical +1.94 (power 0.14). P4 triggered (MDE80(200) > 1) but **cannot be applied as written**: no n of the grid reaches P(accept | D=1) >= 0.8 (0.136 at n=800). *Estimate* by scaling the sd with sqrt(n): power 0.8 at D=1 needs about 9 000 trades, about 24 years. So no extension file is written; a second look that cannot reach its aim would only add a trial.

Reading: the forward tests can only confirm an edge of about 4 points or more per trade, two times the historical mean. A non-accept at n=100 or n=200 will say almost nothing; an accept would be strong evidence. This changes how forward verdicts are reported, not the frozen rules.

## 2026-12-25 - Result: symmetric short rule (breakdown) on the point-in-time perps (idea 04)

`run_short_breakdown.py` (header unchanged), `fetch_funding_short.py`; `results/short_breakdown.json`, `short_breakdown_trades.csv`. Funding download: 526 files asked, 517 received, 7 absent (404), 2 lost to network errors; no 403/418/429 stop. New files `data/perp_pit/fundshort-*.pkl` (291); the long study's `fund-*.pkl` were not changed. Funding missing for 20 of 2 262 trades (counted 0).

**Verdict (pre-registered): not confirmed** (S1, S2, S3 all false).
- ALL: 2 262 trades on 295 coins, mean net after funding -0.84 % per trade, 90 % interval [-2.49, +0.69]; before funding -0.70 %. Funding is a cost for the short (-0.15 point per trade on average): after breakdowns funding is often negative, so shorts pay.
- S2: random short entries -0.33 % (95th pct +0.20 %); the rule is below random (p 0.915): after a volume-confirmed fall the price tends to recover, not to continue.
- S3: NEW coins -0.52 % [-2.59, +1.53]; OLD -1.08 %.
- Reported: by year only the bear years are positive (2022 +4.27 %, 2026 +2.33 %; 2020 -2.05, 2021 -4.44, 2023 -2.28, 2024 -2.43, 2025 -2.33). BTC below its 50-day SMA -0.26 % (1 522), above -2.06 % (737); difference below minus above 90 % [-1.12, +4.63]. Cost 0.2 %/side -1.04 %. Weekly correlation with the long trades -0.08. Portfolio Sharpe: short -0.05 (maxdd -58 %), long 0.90, long + short 0.41.

Reading: same result as every earlier long/short test; the short side destroys value on average and halves the Sharpe of the long portfolio. It earns only in bear years, which is market direction, not the timing of the rule. Idea 04 closed; no forward test.

Reports (2026-12-25): ideas 08 and 04 added to both reports. Short report (24 pages): paragraph "What the forward tests can detect" in the freeze section, item "The mirror short rule loses" in the point-in-time section, abstract, conclusion points 8 and 11, Next, Reproduce, State. Detailed report (115 pages, written by a Sonnet subagent): D09 `st:D09-forward-power` (pp. 94-96, verdict category "no information": a measurement) and D10 `st:D10-short-breakdown` (pp. 97-100, "negative"); figures fig_d09, fig_d10, tables D_pw_*, D_sh_*. Post hoc numbers of the records: 58 % of short trades receive funding; normal-approximation MDE80 6.7 pt at n=200; history SE 0.77 pt (the log above rounded it to 0.78).

## 2026-12-25 - Pre-registration: power of two other forward measures (idea 09)

`run_forward_power2.py` header, written before any computation. M1: volatility-scaled trade return x = ret / (s sqrt(24)), s = sigma of the frozen zb signal at entry; M2: daily return of the equal-weight point-in-time portfolio. Same simulation as idea 08 (weeks with replacement, common random numbers, 1 000 samples; random-entry condition not simulated). Decision on the 2022+ reference effect: a measure qualifies if P(accept | 0) <= 0.10 and 80 % power is reached within 24 months of forward data; then ONE new forward test is frozen in a separate file (the faster measure, M1 if equal), counted as the 7th forward test. If none qualifies: closing decision (watch only, weekly timer continues). Known before the run: portfolio Sharpe since 2022 is 0.38, so M2 is expected to fail (normal estimate about 43 years); M1 has never been computed.

## 2026-12-25 - Result: power of two other forward measures (idea 09) - none qualifies

`run_forward_power2.py` (code 3dcb967, header unchanged), `results/forward_power2.json`. 2 502 trades, 31.4 per month; 1 000 samples per size; powers are upper bounds (random-entry condition not simulated).
- M1 scaled trade return: mean x 0.243 (sd 2.02, ratio 0.12 per trade), since 2022 0.207 (sd 2.12). n80 = 1 550 trades (49 months) at the all-period mean, 2 000 trades (64 months) at the 2022+ mean; P(accept | 0) 0.04. At 24 months (about 750 trades) the power is 0.40 at the 2022+ mean (n = 750). Scaling helps: the ratio mean/sd per trade is 0.12 against 0.07 for raw returns.
- Raw returns (comparison): n80 = 2 150 trades (68 months) at +1.94; never 80 % within 3 000 trades at the 2022+ mean +0.95 (P = 0.38 at 3 000).
- M2 daily portfolio: daily Sharpe 1.06, 0.44 since 2022 (4h Sharpe 0.90 and 0.38 as before). T80 = 72 months at the all-period Sharpe; not reached within 120 months at the 2022+ Sharpe (P = 0.38 at 120 months), as expected.
- Q2: M1 usable (P(accept | 0) 0.04); M2 not usable at its 2022+ reference (no T80). Q3: no measure reaches 80 % power within 24 months. No 7th forward test is frozen. As pre-registered, the next step is the closing decision: watch only, the rule is not traded, the weekly forward timer continues.

## 2026-12-25 - Code audit: tests added, nothing to redo in the results

Checked: the code hashes stored in the six frozen_*.json match the current files; breakout_events decides at the open of bar t from bars < t only;
missing 4h bars (60 of 685 perpetual files, 1 965 bars) touch 1 of the 2 502 point-in-time trades (LUNA 2022, held 168 h instead of 96 h) and 7 signal
windows: mean +1.943 % with them, +1.940 % without, no effect. Added tests/ (pytest, 20 tests + 1 expected failure): no use of future bars (checked to detect
a one-bar shift of z or of the volume ratio), fee arithmetic, one position per coin, point-in-time eligibility from past bars only, frozen code hashes,
deflated Sharpe ratio and week-block bootstrap. Known edge case kept as an expected failure: deflated_sharpe_ratio with n_trials = 1 returns 1 (no current
call uses it). Fixed: "five forward freezes" in records D08-D10 (written after the sixth freeze), README (state of 25 December), requirements.txt
(pinned versions of the .venv, unused packages removed), init.sh removed (old remote, MAD optimiser).

## 2026-12-25 - Data manifest and removal of repeated forward history rows

`src/meta_labeling/data_manifest.py` writes `results/data_manifest.csv`: one sha256 per file of `data/` (2 768 files). For the 2 377 bar files
(pickles with a time column) the hash covers only the bars before 2026-12-15, sorted by time, so the weekly appends do not change it; the other 388 files
are hashed whole; 3 files rewritten by the weekly fetch (exchange_info, ended_done, flat_extended) are listed but never compared. `--check` returns 1 if a
listed file changed or disappeared (new files are only reported); first check: 0 changed, 0 missing. Limit: the manifest certifies the data as of
25 December 2026, not the data each earlier study read; a past change before that date cannot be seen.
`update_forward.py` now (step 6) drops exact repeated rows of the six results/frozen_*_history.csv (same values and same as-of date: one week scored twice)
and (step 7) runs the manifest check, adding a row "data" with a warning to forward_summary.csv if it fails. First run removed 22 rows; the last row of
each file, the only one the reports read, is unchanged. Tests: tests/test_forward_tools.py (5 tests; suite 25 passed + 1 expected failure).

## 2026-12-25 - Removal of dead code

Removed the code that no active file imports or runs (import graph from src/meta_labeling, tests and report, plus a search of README, reports and
log): src/backtesting/ (9 scripts), src/analysis/ (3), src/run_pipeline.py, src/multi_cryptos_multi_optimiser_momentum_strategy.py, src/configs/create_toml.py
and optimiser_momentum_multi_cryptos_config.toml, src/strategy/trix.py, src/strategy_utils/ launcher_multi_strategy, merton_stress_test and robustness_strategy,
src/utils/ check_file_path and utils_plotly, the empty root __init__.py, robustness_plot/ (39 images) and img/ (6 images), all of the closed MAD study;
psutil removed from requirements.txt (not imported). Kept: the MAD modules imported by core.py (frozen), the toml files read by the MAD optimiser,
herc_findings/ (a record) and every src/meta_labeling script (plot_breakout.py and plot_per_asset.py make figures used in the reports). The removed files
are in commit f5450fd; earlier log entries that name them refer to that version. Tests: 25 passed + 1 expected failure; no frozen hash changes.

## 2026-12-25 - Shared statistics module; data moved to data/binance

`src/meta_labeling/stats_common.py`: Sharpe, perf, week-block bootstraps (mean, two groups, paired, Sharpe difference), PSR and DSR, for new
scripts. tests/test_stats_common.py checks equal numbers (same random state) against run_pit_universe.boot_mean / boot_diff,
run_limit_entry.boot_diff, run_pit_volweight.paired_boot and core.deflated_sharpe_ratio (n_trials >= 2). Difference kept on purpose: dsr with
n_trials = 1 is the PSR against 0, not 1. Older scripts keep their own copies (frozen or already reported).
Data: every Binance file now lives under data/binance/ (spot/ with the 32 binance-*.pkl and backup_4h, spot_old, perp4h, perp4h_ls, perp4h_oi,
perp4h_taker, perp_pit, perp_pit_live, exec1m); data/old_venues (other exchanges) and data/forward_logs stay; the empty perp_funding folder is
removed. The old paths are 40 links into data/binance, because frozen scripts (hash stored) read them. data_manifest.py now lists real files only
(links skipped); paths in results/data_manifest.csv renamed, then --check: 2 768 files, 0 changed, 0 missing, 0 new.

## 2026-12-25 - Pre-registration: frozen sizing rules on coins never used (idea 10)

Question: do the two frozen sizing rules (frozen_size.json: w1 = clip(p / base, 0, 2); frozen_size_vol.json: w2 = w1 x clip(m / sigma, 0, 2) / c),
fitted on the 50 perpetuals, rank the point-in-time breakout trades of the 254 NEW coins (1 017 trades, never used to fit anything)? No refit:
all parameters read from the JSON files; features computed at entry on data/binance/perp_pit as run_newdata_meta.build_events. Script:
src/meta_labeling/run_size_pit.py (header = criteria). Gain g = sum((w - mean w) x ret) / n; week-block bootstrap and weight shuffle, 2 000 each,
seed 20261227.
R1 rule 1 on NEW: confirmed if g1 > 0, bootstrap 5th percentile > 0 and shuffle p < 0.05; rejected if g1 <= 0; inconclusive otherwise.
R2 rule 2 on NEW: same on g2; the volatility factor adds if g2 - g1 > 0 with week-block 5th percentile of the difference > 0, else not shown.
Trades with a missing feature or sigma excluded and counted; more than 10 % of NEW trades excluded -> both verdicts inconclusive (coverage).
Reported, not criteria: ALL and OLD, by year, mean weight, corr(p, ret), portfolio Sharpe equal / rule 1 / rule 2 (full and 2022+), within-week gain
(a confirmed verdict with within-week gain <= 0 may result from the time overlap with the training trades).
Power (estimate): sd of NEW trade returns 0.353 (measured earlier); with sd(w) 0.15-0.25, SE(g) 0.17-0.28 point, so P(detect +0.37 point) 0.37-0.70
and P(detect +0.70) 0.75-0.98. Limit: same dates as the training trades. Idea file: ideas/10_sizing_new_coins.md.

## 2026-12-25 - Result: frozen sizing rules on coins never used (idea 10)

Run of run_size_pit.py (pre-registered in 86cb2f4, code in 4357e72, header unchanged). 2 502 point-in-time trades, the same as
pit_universe_trades.csv (checked); 0 trades excluded (no missing feature or sigma). Data check: on the 1 485 OLD-coin trades, p computed on
data/perp_pit and on data/perp4h bars agree (median |dp| 0, corr 0.999999).

| group | n | mean %/trade | g rule 1 (pt) | boot 5th / 95th | shuffle p | within-week g1 | g rule 2 (pt) | boot 5th | shuffle p |
|---|---|---|---|---|---|---|---|---|---|
| NEW | 1 017 | +0.06 | **+0.50** | +0.20 / +0.82 | 0.002 | +0.40 | +0.52 | +0.04 | 0.084 |
| ALL | 2 502 | +1.94 | +0.27 | +0.10 / +0.45 | 0.002 | +0.14 | +0.32 | -0.14 | 0.094 |
| OLD | 1 485 | +3.23 | +0.06 | -0.15 / +0.27 | 0.208 | -0.02 | -0.20 | -0.73 | 0.812 |

Verdicts (pre-registered): R1 rule 1 on NEW **confirmed** (g1 > 0, 5th percentile > 0, shuffle p 0.002; within-week gain +0.40 > 0, so the
gain is not only the time overlap with the training trades). R2 rule 2 on NEW **inconclusive** (g2 +0.52, 5th percentile +0.04 but shuffle
p 0.084). Volatility factor on NEW **not shown** (g2 - g1 +0.02 point, 5th percentile -0.62).
Weights: sd(w1) 0.173 on NEW (inside the power range assumed, 0.15-0.25); corr(p, ret) 0.082. Portfolio Sharpe (not a criterion): ALL
equal 0.90 / rule 1 1.02 / rule 2 1.16 (2022+: 0.38 / 0.60 / 0.98); NEW 0.01 / 0.16 / 0.34 (2022+: -0.56 / -0.31 / 0.02). By year on NEW,
g1: 2020 -0.20, 2021 +0.30, 2022 +0.02, 2023 -0.13, 2024 +0.34, 2025 +2.10, 2026 +0.88.
Checks made after the result (not pre-registered): on NEW, returns winsorised at 1 %/99 % g1 +0.35, g2 +0.67; without 2025 g1 +0.26, g2 +0.60;
Spearman(p, ret) 0.124; by quintile of p, mean -3.46 / -3.10 / +1.78 / +4.12 / +0.95 % and win rate 0.36 / 0.37 / 0.46 / 0.45 / 0.51; the 5
coins with the largest contribution give 65 % of the g1 sum, and removing the 10 largest trade contributions leaves g1 +0.09.
Reading: the frozen model ranks the win probability of trades of coins it never saw (win rate 0.36 to 0.51 over the quintiles), which the
walk-forward on the 50 perpetuals could only show on the same coins. The money gain is smaller and less sure than the ranking: it depends on
few coins and on 2025-2026, and on the OLD coins of this universe the gain is near 0 (+0.06). Same dates as the training trades: new coins,
not a new period. No rule changed; the forward test of frozen_size stays the decision test.
Reports (2026-12-25): idea 10 added to the short report (section on sizing, figure fig_sizepit: cumulative growth of 1 for equal weight,
rule 1 and rule 2, all coins and new coins; abstract and point 9 changed) and to the detailed report (record D12, figure fig_d12, tables
D_sp_*). The curves come from src/meta_labeling/curves_size_pit.py (descriptive only, not a test: it reuses run_size_pit.portfolio_w and
writes results/size_pit_curves.csv); weighted series are divided by their mean weight in the group, so the mean exposure is the same.

## 2026-12-25 - Pre-registration: frozen sizing rule 1 on the 2017-2019 trades of other venues (idea 11)
Question: idea 10 showed that the frozen sizing model ranks trades of coins it never saw, but at the dates of its training trades. Does
rule 1 (results/frozen_size.json, no refit) rank the breakout trades of a period never used, 2017-01 to 2019-08?
Trades: A (main) the 373 trades of idea 03 on Bitfinex, Coinbase, Bitstamp (33 coins); B (secondary, not a criterion) the 197 Binance spot
trades 2018-01 to 2019-08, not independent of A (190 trades of A on coins of B during B's period), never pooled.
Criteria (header of src/meta_labeling/run_size_old.py, written before any p is computed):
C1 (main) Spearman rho of p and the trade return on A: confirmed if rho > 0, week-block bootstrap 5th percentile > 0 and shuffle p < 0.05
(2 000 permutations); rejected if rho <= 0; inconclusive otherwise. C2 gain g1 = sum((w1 - mean w1) x ret) / n, same tests as idea 10.
More than 10 % of A trades with a missing feature: both inconclusive (coverage). Seed 20261229.
Power (estimate): SE(rho) 0.052-0.062, P(detect 0.124) 0.64-0.77, P(detect 0.08) 0.36-0.46; C2 expected g1 0.34 point, SE 0.22-0.41,
P(detect) 0.21-0.46, so an inconclusive C2 is likely and is no evidence against the rule. Reported, not criteria: B, A 2017 and A 2018-2019,
AUC, fifths of p, rule 2, portfolio Sharpe and curves. Nothing is frozen or changed.
Also: ideas/README.md row 06 now marked done (it was not updated after the limit-order result).

## 2026-12-25 - Result: frozen sizing rule 1 on the 2017-2019 trades of other venues (idea 11) - rejected
Run of src/meta_labeling/run_size_old.py (pre-registered in f940600, code ff048cb, header unchanged); 10 s. Trades equal to idea 03 (A, 373) and
to run_spot_old (B, 197); 0 trades excluded (all features present).

| set | n | mean %/trade | Spearman rho | boot 5th / 95th | shuffle p | AUC | g rule 1 (pt) | boot 5th / 95th | shuffle p | g rule 2 (pt) | shuffle p |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A (main) | 373 | +4.66 | **-0.050** | -0.127 / +0.030 | 0.824 | 0.478 | **-0.22** | -0.63 / +0.16 | 0.835 | -0.01 | 0.517 |
| A 2017 | 124 | +10.68 | +0.051 | -0.098 / +0.190 | 0.288 | 0.544 | +0.24 | -0.80 / +1.26 | 0.360 | -0.32 | 0.580 |
| A 2018-2019 | 249 | +1.66 | -0.098 | -0.183 / -0.014 | 0.936 | 0.452 | -0.32 | -0.63 / -0.08 | 0.968 | +0.65 | 0.068 |
| B (Binance spot) | 197 | +0.50 | -0.034 | -0.166 / +0.103 | 0.682 | 0.480 | -0.16 | -0.50 / +0.14 | 0.800 | +1.36 | 0.002 |

Verdicts (pre-registered): C1 ranking on A **rejected** (rho <= 0); C2 gain on A **rejected** (g1 <= 0).
Weights on A: mean p 0.477 (base rate of A 0.512), sd(w1) 0.189 (inside the power assumption 0.17). By fifth of p on A, win rate
0.55 / 0.54 / 0.45 / 0.53 / 0.49 and mean +6.2 / +4.7 / +3.8 / +5.1 / +3.4 %: no order. Portfolio of A (weights divided by their mean,
not a criterion): Sharpe equal 1.85 / rule 1 1.83 / rule 2 2.00 (2018-2019: 0.72 / 0.58 / 0.96), growth of 1: 3.38 / 3.29 / 3.32.
Reading: the frozen model does not rank the trades of 2017-2019; in 2018-2019 the order is even reversed (rho -0.10, bootstrap interval
below 0). With idea 10 (ranking confirmed on new coins at the training dates, within-week gain positive), the model's ranking holds across
coins but not across periods: what it learned belongs to the 2020-2026 market, so the forward test of frozen_size.py (2027+) can fail even
if idea 10 is right. Rule 2 gains on B (+1.36 point, shuffle p 0.002) and on A 2018-2019 (+0.65, p 0.068) while rule 1 loses there, so the
volatility factor (smaller size when the coin is more volatile) does the work in those sets; this is a reported number, not a criterion, on a
secondary set, and it is one more trial: no new rule is drawn from it. Limits: spot on other venues, thin 2017 volumes; power for C1 was
estimated 0.36-0.77, but the observed rho is negative, so the rejection is not a matter of power. Nothing frozen or changed.
Reports (2026-12-25): idea 11 added to the short report (28 pages; section on sizing, figure fig_sizeold with the cumulative growth of
1 of the 2017-2019 portfolio for equal weight, rule 1 and rule 2, rho by set, win rate by fifth of p; abstract, point 9, Reproduce and state
changed) and to the detailed report (131 pages; record D13, figure fig_d13, tables D_so_*; verdict word "negative", the one the other
rejected studies use).

Reports (2026-12-25): descriptive comparison of bo8 with the HERC+PAMR book of quant_crypto (read only, commit 9bb9365) and BTC,
curves_herc_bo8.py (results herc_bo8.json, herc_bo8_curves.csv). Backtest 2021-01-05 to 2026-07-16, HERC/bo8/BTC: Sharpe 1.78/1.45/0.50
(log convention of quant_crypto 1.69/1.39/0.21), CAGR 37.9/22.7/13.0 %, MDD -30/-20/-77 %, corr HERC-bo8 0.29. Paper period 2026-06-10
to 2026-12-24: -9.0/+18.2/-23.0 %; after the bo8 freeze (2026-10-26): -9.0/-0.3/-40.3 %. Caveats written in both reports: holdout used
in the HERC hyperparameter selection, equal weight of the same 13 assets earns the same CAGR with MDD -42.7 %, stock prices are yfinance
underlying prices (not token prices, no order placed), bo8 paper gain mostly before its freeze. Short report figure fig_hercbo8 (sec
freeze, 30 pages); detailed record D14, figure fig_d14, table D_hb_blocks, verdict "no information" (138 pages). No test, nothing frozen.

Reports (2026-12-25): EMA view of the same three series (descriptive), ema_herc_bo8.py on herc_bo8_curves.csv (backtest before
2026-06-10, then paper; half-life 63 business days, display choice). EMA Sharpe of HERC above BTC on 92 % of days, bo8 above BTC 71 %,
HERC above bo8 59 %; negative 14/12/33 % (HERC/bo8/BTC). Mean by year: 2022 -0.22/+0.87/-0.81, 2024 3.00/1.87/1.83, 2025 2.65/1.79/1.00,
2026 1.95/-0.05/-0.58; on 2026-12-24 -0.31/+1.22/-1.70. bo8 often out of the market, so one trade moves its EMA Sharpe by a large step.
Short report fig_hercbo8ema (sec freeze, 30 pages); detailed D14 "EMA view", fig_d14b, table D_hb_ema_years (140 pages). No test.
