# Crypto indicator search — report, 2026-10-24

Written for the owner of the program. Every number comes from a committed run; the links point to the log entry.
Annualised ratios in this report use 365 days (crypto trades every day). The registered gates use 252 days (the same convention as the ETF search), so a ratio in the log is about 20 % smaller than the same ratio here.

## 1. What was done

| Step | What | Result |
|---|---|---|
| Data | 900 Binance USDT perpetual futures, delisted coins included, daily bars and funding rates, 2020-01 to 2026-09, stored in `quant_crypto/data/perp_universe/` | 125 MB, 31 delisted coins, 52 coins with missing days |
| I68 ([L5095](../../herc_llm/RESEARCH_LOG.md#L5095)) | 198 classic rules (moving averages, MACD, RSI, Bollinger, Donchian, stochastic and others) on 393 coins, 30 bps cost, funding paid | **Killed on discovery** |
| I69 ([L5106](../../herc_llm/RESEARCH_LOG.md#L5106)) | 140 rules from your Polars_TA library (Ichimoku, SuperTrend, ADX, Hurst, entropy, taker buy share, volume and spread measures) on the ten most-traded coins of each month, 20 bps | **Killed on discovery** |
| I70 / I71 ([L5117](../../herc_llm/RESEARCH_LOG.md#L5117)) | 70 rules on the monthly top-10 and top-30 coins: daily cross-sectional ranks (momentum, reversal, volatility, taker flow, volume, liquidity, size) and funding rates as a signal, to rank coins or to time the market | **Killed on discovery** |
| I72 (hourly) | 101 rules in hours (trend, reversal, taker flow, time of day) on the same monthly top-10 coins, selected by the plateau rule (a rule counts through its weakest neighbour); 61 coins of hourly data | **Passed discovery (p 0.04), failed the one confirmation (t 0.73)** |
| Library check | `polars_ta.kst` uses the mean of the whole series to fill its first values (look-ahead in the first 45 bars). The 260-bar warm-up hides it. Every other indicator used passed a truncation test | Fix upstream |

Each search was registered before any return was read. Each picked the best rule on a discovery half, then tested it against a null made by shifting every coin's positions by a random offset (300 draws), and deflated it for the number of rules tried. Only a rule that passed would have been tested once on the reserved half. None passed, so the reserved half was never read.

## 2. Why nothing passed

The best of N random rules looks good. With 140 rules the best one reaches an annualised ratio near 1.7 by chance alone (252-day convention), and the best real rule reached 0.8. Details:

| Search | Best rule | Its ratio | Null 95th percentile | Deflated Sharpe |
|---|---|---|---|---|
| I68, 198 rules | roc_252_21 | 1.06 | 1.88 | 0.57 |
| I69, 140 rules | cmo_rev_28 | 0.79 | 1.67 | 0.38 |
| I70/I71, 70 rules | xs_10_small_60 | 1.02 | 2.47 | 0.22 |
| I72, 101 hourly rules (plateau score) | rsirev_24_20 | 0.87 | 0.83 | -- |

The bootstrap of the whole selection (I69, report only) says the same: the chosen rule scored −0.31 on days it had not seen, and only 27 % of resamples chose the same rule.

**Hourly bars (I72).** rsirev_24_20 (buy when the 24-hour RSI drops below 20, exit at 50) passed the plateau gate on the training bars (0.87 against a null 95th percentile of 0.83, p = 0.04) and failed its single test: t = 0.73, alpha t = 0.71, neighbours flat ([L5137](../../herc_llm/RESEARCH_LOG.md#L5137)). The pass rested on 18 market events; the best 3 days earned 52 % of its excess, and a null that keeps crashes synchronised across coins gives p = 0.065. A rule that is in the market under 1 % of the time is a handful of events, not a hundred.

**Funding as a signal.** Ranking coins by low funding reached 0.33 at best. Timing the market on funding lost to the hold in all 24 forms (best −0.28): high funding went with rising prices in this window, so it behaves as a sentiment and trend measure, not as a contrarian warning. The inverse rule is a different search and needs its own registration.

## 2b. What was tested: families and clusters

One equal-weight portfolio per family or ONC cluster, on the training bars only (before 2023-07), long or flat, funding paid, net of cost (30 bps for I68, 20 bps for I69). CAGR is geometric, the Sharpe ratio uses 365 days. Absolute returns, not excess over the hold. Curves are in the PDF (figures of Part 3).

**I68, 198 classic rules on 393 coins** (836 days):

| Family or cluster | Rules | In market | CAGR | Sharpe | Max drawdown |
|---|---:|---:|---:|---:|---:|
| ma | 74 | 6 % | 42 % | 0.89 | -56 % |
| rsi_trend | 12 | 3 % | 24 % | 0.71 | -48 % |
| rsi_rev | 15 | 4 % | 3 % | 0.25 | -37 % |
| donchian | 14 | 5 % | 35 % | 0.82 | -60 % |
| boll_trend | 9 | 4 % | 29 % | 0.79 | -54 % |
| boll_rev | 9 | 7 % | -8 % | 0.13 | -57 % |
| roc | 11 | 6 % | 39 % | 0.85 | -62 % |
| high | 6 | 0 % | 25 % | 1.19 | -14 % |
| zrev | 12 | 6 % | -5 % | 0.15 | -52 % |
| stoch_trend | 6 | 4 % | 28 % | 0.78 | -50 % |
| stoch_rev | 3 | 10 % | -21 % | -0.01 | -70 % |
| aroon | 6 | 4 % | 28 % | 0.73 | -59 % |
| trix | 3 | 5 % | 43 % | 0.89 | -58 % |
| volreg | 3 | 11 % | -17 % | -0.08 | -72 % |
| er | 6 | 2 % | 17 % | 0.66 | -40 % |
| stopdd | 4 | 1 % | 38 % | 1.11 | -27 % |
| updays | 3 | 7 % | 12 % | 0.49 | -62 % |
| negskew | 2 | 9 % | 1 % | 0.28 | -56 % |
| cluster A (trend and long-bias) | 154 | 5 % | 37 % | 0.88 | -51 % |
| cluster B (reversal) | 42 | 7 % | -4 % | 0.15 | -51 % |
| **hold the eligible coins** | -- | 100 % | 5 % | 0.58 | -87 % |

**I69, 140 Polars_TA rules on the monthly top-10** (1,017 days):

| Family or cluster | Rules | In market | CAGR | Sharpe | Max drawdown |
|---|---:|---:|---:|---:|---:|
| trend | 50 | 38 % | 25 % | 0.72 | -59 % |
| oscillators and momentum | 35 | 40 % | 22 % | 0.69 | -56 % |
| volume | 22 | 47 % | 13 % | 0.50 | -67 % |
| regime and microstructure | 24 | 45 % | 4 % | 0.30 | -68 % |
| order flow | 9 | 17 % | 11 % | 0.58 | -28 % |
| cluster 1 | 95 | 41 % | 22 % | 0.66 | -62 % |
| cluster 2 | 45 | 37 % | 8 % | 0.39 | -54 % |
| **hold the ten coins** | -- | 100 % | 7 % | 0.53 | -88 % |

The trend side earns a positive CAGR with a smaller drawdown than the hold; the I68 reversal side does not. Averages include the lucky and the unlucky members, so the best single rule is far above its family: the null of Part 2 says by how much chance lifts the best.

## 3. Can a few of them be used?

Three rules were named before the test bars were read (PREREG [2026-10-24] #6) and read once on 2023-07 to 2026-09 ([L5128](../../herc_llm/RESEARCH_LOG.md#L5128)). **None passes its gates; the fall reduction held, the excess return did not.** The figures and the train / test table are in the PDF (`crypto_indicator_report.pdf`).

| Rule | Excess ratio | t (needs 2.4) | DSR (needs 0.95) | Alpha t (needs 2) | Passes |
|---|---:|---:|---:|---:|---|
| hma_20 | 0.06 | 0.14 | 0.03 | 0.14 | no |
| cci_20_100 | 0.65 | 1.26 | 0.26 | 1.28 | no |
| taker_50 | 0.29 | 0.58 | 0.07 | 0.59 | no |

On the test bars the hold lost 72 % from its peak; cci_20_100 and taker_50 lost 27 %, hma_20 48 %. Final wealth on the test bars is 2.24 (cci_20_100), 1.83, 1.82 against 2.01 for the hold, with a third to a half of the volatility. That is the service of a trend filter, as with the ghost Donchian sleeve: less loss in a fall. The bars from 2026-10-01 stay unread: they are the validation set for a watch-only forward record.

## 4. Strategies in the program that could earn money today

From [KEPT.md](../../KEPT.md) (sizes are the registered rules, not promises):

| Strategy | Status | What it is | Expected size of the edge |
|---|---|---|---|
| SPY + trend overlay (AQMIX) | **ORDERED** | Index plus a managed-futures fund, financed leverage | about 2–3 % a year, not demonstrated |
| I9 month-end Treasury | **ORDERED** | Five-year Treasury future from three days before month end to month end | +0.12 % per month net, dead at ETF costs |
| Ghost Donchian BTC/ETH sleeve | WATCH | Trend filter on BTC and ETH, 3–10 % of capital | drawdown reduction, no return claim |
| Cat-bond funds | WATCH | Decorrelated income source, up to 5 % | low correlation with the book |
| Factor overlay, `half_prof`, SUE earnings surprise | PAPER / WATCH | Small, slow or unproven | see KEPT.md |

No crypto rule from this report is on the list. The honest summary of the program is: a small, diversified book of 2–3 % edges, financed carefully, and a long list of closed ideas.

## 5. The strategies in plain words

- **Trend rules** (moving averages, Donchian, SuperTrend, MACD): long when the price is above its recent average or high. Many are one bet in different forms.
- **Reversal rules** (RSI, Bollinger, z-score): long after a fall that looks too large.
- **Order-flow rules** (taker buy share, volume spikes, money flow): long when aggressive buyers dominate.
- **Plateau rule:** a rule counts only through the weakest of its neighbouring parameter values.
- **Listing-decay short (I73):** short a new perpetual a few days after listing against an equal BTC long. At x1 the average event gained (+6.0 %, t 1.58, below 2); at x2 to x5 the exchange closes the position in a quarter to a half of the events.
- **Capitulation rebound (I75):** buy after a fall of 10 or 15 % on very high volume. No gain found.
- **Watched now:** a forward record of two listing-decay variants (entry day 7, hold 14 or 30 days) at x1, x2, x3 and BTC-hedged, on perpetuals listed from 2026-10-25 (PREREG [2026-10-24] #12). Nothing is printed before 100 realised events per hold; nothing is sized.

## 6. What is next

- Not yet tested on this data: intraday bars (quant_crypto holds 5-minute bars for about 10 majors), and basis (the premium-index bars are not downloaded). A funding-carry book (long spot, short perpetual) is closed (CLOSED #16, perpetual funding included).
- Event studies (CLOSED #40, #41): a listing-decay short (best +6.0 % per event, t 1.58 < 2; x5 liquidated in half of the events) and a capitulation rebound (null p 0.54) both failed on discovery. The crypto price-event line is closed.
- 338 + 70 rules have now been tried on this market without a pass, so a further daily grid mostly adds to the deflation count.

## 7. Where things are

- Code: `research/crypto_perp_search.py` (I68), `research/crypto_ta_search.py` (I69, with the process-pool null and the bootstrap), `research/crypto_xs_search.py` (I70/I71), `research/crypto_report.py` (this report), `research/repro/perp_universe_download.py`.
- Outputs: `research/outputs/crypto_perp_search_discovery.csv`, `research/outputs/crypto_ta_search_discovery.csv`.
- Registrations: PREREG [2026-10-24] #3, #4 and #5. Closures: CLOSED #36, #37 and #38. PDF with the wealth and drawdown figures: `crypto_indicator_report.pdf` in this folder.
