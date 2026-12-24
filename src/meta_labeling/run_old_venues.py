"""
Idea 03 - PRE-REGISTRATION (written 2026-12-25, before any download or result; committed before fetch_old_venues.py exists).
This header is the pre-registration: the code added below it later must not change it. Any change after the first download is a
new commit labelled "[prereg change]" with its reason, made before the first run of the analysis, and reported.

QUESTION: does the FROZEN breakout rule (k=12, H=24, zb>2.0 first cross, volume spike >1.5x mean50, long, 0.1 %/side, one position per coin;
events from run_breakout.breakout_events, unchanged) earn on 2017-2019 data from exchanges other than Binance, with enough trades to decide?
The Binance spot test of the same period (run_spot_old.py) had 197 trades, below its minimum of 200 -> 'inconclusive'.

DATA (fetch_old_venues.py, files treated as untrusted data; downloaded once, never asked again):
 - Venues: Bitfinex (main source), Coinbase (Pro / GDAX), Bitstamp. Excluded now: Kraken (its public OHLC API returns only the last 720 bars),
   Poloniex and smaller venues (wash trading suspected in 2017-2018). If a venue's history cannot be obtained, it is dropped and this is reported;
   no venue is added after any result is seen.
 - Pairs quoted in USD or USDT (both taken as dollars); BTC- or ETH-quoted pairs excluded (volume units); stablecoins, fiat and gold tokens excluded.
 - Bars: 4h bars aligned at 00:00 UTC, built from 1h candles where a venue has no 4h candle (open of the first hour, max, min, close of the last hour,
   summed volume). Quote volume = base volume x close. A bar with no trade or zero volume is missing. No other cleaning.
 - Period: 2016-07-01 to 2019-08-31 downloaded (warm-up for the 180-bar ranking and the 100-bar volatility); trades from 2017-01-01 to 2019-08-31.
 - Politeness: at most 3 connections in total, pause between requests at least 0.25 s and at least the venue's published limit (read in its
   documentation before the download), stop at once on HTTP 403/418/429, and the user is told; no restart without the user.

UNIVERSE (point-in-time, as run_spot_old.py): at the first bar of each month, for each (coin, venue) series with >= 174 non-missing bars among the
180 bars before that bar, mean quote volume of those 180 bars. A coin is counted once: the venue with the largest of these volumes that month.
The coin is eligible if it ranks in the top TOPN = 20 across all venues (fewer than 20 available -> all of them; the number is reported).
A trade is kept if its entry bar falls in an eligible month of its coin, on the chosen venue of that month.

PRIMARY SET = these three venues only, 2017-01-01 to 2019-08-31. Binance is not pooled into the verdict.

PRE-REGISTERED CRITERIA (identical to run_spot_old.py):
 N  enough trades:  >= 200 trades, else 'inconclusive'. The period, the venues and TOPN are not extended afterwards to reach 200.
 S1 survives:       mean net per trade > 0 AND week-block bootstrap (2000 draws) 5th percentile of the mean > 0.
 S2 beats chance:   random-entry control: per coin, the same number of trades drawn among its eligible bars on its chosen venue (24-bar hold,
                    same fee), 2000 draws pooled; observed mean above the 95th percentile (p < 0.05).
 S3 gate:           frozen BTC > SMA50d gate (300 bars of 4h close, known at the bar before entry), BTC from Bitstamp BTCUSD (longest continuous
                    history); kept minus blocked mean, week-block bootstrap 5th percentile > 0 confirms. Reported whatever happens.
 Verdict: 'confirmed' if S1 and S2; 'weakened' if S1 only or S2 only; 'not confirmed' otherwise; 'inconclusive' if N fails.
 Nothing is frozen by this study; no rule is changed.

REPORTED, NOT CRITERIA: by half-year; 2017 alone (before the Binance spot archive); coins never listed on Binance spot before 2019-09; trades whose
coin and dates overlap the Binance spot test (share, and the mean on each side), since those are not independent of it; per venue; 0.2 %/side
(closer to the taker fees of these venues at the time); number of eligible coins per month; share of trades on the 3 busiest coins;
equal-weight portfolio Sharpe against an equal-weight hold of the eligible coins; Binance spot pooled with these venues (one venue per coin and
month, same rule), for information only.

CAVEAT written now: 2018 is a deep bear market (BTC about -73 %); the Binance spot test lost 2.46 % per trade in 2018 H2. A negative S1 alone
would mostly say "a long-only rule loses in a bear market", which the gate already assumes; S2 and S3 are the informative parts.
"""
raise SystemExit("pre-registration only: fetch_old_venues.py and the analysis are not written yet")
