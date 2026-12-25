"""
Shared statistics for the NEW scripts (written 2026-12-25). The older scripts keep their own copies: many are frozen (hash stored) or
already gave the reported numbers. tests/test_stats_common.py checks that each function below gives the same numbers as the copy it
replaces, with the same random generator state.

  sharpe, perf                 Sharpe (per period or annualised), and final / annual return, max drawdown, Calmar, time in market
  week_table                   sum and count of trade returns per calendar week (the block of every bootstrap here)
  boot_mean                    week-block bootstrap of the mean trade return              (= run_pit_universe.boot_mean)
  boot_diff                    same, difference of two groups of trades, P(diff <= 0)     (= run_pit_universe.boot_diff)
  boot_paired_diff             same, mean of a - b on the same trades                      (= run_limit_entry.boot_diff)
  boot_sharpe_diff             week-block bootstrap of Sharpe(a) - Sharpe(b), aligned bar returns  (= run_pit_volweight.paired_boot)
  psr, dsr, expected_max_sr    probabilistic and deflated Sharpe ratio (Bailey and Lopez de Prado 2014; = core.deflated_sharpe_ratio
                               for n_trials >= 2; with n_trials = 1 the benchmark is 0, so dsr = psr, not 1 as in the old function)
Every bootstrap takes rng (a numpy Generator); pass one with a fixed seed.
"""
import numpy as np, pandas as pd
from scipy.stats import norm

EULER = 0.5772156649


def sharpe(r, bpy=None):
    """mean / std (ddof 1) of r; times sqrt(bpy) when bpy (bars per year) is given; nan if fewer than 3 values or std 0"""
    r = np.asarray(r, dtype=float); r = r[~np.isnan(r)]
    if len(r) < 3: return np.nan
    s = r.std(ddof=1)
    if s == 0: return np.nan
    return float(r.mean() / s * (np.sqrt(bpy) if bpy else 1.0))


def perf(r, bpy):
    """bar returns r (Series) -> final value of 1, annual return, annualised Sharpe, max drawdown, Calmar, share of bars with r != 0"""
    r = pd.Series(r).dropna(); eq = (1 + r).cumprod(); dd = float((eq / eq.cummax() - 1).min()); ann = float(eq.iloc[-1] ** (bpy / len(r)) - 1)
    return dict(final=float(eq.iloc[-1]), ann=ann, sharpe=sharpe(r, bpy), maxdd=dd, calmar=ann / abs(dd) if dd else np.nan, in_mkt=float((r != 0).mean()))


def week_table(t, x):
    """t: entry times, x: trade returns -> DataFrame indexed by week (period W), columns sum and count"""
    return pd.DataFrame({"x": np.asarray(x, dtype=float)}, index=pd.DatetimeIndex(t)).groupby(pd.DatetimeIndex(t).to_period("W")).x.agg(["sum", "count"])


def _draws(rng, n, B):
    return (rng.choice(np.arange(n), n) for _ in range(B))      # one call per draw: same random stream as the older loops


def boot_mean(t, x, B=2000, rng=None, q=(5, 50, 95)):
    """percentiles q of the mean trade return over B resamples of whole weeks (with replacement)"""
    rng = rng if rng is not None else np.random.default_rng(0)
    a = week_table(t, x); s, c = a["sum"].values, a["count"].values; out = []
    for i in _draws(rng, len(a), B):
        n = c[i].sum()
        if n: out.append(s[i].sum() / n)
    return np.percentile(out, q)


def boot_diff(t1, x1, t2, x2, B=2000, rng=None, q=(5, 50, 95)):
    """mean(group 1) - mean(group 2), weeks of both groups resampled together; returns (percentiles q, P(diff <= 0))"""
    rng = rng if rng is not None else np.random.default_rng(0)
    a, b = week_table(t1, x1), week_table(t2, x2); w = a.index.union(b.index); a = a.reindex(w, fill_value=0); b = b.reindex(w, fill_value=0)
    sa, ca, sb, cb = a["sum"].values, a["count"].values, b["sum"].values, b["count"].values; out = []
    for i in _draws(rng, len(w), B):
        if ca[i].sum() and cb[i].sum(): out.append(sa[i].sum() / ca[i].sum() - sb[i].sum() / cb[i].sum())
    return np.percentile(out, q), float((np.array(out) <= 0).mean())


def boot_paired_diff(t, a, b, B=2000, rng=None):
    """the same trades under two treatments: (mean of a - b, 5th and 95th percentile over week resamples)"""
    rng = rng if rng is not None else np.random.default_rng(0)
    d = np.asarray(a, dtype=float) - np.asarray(b, dtype=float); M = week_table(t, d)[["sum", "count"]].values.astype(float); bs = []
    for i in _draws(rng, len(M), B):
        s = M[i].sum(axis=0); bs.append(s[0] / s[1])
    return float(d.mean()), float(np.percentile(bs, 5)), float(np.percentile(bs, 95))


def boot_sharpe_diff(a, b, bpy, B=2000, rng=None, q=(5, 50, 95)):
    """aligned bar returns a, b (Series on the same time index): percentiles of annualised Sharpe(a) - Sharpe(b) over week resamples
    (Sharpe from the resampled sums, population std, as in run_pit_volweight)"""
    rng = rng if rng is not None else np.random.default_rng(0)
    df = pd.concat([a, b], axis=1, keys=["a", "b"]).dropna(); w = df.index.to_period("W")
    M = df.assign(a2=df.a ** 2, b2=df.b ** 2, n=1.0).groupby(w).sum()[["n", "a", "a2", "b", "b2"]].values; out = []
    for i in _draws(rng, len(M), B):
        t = M[i].sum(axis=0); n = t[0]
        sa = (t[1] / n) / np.sqrt(t[2] / n - (t[1] / n) ** 2); sb = (t[3] / n) / np.sqrt(t[4] / n - (t[3] / n) ** 2); out.append((sa - sb) * np.sqrt(bpy))
    return np.percentile(out, q)


def expected_max_sr(n_trials, n_obs):
    """Sharpe (per period) that the best of n_trials independent zero-mean strategies reaches by luck; 0 for one trial"""
    if n_trials <= 1: return 0.0
    z = (1 - EULER) * norm.ppf(1 - 1 / n_trials) + EULER * norm.ppf(1 - 1 / (n_trials * np.e))
    return float(z / np.sqrt(n_obs))


def psr(sr, n_obs, skew=0.0, kurt=3.0, sr0=0.0):
    """probability that the true per-period Sharpe exceeds sr0, given the observed sr on n_obs returns (kurt = 3 for normal)"""
    if n_obs < 2: return np.nan
    den = np.sqrt(1.0 - skew * sr + (kurt - 1.0) / 4.0 * sr ** 2)
    if den == 0 or np.isnan(den): return np.nan
    return float(norm.cdf((sr - sr0) * np.sqrt(n_obs - 1) / den))


def dsr(sr, n_trials, n_obs, skew=0.0, kurt=3.0):
    """deflated Sharpe ratio: psr against the luck benchmark of n_trials trials"""
    if n_trials < 1: return np.nan
    return psr(sr, n_obs, skew, kurt, expected_max_sr(n_trials, n_obs))
