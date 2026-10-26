"""Volatility-scaled breakout events, pure functions. Ported from MAD_BTC (`src/meta_labeling/run_breakout.py`, frozen rule 2026-10-25).

    zb_t   (log close[t-1] - log close[t-1-k]) / (sigma1 x sqrt(k)),  sigma1 = std of 1-bar log returns over `sigma_window` bars, lagged
    event  first bar whose lagged zb crosses above `zb` (and, optionally, lagged volume / mean50 > `spike`); entered at open[t],
           held `hold` bars, left at open[t + hold]; no overlap per coin; fee charged on both sides
    frozen k = 12, hold = 24, zb = 2.0, spike = 1.5 on 4-hour bars, fee 0.1 % per side

No I/O. The rule is NOT a result here: MAD_BTC reports it as borderline (Deflated Sharpe 0.90-0.96 at 100-300 trials, spot, 0.1 % fee).
It enters this program only through /prereg (exposure-matched hold, 10 / 20 / 30 bps, circular-shift null).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

K, HOLD, ZB, SPIKE, VOL_WIN, SIG_WIN, FEE = 12, 24, 2.0, 1.5, 50, 100, 0.001


def entry_flags(close: np.ndarray, volume: np.ndarray | None = None, k: int = K, zb: float = ZB, spike: float | None = SPIKE,
                vol_win: int = VOL_WIN, sig_win: int = SIG_WIN) -> np.ndarray:
    """Signal known at the open of bar t (True = enter at open[t]); uses bars before t only. NaN-safe: False until the windows fill."""
    c = np.log(close)
    sig = pd.Series(np.diff(c, prepend=np.nan)).rolling(sig_win).std().to_numpy()
    z = np.full(len(c), np.nan)
    z[k:] = (c[k:] - c[:-k]) / (sig[k:] * np.sqrt(k))
    z1, z2 = np.r_[np.nan, z[:-1]], np.r_[np.nan, np.nan, z[:-2]]
    flag = (z1 > zb) & ~(z2 > zb)
    if spike is not None:
        vr = (pd.Series(volume) / pd.Series(volume).rolling(vol_win).mean()).to_numpy()
        flag &= np.r_[np.nan, vr[:-1]] > spike
    return flag


def trades(open_: np.ndarray, flag: np.ndarray, hold: int = HOLD, fee: float = FEE) -> pd.DataFrame:
    """Non-overlapping long trades: entry index, exit index (= entry + hold), net return after `fee` on both sides."""
    out, busy, n = [], -1, len(open_)
    for t in np.flatnonzero(flag):
        if t <= busy or t + hold >= n:
            continue
        out.append((t, t + hold, open_[t + hold] / open_[t] * (1 - fee) ** 2 - 1))
        busy = t + hold
    return pd.DataFrame(out, columns=["i_in", "i_out", "ret"]).astype({"i_in": int, "i_out": int})


def position(n: int, tr: pd.DataFrame) -> np.ndarray:
    """0/1 holding over each bar [i_in, i_out) of one coin."""
    pos = np.zeros(n, dtype=bool)
    for a, b in zip(tr["i_in"].to_numpy(), tr["i_out"].to_numpy()):
        pos[a:b] = True
    return pos
