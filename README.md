# MAD_BTC

Research on whether the Moving Average Distance (MAD) signal, and signals built on the same ideas, can give a robust
crypto trading strategy. MAD alone failed; the project now studies a volatility-scaled breakout rule on Binance 4-hour bars:
8 spot coins from 2018, 50 perpetuals, and a survivorship-free point-in-time universe of Binance USDT perpetuals, delisted coins included (2020-02 to 2026-11).

**Everything here is backtested research, not investment advice.** Full write-up: [report/2026-12-24/mad_btc_report.pdf](report/2026-12-24/mad_btc_report.pdf)
(24 pages) and the detailed record of every study, [mad_btc_report_detailed.pdf](report/2026-12-24/mad_btc_report_detailed.pdf).
Chronological log with all numbers: [RESEARCH_LOG.md](RESEARCH_LOG.md). Ideas and their status: [ideas/README.md](ideas/README.md).

## Where the project stands (25 December 2026)

| Question | Answer |
|---|---|
| Is MAD a standalone strategy? | **No.** Every version fails the Deflated Sharpe test; closed 2026-06-06. |
| Does the breakout beat buy-and-hold on 8 coins? | **In the backtest, yes:** 26.5 % a year, Sharpe 1.51, drawdown -21 %, against 24.6 %, 0.67 and -77 % for Bitcoin held (April 2018 to December 2026). Walk-forward choice keeps Sharpe 1.38; 50 unseen perpetuals give 1.40. |
| Does it survive a universe without survivorship bias? | **Weakened.** Point-in-time top 50: +1.94 % per trade (2 502 trades), portfolio Sharpe 0.90, but 0.38 since 2022 and +0.06 % on coins never used before. |
| Do costs, sizing models or a short side help? | Costs cut the Sharpe to 0.79-0.87 at $100 000 per order; sizing models help in sample only; the mirror short rule loses (-0.84 % per trade). |
| Is it validated? | **No.** Six rules are frozen with pre-registered verdicts and scored each Monday by a systemd timer (`update_forward.py`); one forward trade so far (-2.71 %). Power studies show that the forward tests cannot confirm a gain of the historical size within two years. Status: watch only, not traded. |

## Results at a glance

**The breakout rule against buy-and-hold** (growth of $1, log scale, 0.1% fee per side, equal weight over 8 coins). Orange is the frozen rule
(k=12, 24-bar hold, volume spike); green is the same rule without the volume filter. The rule is invested about 10-13% of the time, so its
curve is flat for long stretches, loses far less in bear years (2018, 2022, 2025) and lags in bull years.

![Growth of $1 for the breakout rules against buy-and-hold, pooled 8 coins and per coin](src/meta_labeling/results/breakout_curves.png)

**The MAD filters** (what the closed MAD study led to): MAD trades filtered by gradient boosting or by the `dz` rule, lookbacks 5, 10 and 20,
original coins (left) and SOL, XRP, LINK (right). The filters help in some cells and hurt in others, which is why none of them passes the
Deflated Sharpe test.

![Growth of $1 for the filtered MAD strategies at lookbacks 5, 10 and 20, two groups of coins](src/meta_labeling/results/cumulative_returns.png)

Per-coin CAGR, Sharpe and drawdown tables are in the [report](report/2026-12-24/mad_btc_report.pdf).

## Findings imported from herc_llm

[herc_findings/FINDINGS.md](herc_findings/FINDINGS.md): which crypto indicator strategies are worth taking (ghost Donchian sleeve as drawdown control, cci_20_100 / taker_50 filters), which are closed (hourly rules, take-profit, state switching, best-of-many searches), with code and tests.

## Layout

```
src/meta_labeling/      current research: run_*.py studies, fetch_*.py downloads, frozen_*.py forward tests, update_forward.py,
                        data_manifest.py (sha256 of each data file; results/data_manifest.csv),
                        stats_common.py (Sharpe, week-block bootstraps, PSR/DSR: use it in new scripts)
  results/              outputs; results/frozen_*.json hold the frozen rules, their code hashes and pre-registered verdicts: never edit
src/strategy/, strategy_utils/, utils/, multi_optimiser_momentum_strategy.py
                        MAD code; still imported by core.py (frozen) for the data loader and deflated_sharpe_ratio
src/configs/             toml settings of the MAD optimiser (multi_optimiser_momentum_strategy.py)
tests/                  pytest suite of the active pipeline (no future bars, fees, point-in-time universe, frozen hashes, statistics)
report/2026-12-24/      current reports: build_report.py (short report), build_detail_*.py + build_detailed.py (detailed record)
ideas/                  research ideas, each pre-registered before computation
herc_findings/          findings imported from herc_llm
data/                   git-ignored. data/binance/: spot/ (8 coins, 1h/4h/1d), spot_old/, perp4h*/, perp_pit/, perp_pit_live/, exec1m/;
                        data/old_venues/: other exchanges 2017-2019. The other names in data/ are links into data/binance, kept
                        because frozen code (hash stored) reads those paths; new code should use data/binance/...
```

## Run

```bash
python -m venv .venv && source .venv/bin/activate && pip install -r requirements.txt
python -m pytest -q tests                      # about 10 s; data tests are skipped without data/perp_pit
cd src/meta_labeling
python update_forward.py                       # update data and score the six frozen rules (also run each Monday by run_forward_weekly.sh)
python data_manifest.py --check                # exit 1 if a data file changed or disappeared (bars after 2026-12-15 ignored)
python run_breakout.py                         # 12-variant breakout grid on the 8 coins -> results/breakout.csv
python run_pit_universe.py                     # survivorship-free universe (data from fetch_universe.py)
cd ../../report/2026-12-24 && python build_report.py && latexmk -pdf mad_btc_report.tex
```

Every script used in the reports is listed in the report section "Reproduce". Rules for changes: a frozen rule and the files whose hash it
stores are never modified (the test `tests/test_frozen_hashes.py` fails if they are); new work goes in new files, with its pre-registration
committed before any computation.

## History

The project began as an implementation of "Moving Average Distance as a Predictor of Equity Returns" (Avramov, Kaplanski,
Subrahmanyam) applied to crypto. It was closed as a negative result on 2026-06-06 and reopened on 2026-10-25 for the
meta-labeling and breakout studies. An abandoned neural classifier (`classifier_ai`, TSMixer) and the experiment files it
used were removed in the 2026-10-25 cleanup; they are in git history before that commit.
