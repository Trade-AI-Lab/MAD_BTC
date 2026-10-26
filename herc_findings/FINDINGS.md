# Findings from the herc_llm program that matter for MAD_BTC

Collected 2026-10-26 from `herc_llm` (RESEARCH_LOG, CLOSED, KEPT, reports/2026-10-24). Links of the form `L####` are lines of
`herc_llm/herc_llm/RESEARCH_LOG.md` in that repo. Backtested research, not advice.

## The one-paragraph result

Over 600 indicator rules were tried on Binance perpetuals (daily and hourly, with funding and cost). **None earns a return that survives
the deflation for the number of rules tried.** What does survive is a service, not an edge: a slow trend filter cuts the fall of a
crypto book by a half to two thirds and gives back some of the rally. This is the same shape as the MAD_BTC frozen breakout
(drawdown -26 % against -77 %, in the market 13 % of the time). Treat every strategy below as drawdown control, sized small.

## Update 2026-10-26: the breakout and the portfolio were tested in herc_llm

- **Your frozen breakout on 61 point-in-time top-10 perps (funding paid):** 508 trades, excess t 2.04, shared-offset null p 0.013, positive at 30 bps and in both halves, fall -0.33 against -1.64 for the hold; but the Deflated Sharpe for its 12 variants is 0.771 (bar 0.95) and outside your 8 coins t 1.60 (bar 1.65). **Closed as registered**: not a return source, kept as a drawdown-control candidate; your forward record (100 trades) stays the verdict.
- **Ghost + crypto hold + breakout combined by HRP or inverse volatility (66 months):** gate met narrowly (HRP Sharpe 0.88 against 0.75 for inverse volatility, 2.5 % bound +0.02), but the Sharpe equals the best sleeve alone (ghost 0.84) with less volatility (23.5 against 32.9 %) and less wealth (2.70x against 3.45x). A risk tool.
- Full article-style report: `reports/crypto_sleeves.pdf`; code `code/zbreakout*.py`, `code/crypto_sleeves_alloc.py` (these import the herc_llm repo for the hourly perp panel).

## Strategies worth taking (ranked)

| # | Strategy | Evidence | Why take it | Caveat |
|---|---|---|---|---|
| 1 | **Ghost-filtered Donchian sleeve**, BTC + ETH 50/50, hourly, long/flat (`code/ghost_sleeve.py`) | 2017-08..2026-08: worst fall 33 % against 81.5 % for the unfiltered pair, vol 44 % against 77 % (L4621); with T-bills on idle money 32.9x against 28.2x (L4633) | Rule is 70 lines, pure, tested bar by bar against its source; running as a free forward record since 2026-10-19 | Chosen after seeing results, failed its own bar in the source repo (folds 2/4); trails the unfiltered pair on return; fall estimate rests on two bears (2018, 2022). Fails on 25 country and commodity ETFs (L4863) |
| 2 | **Brake on the sleeve** (`code/ghost_brake_rule.py`) | Fires once (2018-11 to 2019-05), costs 0.29x, no drawdown gain (L4670) | Cheap guard if the sleeve is held above 5 % | A rule, not a result |
| 3 | **cci_20_100 and taker_50** on the monthly top-10 perps, daily, long/flat, 20 bps, funding paid | Test bars 2023-07..2026-09: fall 27 % against 72 % for the hold; wealth 2.24 / 1.82 against 2.01 (L5128) | Drawdown control that held out of sample | **Failed the registered gates** (t 1.26 and 0.58 against 2.4; DSR 0.26 and 0.07). Return edge not shown. Forward record from 2026-10-01, read once on or after 2028-10-01 |
| 4 | **Slow trend overlay** (12-month time-series momentum on 14 futures/ETF markets) | Passed as registered; post-2013 IR 0.30 | The only indicator use that passed its gate | Not crypto; weaker after 2013 |

