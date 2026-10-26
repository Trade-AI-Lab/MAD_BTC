"""Descriptive check (not registered, nothing gated): do a take-profit and an RSI-chosen rule add anything to hourly indicator rules on the top-10 perps?

    A. take-profit: entry at the open of the bar after the flag, exit at entry x (1 + m x daily ATR14 / price) if the bar's high reaches it
       (filled at max(level, open)), else the rule's own exit; flat until the rule's next entry. m in (none, 1, 2, 3). Net 10/20/30 bps one-way, funding paid.
    B. adaptive: macd variants chosen by the lagged daily RSI14 of the coin (>= 50 picks rule i, else rule j); all 81 (i, j) pairs against
       a circular-shift null of the RSI label (the null max over the 81 pairs).

    C. the same shifted-label null for two further labels: 30-day realised volatility above its 365-day median (macd i in high vol, macd j in low vol)
       and 30-day efficiency ratio above its 365-day median (macd i in a trend, a reversal rule j otherwise)

    uv run python research/crypto_tp_check.py
"""

from __future__ import annotations

import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from research import crypto_hourly_search as hs                                 # noqa: E402

RULES = ("hma_24", "cci_24_100", "taker_24", "macd_24_52", "rsirev_14_30")
MULT = (None, 1.0, 2.0, 3.0)
COSTS = (0.0010, 0.0020, 0.0030)
MACDS = [n for n in hs.NAMES if n.startswith("macd_")]
REV = [n for n in hs.NAMES if n.startswith(("rsirev_", "bollrev_", "zrev_"))]
SEED, DRAWS, YEAR = 20261110, 200, 24 * 365


def runs(pos: np.ndarray):
    """(start, end) half-open index pairs of the contiguous True segments."""
    d = np.diff(pos.astype(np.int8), prepend=0, append=0)
    return zip(np.flatnonzero(d == 1), np.flatnonzero(d == -1))


def take_profit(pos, o, h, c, atrp, m):
    """Per-bar gross return of one coin under a take-profit multiple m of daily ATR (None: the rule alone), and the position actually held."""
    held, g = np.zeros_like(pos), np.zeros(len(pos))
    for a, b in runs(pos):
        e, hit, fill = o[a], b, None
        if m is not None and np.isfinite(atrp[a]):
            tp = e * (1 + m * atrp[a])
            w = np.flatnonzero(h[a:b] >= tp)
            if len(w):
                hit, fill = a + w[0] + 1, (tp if w[0] == 0 else max(tp, o[a + w[0]]))
        held[a:hit] = True
        px = c[a:hit].copy()
        if fill is not None:
            px[-1] = fill
        g[a:hit] = px / np.r_[e, c[a:hit - 1]] - 1
    return g, held


