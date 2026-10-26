# Indicators: what is useful and what is not

One page, written 2026-10-25 from the logged results. Each line links the closure or verdict that holds the numbers; this page adds none. A proposal that is on the useless list dies here before it is registered.

## Useful (kept or watched)

| Indicator use | Where it works | Why it works | Status |
|---|---|---|---|
| Slow trend (12-month time-series momentum, 14 futures/ETF markets), as an overlay on SPY | Futures and ETFs, monthly decisions | Earns a risk premium and diversifies a stock book; cost is small because turnover is low | PASSED as registered ([VERDICTS L79](herc_llm/VERDICTS.md)); kept as SPY + AQMIX ([KEPT.md](KEPT.md)). Post-2013 IR only 0.30: weaker than the full history |
| Donchian trend filter ("ghost" flag) on BTC and ETH, as a sleeve with a drawdown brake | BTC, ETH, slow daily flag | Cuts exposure in long falls; return is mostly the BTC exposure kept | WATCH, diagnostic, no return claim. Fails on 25 country and commodity ETFs ([L4863](RESEARCH_LOG.md#L4863)) |
| Indicator rules as a drawdown control | Top-10 crypto perps, daily | Rules cut the fall (hold -72 %, cci_20_100 -27 %) without adding return | WATCH forward record, hma_20, cci_20_100, taker_50, read once on or after 2028-10-01 ([L5128](RESEARCH_LOG.md#L5128)) |

## Useless as a source of return

| Search | Result | Closure |
|---|---|---|
| 198 classic rules (MACD, RSI, moving averages, Bollinger, Donchian, stochastic, Aroon, TRIX) on 23 liquid ETFs, 20 bps | Best IR 0.34 below null 0.535; SMA 50/200, Donchian 100/50 and ROC 252 earn about nothing over the exposure-matched hold | [CLOSED #35](CLOSED.md) |
| The same 198 rules on 393 Binance perps, daily, 30 bps | Best IR 1.06 against null 1.88, DSR 0.57 | [CLOSED #36](CLOSED.md) |
| 140 OHLCV, volume and taker-flow rules on the top-10 perps, daily, 20 bps | Best IR 0.79 against null 1.67; out-of-bag IR -0.31 | [CLOSED #37](CLOSED.md) |
| Cross-sectional ranks and funding-rate timing, top-10 and top-30 perps | Best IR 1.02 against null 2.47 | [CLOSED #38](CLOSED.md) |
| 101 hourly rules (trend, reversal, taker flow, time of day), top-10 perps, 10 bps | Plateau gate passed on train, confirmation t 0.73 | [CLOSED #39](CLOSED.md) |
| Intraday momentum (first half-hour predicts the last) on SPY | R2 0.0000 to 0.0015; gross under 1 bp a day against about 1 bp cost | [CLOSED #30](CLOSED.md) |
| Take-profit on hourly hma, cci, taker, macd, rsi-reversal rules (descriptive) | No level helps; the macd rule falls from IR 0.58 to -0.50 to 0.03; the other four lose to cost | [L5183](RESEARCH_LOG.md#L5183) |
| Rule chosen by the market state (RSI 14, 30-day volatility, efficiency ratio) (descriptive) | RSI and efficiency ratio add nothing; volatility +0.05 IR at p 0.04 over 64 pairs, in-sample | [L5183](RESEARCH_LOG.md#L5183) |

## Rules of thumb these results give

1. **Slow beats fast.** Every indicator that earns anything trades monthly or slower. Hourly rules lose to cost before any signal shows (hma_24 net IR -3.4 at 10 bps, -10.2 at 30 bps).
2. **The deflated search kills the best of many.** Best IRs of 0.8 to 1.1 sit under null thresholds of 1.7 to 1.9 on crypto; a single rule's Sharpe means nothing without the count of rules tried.
3. **A take-profit does not repair a rule.** It cuts the right tail a trend rule lives on.
4. **Switching rules by market state only mixes the two rules,** unless the shifted-label null says otherwise; once in three label families it gave p 0.04, which is not a result.
5. **Indicators are useful as risk control and as a slow premium, not as timing.**

## Not closed

Indicators on data with a different payer: intraday index futures at about 1 bp cost, order-book or order-flow inputs, the 09:30 open candle (I61; needs the owner's MT5 export, IEX has no pre-market bars). The hourly RSI-capitulation rebound as a pooled event study needs more history or coins. Anything else on close-only ETF or crypto-perp bars is closed.
