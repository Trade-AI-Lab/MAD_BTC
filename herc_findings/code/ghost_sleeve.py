"""The ghost-filtered Donchian rule and its BTC/ETH sleeve, pure functions. PREREG [2026-10-20].

Ported from `quant_crypto/donchian_strategies/donchian_crypto.py` (`donchian_signal`, `ghost_filter`, `long_flags`) and
checked against it bar by bar when that checkout is present. Hourly closes in, flags and net returns out; no I/O here.

    signal  +1 close > max(previous 184 closes), -1 close < min(previous 184), held until the opposite break
    ghost   a +1 regime is traded only if the opposite leg it closed lost money (entered/exited at transition closes)
    flag    the flag at the close of bar t is the position held over bar t+1; flat = cash earning 0
    sleeve  1/2 BTC leg + 1/2 ETH leg, each leg rebalanced to one half every hour, 30 bp per side on position changes
"""

from __future__ import annotations

import numpy as np
import pandas as pd

LOOKBACK, COST = 185, 0.003


def donchian_signal(close: np.ndarray, lookback: int = LOOKBACK) -> np.ndarray:
    """Persistent +-1 breakout signal (0 before the first breakout); bands exclude the current bar."""
    s = pd.Series(close)
    upper = s.rolling(lookback - 1, min_periods=1).max().shift(1).to_numpy()
    lower = s.rolling(lookback - 1, min_periods=1).min().shift(1).to_numpy()
    raw = np.where(close > upper, 1.0, np.where(close < lower, -1.0, np.nan))
    return pd.Series(raw).ffill().fillna(0.0).to_numpy()


def ghost_filter(close: np.ndarray, signal: np.ndarray) -> np.ndarray:
    """Regime k keeps its direction only if leg k-1 (opposite direction, at transition closes) lost money."""
    prev = np.concatenate(([0.0], signal[:-1]))
    t = np.flatnonzero((signal != prev) & (signal != 0))
    if t.size == 0:
        return np.zeros_like(signal)
    d = signal[t]
    outcome = np.sign(d[:-1] * (close[t[1:]] - close[t[:-1]]))
    keep = np.concatenate(([False], outcome == -1.0))
    regime = np.cumsum(np.isin(np.arange(signal.size), t)) - 1
    gated = np.where(keep, d, 0.0)
    return np.where(regime >= 0, gated[np.maximum(regime, 0)], 0.0)


def long_flags(close: np.ndarray, lookback: int = LOOKBACK, filtered: bool = True) -> np.ndarray:
    """Flag at bar t (True = hold over bar t+1)."""
    sig = np.concatenate(([0.0], donchian_signal(close, lookback)[:-1]))
    return (ghost_filter(close, sig) if filtered else sig) == 1.0


def sleeve(close: pd.DataFrame, cost: float = COST, filtered: bool = True) -> pd.DataFrame:
    """Hourly net return of the 1/2 + 1/2 sleeve, with its legs. `close` has one column per coin on a gap-free hourly index.

    Position over bar t+1 is flag_t, so the return of bar t+1 uses close_{t+1}/close_t - 1 and the flag known at t.
    The cost is charged on the hour a position changes, on half the capital per leg. filtered=False gives the
    unfiltered 50/50 pair (always long, hourly rebalanced, no cost): the control."""
    r = close.pct_change(fill_method=None).fillna(0.0)
    out = {}
    for c in close.columns:
        pos = (pd.Series(long_flags(close[c].to_numpy()), index=close.index).shift(1, fill_value=False).astype(float)
               if filtered else pd.Series(1.0, index=close.index))
        out[c] = 0.5 * (pos * r[c] - cost * pos.diff().abs().fillna(pos.iloc[0]))
    df = pd.DataFrame(out)
    df["sleeve"] = df.sum(axis=1)
    return df


def monthly(hourly: pd.Series) -> pd.Series:
    """Hourly simple returns compounded by UTC calendar month, indexed by Period[M]."""
    return (1 + hourly).groupby(hourly.index.to_period("M")).prod() - 1


def hourly_grid(close: pd.DataFrame) -> pd.DataFrame:
    """Gap-free hourly grid; a missing candle takes the previous close (Freqtrade's fill_missing)."""
    return close.sort_index().resample("1h").last().ffill()
