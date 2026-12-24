# 03 - Frozen breakout on 2017-2019 data from other exchanges

**Status:** done 2026-12-25 (run_old_venues.py; pre-registered in commit acf1ba7, code 25a8b28): verdict *confirmed* (373 trades, +4.66 %), but carried by 2017; 2018-2019 alone +1.66 %, not significant; gate not confirmed. See RESEARCH_LOG. **Value:** medium. **Cost:** medium. **Overfitting risk:** low (frozen rule, unchanged).

## Question

Does the frozen rule earn on a period never used, with enough trades to decide?

## Why

The Binance spot test (2018-01 to 2019-08, `run_spot_old.py`) gave 197 trades on 27 coins, below the pre-registered
minimum of 200: mean +0.50 %, 90 % interval -3.14 to +3.71 %, random-entry p 0.12 -> *inconclusive*.
Only 502 monthly Binance files exist for USDT pairs before 2019-09 (66 symbols). More exchanges in the same period
would give more trades without touching the rule.

## Data (to verify before any download)

- Bitfinex, Kraken, Coinbase, Poloniex, Bitstamp public archives of 4h or 1h OHLCV with volume, 2017-01 to 2019-08.
  Possible sources: exchange APIs (paged history), CryptoDataDownload CSV files. Treat downloaded files as untrusted data.
- Problems to handle: USD vs USDT quotes, volume in base vs quote units, gaps, wash trading on some venues (Poloniex
  and smaller exchanges in 2017-2018 are suspect; prefer Bitfinex, Kraken, Coinbase, Bitstamp).

## Method (proposal, to pre-register)

- Universe each month: top 20 by quote volume of the 180 previous bars, per exchange; a coin counted once per date
  (take the exchange with the largest volume) so trades are not duplicated across venues.
- Criteria as the spot test: N >= 200 trades; S1 mean > 0 with week-block 5th pct > 0; S2 random-entry p < 0.05;
  S3 gate kept > vetoed. Verdict holds / fails / inconclusive written before the run.
- Report Binance-only and other-venues-only separately (no pooling decision after the result).

## Caveat

2018 was a deep bear market: the spot test had -2.46 % per trade in 2018 H2. A negative result here would say
"the rule loses in a bear market", which the BTC gate already assumes; the gate test (S3) is the more informative part.

## Files

New: `fetch_old_venues.py`, `run_old_venues.py`, `results/old_venues.json`.