Sizing the program uses for a BTC/ETH sleeve: 3 % of capital by its risk rule, owner's choice up to 10 % (10 % fails the variance-share
and loss-budget rules). Sleeve at 10 %: 10.4x against 8.7x for the core book at the same volatility (L5171).

## What not to take (closed, with numbers)

- **Hourly rules.** hma_24 has net IR -3.4 at 10 bps and -10.2 at 30 bps: about 1,100 turns a year on BTC, gross return ~0 while held. Cost, not a bug (L5183).
- **Take-profit** at 1, 2, 3 x daily ATR on hma, cci, taker, macd, rsi-reversal: no level helps; macd_24_52 falls from IR 0.58 to -0.50 (1x) or -0.03 (2x). A take-profit cuts the right tail a trend rule lives on.
- **Switching the rule by market state** (RSI 14, 30-day volatility, efficiency ratio): RSI and efficiency ratio add nothing; volatility +0.05 IR at p 0.04 over 64 pairs, in-sample: a lead only.
- **Best of many.** 198 classic rules on 393 perps: best IR 1.06 against null 1.88, DSR 0.57. 140 rules on top-10: 0.79 against 1.67; out-of-bag -0.31. Cross-sectional ranks and funding timing: 1.02 against 2.47. Hourly plateau search: rsirev_24_20 passed discovery (p 0.04) and failed confirmation (t 0.73); it was in the market 0.8 % of hours, about 18 events.
- **Shorting** the red signal (six constructions): none pays net of cost. Listing-decay short: t 1.58. Capitulation rebound: no signal.
- **Funding as a signal:** timing on funding lost to the hold in all 24 forms.

## Rules of thumb

1. Slow beats fast; indicators that earn anything trade monthly or slower.
2. A single rule's Sharpe means nothing without the count of rules tried (338 + 70 tried, none passed).
3. Use a circular-shift null per coin; for event rules use a common offset (the per-coin null was too forgiving).
4. Gross numbers mean nothing: report 10 / 20 / 30 bps one way and funding.
5. Indicators are risk control and slow premium, not timing.

## Application to MAD_BTC's frozen breakout

The breakout (k=12 bars, z>2, 24-bar hold; Deflated Sharpe 0.90-0.96 at 100-300 trials) looks like finding 1: low exposure, small fall.
Before trusting it, do what the program did: (a) compare to an exposure-matched hold, not to buy-and-hold; (b) charge 10 / 20 / 30 bps and
funding if run on perps; (c) keep the freeze and read it once at 100 forward trades; (d) size it as a sleeve, not the book.

## Files

- `code/ghost_sleeve.py` pure functions (numpy, pandas only): `donchian_signal`, `ghost_filter`, `long_flags`, `sleeve`, `monthly`, `hourly_grid`.
- `code/ghost_brake_rule.py` the month-end sizing brake.
- `code/crypto_tp_check.py` the take-profit and state-switch check; **needs the herc_llm repo** (`research.crypto_hourly_search`, 61-coin hourly data), kept for reference.
- `tests/test_ghost_sleeve.py` 4 invariants (no look-ahead, cost once per change, control is the half-half mean, UTC-month compounding). Run: `PYTHONPATH=code python -m pytest tests`.
- `reports/CRYPTO_INDICATOR_REPORT.md` and `.pdf` the full crypto search report (2026-10-24); `INDICATORS_herc.md` the useful / useless indicator page.

## Re-run check (2026-10-26)

`ghost_sleeve.py` run from this folder on the hourly BTC/ETH cache of herc_llm (2017-08-17 to 2026-10-24, 80,540 bars, 30 bps per side, idle money at 0):
ghost sleeve 25.7x, worst fall -33.1 %, vol 43.7 %; unfiltered pair 16.6x, -81.5 %, 76.4 %. The two falls match the log (33.1 % and 81.5 %);
wealth differs from L4633 (28.2x) only because that run ends 2026-08. The brake sits at 5 % for 7 months (2018-11 to 2019-05), as in L4670.
The 4 tests pass.
