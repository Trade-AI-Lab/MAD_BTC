# 07 - Frozen breakout on a new non-crypto universe

**Status:** proposed, low priority. **Value:** low-medium. **Cost:** high. **Overfitting risk:** low.

## Question

Is the volume-confirmed breakout a general effect, or specific to crypto?

## Prior evidence

- MAD_BTC (2026-12, 75 ETFs and futures from quant_crypto/data): MAD has no timing information; the 12-month trend
  with volatility targeting is borderline (pooled p about 0.05, none in separate classes) and the vol-targeted
  benchmark carries most of the Sharpe. The breakout itself was never tested outside crypto.
- quant_crypto `CLOSED.md`: Donchian timing of the book's 9 xStock/ETF legs fails (4/4 cells, -0.04 to -0.44); the
  re-open condition applies only to a **new** non-crypto universe, never the book's own holdings.
- (From memory, not checked) literature on short-term breakouts in equities is mixed; volume-confirmed price moves are documented, but mostly at
  daily horizon with small effects after costs.

## Method (proposal, to pre-register)

- Universe not used before in either repo, with intraday or daily bars and volume: e.g. liquid single US stocks
  (top 100 by dollar volume, point in time, delisted included) or FX/commodity futures not in the book.
- Horizon: 4h bars do not exist the same way outside 24/7 markets; use daily bars with k = 12 days and H = 24 days
  (same counts, different clock). This is a translation choice written before the run.
- Criteria as the crypto tests: mean > 0 with week-block 5th pct > 0; random-entry p < 0.05.

## Main problem

Survivorship-free single-stock data with volume is not in the local data folders; it would need a new source.
Check data availability before anything else.

## Files

New: `run_breakout_other_assets.py`, `results/breakout_other_assets.json`.
