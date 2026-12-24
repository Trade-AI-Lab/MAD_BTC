# 02 - Breakout as a sleeve of the quant_crypto book

**Status:** proposed, low priority. **Value:** low. **Cost:** low. **Overfitting risk:** low.

## Question

Does a small allocation to the breakout portfolio improve the deployed quant_crypto book (HRP + PAMR) through low
correlation, even though the breakout alone is weak?

## Prior evidence (strongly negative)

quant_crypto `CLOSED.md` item 8 (read 2026-12-24):

- Donchian breakout as an **overlay** on the book's crypto legs: -0.069 Sharpe, -10 pp CAGR; as a 20 % sleeve: -0.313.
- As **HERC "trend" assets**: all 6 cells lose 0.09-0.25 Sharpe; ERC overweights flat long/flat NAVs.
- Thread closure 2026-10-02: 0 of 12 pre-registered book cells pass. A 20 % blend of a 9-lookback ensemble on 44 perps
  failed its audit (bootstrap 5th pct -0.04).
The MAD_BTC rule is different (z-score + volume spike, 24-bar hold), but it is the
same family (long-only trend entries on crypto), and the book already holds crypto.

## Proposal (only if 01 gives a positive forward verdict)

- Measure, without fitting anything: weekly correlation of the frozen-rule equal-weight portfolio (point-in-time top 50)
  with the deployed book; book Sharpe and drawdown with 0 / 10 / 20 % in the breakout, cash otherwise.
- Pre-register: kept only if the book Sharpe gain has a week-block bootstrap 5th pct > 0 **and** the bear fold does not
  worsen (the failure mode of the Donchian tests).

## Files

New script in MAD_BTC reading quant_crypto results read-only. Nothing written in quant_crypto.

## Decision it informs

Whether the breakout has any use outside MAD_BTC. Doing it before 01 would test a rule whose edge is not established.