def daily_rsi_hourly(c: pd.Series, n: int = 14) -> pd.Series:
    """Wilder RSI of the UTC daily close, known from the start of the next day, on the hourly index."""
    d = c.resample("D").last().dropna()
    dl = d.diff()
    up, dn = dl.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean(), (-dl.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    r = (100 - 100 / (1 + up / dn.clip(lower=1e-12))).shift(1)
    return r.reindex(c.index.floor("D")).set_axis(c.index)


def daily_labels(c: pd.Series) -> tuple[pd.Series, pd.Series]:
    """Lagged daily 30-day realised volatility and efficiency ratio, each as 'above its trailing 365-day median' (NaN until known), on the hourly index."""
    d = c.resample("D").last().dropna()
    r = d.pct_change()
    vol = r.rolling(30).std()
    er = d.diff(30).abs() / d.diff().abs().rolling(30).sum().clip(lower=1e-12)
    out = []
    for x in (vol, er):
        lab = (x > x.rolling(365, min_periods=180).median()).astype(float).where(x.rolling(365, min_periods=180).median().notna()).shift(1)
        out.append(lab.reindex(c.index.floor("D")).set_axis(c.index))
    return out[0], out[1]


def stats(x: np.ndarray, hold_x: np.ndarray | None = None) -> dict:
    x = x[np.isfinite(x)]
    eq = np.cumsum(x)
    return dict(ann=x.mean() * YEAR, ir=x.mean() / max(x.std(ddof=1), 1e-12) * np.sqrt(YEAR), mdd=float((eq - np.maximum.accumulate(eq)).min()))


def main() -> int:
    P, R, valid, coins, cal = hs.build(until=None, since=None)
    fr = hs.load_hourly()
    nm = {k: i for i, k in enumerate(hs.NAMES)}
    n = valid.sum(0)
    O, H, C = (np.vstack([fr[c][k].reindex(cal).to_numpy() for c in coins]) for k in ("open", "high", "close"))
    ATR = np.full(C.shape, np.nan)
    RSI, VOL, ER = (np.full(C.shape, np.nan) for _ in range(3))
    for a, c in enumerate(coins):
        d = fr[c].reindex(cal)
        dd = d.resample("D").agg({"high": "max", "low": "min", "close": "last"}).dropna()
        tr = pd.concat([dd.high - dd.low, (dd.high - dd.close.shift()).abs(), (dd.low - dd.close.shift()).abs()], axis=1).max(axis=1)
        ATR[a] = (tr.rolling(14).mean().shift(1) / dd.close.shift(1)).reindex(cal.floor("D")).to_numpy()
        rs = daily_rsi_hourly(d["close"])
        RSI[a] = (rs >= 50).astype(float).where(rs.notna()).to_numpy()
        VOL[a], ER[a] = (x.to_numpy() for x in daily_labels(d["close"]))
    FUND = np.vstack([np.nan_to_num(pd.Series(C[a]).pct_change(fill_method=None).to_numpy()) for a in range(len(coins))]) - R

    print(f"coins {len(coins)}  hours {len(cal)}  window {cal[0]:%Y-%m-%d} .. {cal[-1]:%Y-%m-%d}\n\nA. take-profit (absolute net long/flat, equal weight; ann = mean x 8760)")
    rows = []
    for rule in RULES:
        for m in MULT:
            acc = {c: np.zeros(len(cal)) for c in COSTS}
            expo = np.zeros(len(cal))
            for a in range(len(coins)):
                v = valid[a]
                if v.sum() < 3:
                    continue
                g, held = take_profit(P[nm[rule], a] & v, O[a], H[a], C[a], ATR[a], m)
                turn = np.abs(np.diff(held.astype(np.int8), prepend=0))
                for c in COSTS:
                    acc[c] += np.where(v, held * (np.nan_to_num(g) - FUND[a]) - c * turn, 0.0)
                expo += held & v
            for c in COSTS:
                s = stats((acc[c] / np.maximum(n, 1))[n > 0])
                rows.append(dict(rule=rule, tp="none" if m is None else f"{m:g}xATR", cost_bp=c * 1e4, exposure=float((expo / np.maximum(n, 1))[n > 0].mean()), **s))
    df = pd.DataFrame(rows)
    df.to_csv(os.path.join(hs.OUTS, "crypto_tp_check.csv"), index=False)
    print(df[df.cost_bp == 20].round(3).to_string(index=False))
    print("\n  10 / 30 bps IR:", "  ".join(f"{r.rule}/{r.tp}@{int(r.cost_bp)}={r.ir:.2f}" for r in df[df.cost_bp != 20].itertuples() if r.tp in ("none", "2xATR")))

    def adaptive(title: str, label: np.ndarray, A: list, B: list, draws: int) -> None:
        """Rule A[i] where the label is 1, B[j] where 0, all pairs, 20 bps absolute net IR; null = best pair under a circular shift of each coin's label."""
        pa, pb = (np.array([P[nm[k]] for k in ks]) for ks in (A, B))
        hi, ok = label == 1, np.isfinite(label)

        def ir_pairs(hi_):
            out = np.full((len(A), len(B)), np.nan)
            for i in range(len(A)):
                for j in range(len(B)):
                    pos = np.where(hi_, pa[i], pb[j]) & valid & ok
                    turn = np.abs(np.diff(pos.astype(np.int8), axis=1, prepend=0))
                    out[i, j] = stats(((np.where(pos, R, 0.0) - 0.0020 * turn).sum(0) / np.maximum(n, 1))[n > 0])["ir"]
            return out
        obs = ir_pairs(hi)
        rng = np.random.default_rng(SEED)
        null = [np.nanmax(ir_pairs(np.vstack([np.roll(hi[a], s_) for a, s_ in enumerate(rng.integers(24 * 21, 10 ** 5, len(coins)))]))) for _ in range(draws)]
        i, j = np.unravel_index(np.nanargmax(obs), obs.shape)
        sing = max(stats(((np.where(P[nm[k]] & valid, R, 0.0) - 0.0020 * np.abs(np.diff((P[nm[k]] & valid).astype(np.int8), axis=1, prepend=0))).sum(0) / np.maximum(n, 1))[n > 0])["ir"] for k in set(A + B))
        print(f"\n{title}\n  best single rule IR {sing:.2f}   best pair: label=1 -> {A[i]}, label=0 -> {B[j]}  IR {obs[i, j]:.2f}   ({len(A) * len(B)} pairs)")
        print(f"  shifted-label null of the best pair: median {np.median(null):.2f}  95th pct {np.percentile(null, 95):.2f}  p {(np.array(null) >= obs[i, j]).mean():.3f}")

    adaptive("B. macd by daily RSI14 >= 50", RSI, MACDS, MACDS, DRAWS)
    adaptive("C1. macd fast/slow by 30d volatility above its median (label 1 = high volatility)", VOL, MACDS, MACDS, 100)
    adaptive("C3. trend (macd) vs reversal rule by 30d efficiency ratio above its median (label 1 = trending)", ER, MACDS, REV, 100)
    return 0


if __name__ == "__main__":
    sys.exit(main())
