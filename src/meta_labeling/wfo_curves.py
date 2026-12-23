"""Out-of-sample daily return series of the walk-forward of the breakout (same selection as run_walkforward.py and run_walkforward_topn.py, nothing refitted),
for the cumulative-return figure of the report. Yearly refit from 2020-01-01, expanding window, selection score = train Sharpe of the 8-coin portfolio.
Columns: wfo12 / wfo96 (best variant), top5_12 / top10_12 / top5_96 / top10_96 (average of the top-N), frozen_fixed, green_fixed, mix12 (no selection), bh, bh_scaled (exposure of wfo12).
Usage: python wfo_curves.py  -> results/wfo_series.csv"""
import itertools
from run_walkforward import *

g12 = list(itertools.product((6, 12), (6, 12, 24), (False, True), (2.0,)))
g96 = list(itertools.product((3, 6, 12, 24), (6, 12, 24, 48), (False, True), (1.5, 2.0, 2.5)))
bh = pd.concat([buyhold(a) for a in ASSETS], axis=1).mean(axis=1); bh.index = pd.to_datetime(bh.index)


def wf(grid, ns):
    keys = list(grid); P = {k: portfolio(*k) for k in keys}
    R = pd.DataFrame({k: P[k][0] for k in keys}); X = pd.DataFrame({k: P[k][1] for k in keys}); idx = R.index
    edges = list(pd.date_range("2020-01-01", "2026-12-31", freq="YS")) + [idx.max() + pd.Timedelta(hours=4)]
    out = {n: ([], []) for n in ns}
    for t0, t1 in zip(edges[:-1], edges[1:]):
        tr = R[R.index < t0]; sc = pd.Series({k: sharpe(tr[k]) for k in keys}); m = (idx >= t0) & (idx < t1)
        for n in ns:
            top = sc.nlargest(n).index; out[n][0].append(R.loc[m, top].mean(axis=1)); out[n][1].append(X.loc[m, top].mean(axis=1))
    return R, X, {n: (pd.concat(a), pd.concat(b)) for n, (a, b) in out.items()}


R12, X12, o12 = wf(g12, (1, 5, 10)); R96, X96, o96 = wf(g96, (1, 5, 10))
S = {"wfo12": o12[1][0], "top5_12": o12[5][0], "top10_12": o12[10][0], "wfo96": o96[1][0], "top5_96": o96[5][0], "top10_96": o96[10][0]}
ix = S["wfo12"].index
S["frozen_fixed"] = R12[(12, 24, True, 2.0)].reindex(ix); S["green_fixed"] = R12[(12, 24, False, 2.0)].reindex(ix); S["mix12"] = R12.reindex(ix).mean(axis=1)
S["bh"] = bh.reindex(ix).fillna(0); S["bh_scaled"] = S["bh"] * float(o12[1][1].mean())
D = pd.DataFrame(S); D = (1 + D).groupby(D.index.floor("D")).prod() - 1
D.to_csv("results/wfo_series.csv")
for c in D:
    r = D[c]; eq = (1 + r).cumprod(); y = (r.index[-1] - r.index[0]).days / 365.25
    print(f"{c:14s} CAGR {eq.iloc[-1] ** (1 / y) - 1:6.1%} Sharpe {r.mean() / r.std() * 365 ** .5:5.2f} DD {(eq / eq.cummax() - 1).min():6.1%}")
