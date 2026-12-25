# R&D ideas after the 2026-12-24 reports

One file per idea. Written 2026-12-24, after 44 studies (detailed report `report/2026-12-24/`).
Nothing here has been run. Every number quoted is from a result file or `RESEARCH_LOG.md`, unless marked *estimate*.

## Where the project stands

- Frozen breakout rule (k=12, zb>2, volume spike >1.5, hold 24 x 4h, long, 0.1 %/side): positive on the 8 original coins
  and the 50 perps, but in the survivorship-free universe the gain is +3.2 %/trade on the earlier coin list and +0.1 %
  on coins never used before (verdict *weakened*). Funding does not change it (*holds*). Spot 2018-2019: 197 trades,
  *inconclusive*.
- Five frozen forward tests (breakout 8 coins, BTC>SMA50 gate, three sizing rules): **0 forward trades** at 2026-12-24.
- The question that matters (is the edge real out of sample?) can only be answered by **data not yet seen**.
  Each new filter on the same 2 502 trades adds a trial and does not answer it.

## Index (recommended order)

| # | Idea | Value | Cost | Overfitting risk | Prior evidence |
|---|---|---|---|---|---|
| [01](01_forward_monitoring.md) | Automatic forward scoring + freeze of the point-in-time top-50 | high | low | none | the only real test |
| [06](06_limit_order_entry.md) | Entry by limit order (maker) | medium-high | medium | low | **done 2026-12-25**: no clear difference; skipping missed signals loses 0.6 point |
| [03](03_old_data_other_venues.md) | 2017-2019 on other exchanges (reach N >= 200) | medium | medium | low | **done 2026-12-25**: confirmed, carried by 2017 |
| [05](05_coin_age_filter.md) | Coin age since listing (freeze + forward only) | medium | low | **high** if tested in sample | **closed 2026-12-25**: young coins do better (trigger failed) |
| [04](04_short_breakdown.md) | Symmetric short rule (breakdown) | low-medium | medium | medium | **closed 2026-12-25**: not confirmed (-0.84 %/trade, p random 0.915) |
| 08 | Power of the forward tests (MDE at n = 100-800) | medium | low | none | **done 2026-12-25**: MDE80 > 5 pt at n=200; P(accept)=0.14 at the historical +1.94 |
| 09 | Power of other forward measures (scaled trades, portfolio) | medium | low | low | **done 2026-12-25**: none qualifies (M1 needs 64 months at the 2022+ effect, M2 > 120); no 7th test, closing decision |
| [10](10_sizing_new_coins.md) | Frozen sizing rules 1 and 2 on the 254 coins never used | medium | low | none | **done 2026-12-25**: rule 1 confirmed on new coins (+0.50 pt, p 0.002), rule 2 inconclusive, vol factor not shown |
| [11](11_sizing_old_period.md) | Frozen sizing rule 1 on the 2017-2019 trades of other venues (new period) | medium | low | none | **done 2026-12-25**: rejected (Spearman -0.05, g1 -0.22 pt); the model ranks across coins (idea 10) but not across periods |
| [07](07_other_assets.md) | Breakout on a new non-crypto universe | low-medium | high | low | Donchian on the book's ETF legs failed |
| [02](02_quant_crypto_sleeve.md) | Breakout as a sleeve of the quant_crypto book | low | low | low | Donchian sleeve/overlay/allocator closed 0/12 |

## Do not do (already answered)

- ML / RL on these trades: meta-labeling and model sizing helped only in sample.
- More flow inputs: taker volume, funding, open interest, top-trader long/short ratio carry no information.
- Optimise the 24-bar exit or any parameter on the same entries.
- Revive MAD alone: closed 2026-06-06 as a negative result.
- Volume weighting of the portfolio: pre-registered verdict *no gain*.

## Rules for any idea

- Write criteria and verdict thresholds in the script header and in `RESEARCH_LOG.md` **before** the run; do not change
  them after the result.
- New work in new files. Never modify `run_breakout.py`, `core.py`, `run_market_state.py`, the `frozen_*` scripts or
  their JSON (hashes are checked).
- Binance downloads: at most 3 threads, 0.25 s pause, stop on 403/418/429 and do not restart.
- Commit locally when `RESEARCH_LOG.md` changes; never commit `results/frozen_breakout_history.csv`.
