# 04 - Symmetric short rule (breakdown) on the perpetuals

**Status:** closed 2026-12-25, verdict *not confirmed* (-0.84 %/trade, below random entries, p 0.915); see RESEARCH_LOG. Criteria in `src/meta_labeling/run_short_breakdown.py`. **Value:** low-medium. **Cost:** medium. **Overfitting risk:** medium.

## Question

Does the mirror rule (zb first-crosses below -2 with a volume spike > 1.5, short for 24 bars) earn on the perps?
It would give trades in markets like November-December 2026, where the long rule gives none.

## Prior evidence (negative)

- MAD_BTC: long/short worse than long-only in every test (ETF L20 0.21 vs 0.72; 12-month signal on 8 coins 0.59 vs
  0.86; long/short Sharpe -0.11 to -0.42 on 50 perps).
- quant_crypto: long/short TSMOM worse than long-only (0.44 vs 0.71, 20 coins).
- Crypto crashes often revert quickly (short squeezes); shorts pay funding when it is negative.
These tests were trend signals, not volume-spike breakdowns, so the question is not answered, but the prior is low.

## Method (proposal, to pre-register)

- Exact mirror: no new parameter (k 12, |zb| 2, spike 1.5, H 24, 0.1 %/side, entry next open). Real funding charged
  (short receives positive funding), data from `data/perp4h`, `data/perp_pit`.
- Universe: point-in-time top 50 (as `run_pit_universe.py`), 2020-2026.
- Criteria: mean net after funding > 0 with week-block 5th pct > 0; random short entries p < 0.05; correlation with the
  long rule's weekly returns reported. One run, no variants.

## Files

New: `run_short_breakdown.py`, `results/short_breakdown.json`.
