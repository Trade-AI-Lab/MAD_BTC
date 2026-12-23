"""
Walk-forward of the MAD-free breakout. The report's numbers pick k, H, volume AFTER seeing the whole sample (12 variants).
Here the variant is chosen at each refit date using ONLY earlier bars, then traded on the next block (expanding window).
  grid12 : k{6,12} x H{6,12,24} x vol{no,yes}, zb=2         (the report's grid)
  grid96 : k{3,6,12,24} x zb{1.5,2,2.5} x H{6,12,24,48} x vol{no,yes}   (wider: tests the selection itself)
Selection score on the train bars: portfolio Sharpe (8 coins, equal weight). Baselines on the SAME test bars:
  fixed frozen rule (k12,H24,vol), fixed green rule, equal-weight mix of all variants (no selection), buy-and-hold.
Usage: python run_walkforward.py            -> results/walkforward_*.csv
"""
import itertools, sys
from core import *

ZB_DEF, VOLSPIKE = 2.0, 1.5


def events_zb(a, k, H, vol, zbt):
    """Same as run_breakout.breakout_events with a free zb threshold (identical at zbt=2.0, asserted below)."""
    d = df_of(a); c = np.log(d["close"].values); n = len(d)
    r1 = pd.Series(np.diff(c, prepend=np.nan)); sig = r1.rolling(100).std().values
    zb = np.full(n, np.nan); zb[k:] = (c[k:] - c[:-k]) / (sig[k:] * np.sqrt(k))
    vr = (d["volume"] / d["volume"].rolling(50).mean()).values
    z1 = np.r_[np.nan, zb[:-1]]; z2 = np.r_[np.nan, np.nan, zb[:-2]]; v1 = np.r_[np.nan, vr[:-1]]
    s = (z1 > zbt) & ~(z2 > zbt)
    if vol: s &= v1 > VOLSPIKE
    o = d["open"].values; out = []; busy = -1
    for t in np.flatnonzero(s):
        if t <= busy or t + H >= n: continue
        out.append((t, t + H, (o[t + H] / o[t]) * (1 - FEE) ** 2 - 1)); busy = t + H
    return pd.DataFrame(out, columns=["i_in", "i_out", "ret"])


def portfolio(k, H, vol, zbt):
    cs = [curve(a, events_zb(a, k, H, vol, zbt)) for a in ASSETS]
    ret = pd.concat([c.ret for c in cs], axis=1).mean(axis=1)
    pos = pd.concat([c.pos for c in cs], axis=1).mean(axis=1)
    ret.index = pd.to_datetime(ret.index); pos.index = ret.index
    return ret, pos


def sharpe(r):
    return r.mean() / r.std() * np.sqrt(BPY) if len(r) > 100 and r.std() > 0 else -np.inf


def run(grid, name, step, first_test, last):
    keys = list(grid)
    P = {k: portfolio(*k) for k in keys}
    R = pd.DataFrame({k: P[k][0] for k in keys}); X = pd.DataFrame({k: P[k][1] for k in keys})
    bh = pd.concat([buyhold(a) for a in ASSETS], axis=1).mean(axis=1); bh.index = pd.to_datetime(bh.index)
    idx = R.index
    edges = pd.date_range(first_test, last, freq=step); edges = list(edges) + [idx.max() + pd.Timedelta(hours=4)]
    oos, pos, chosen = [], [], []
    for t0, t1 in zip(edges[:-1], edges[1:]):
        tr = R[R.index < t0]
        best = max(keys, key=lambda k: sharpe(tr[k]))
        m = (idx >= t0) & (idx < t1)
        oos.append(R.loc[m, best]); pos.append(X.loc[m, best])
        chosen.append(dict(test_from=t0.date(), test_to=t1.date(), chosen=str(best), train_sharpe=round(sharpe(tr[best]), 2),
                           oos_sharpe=round(sharpe(R.loc[m, best]), 2), oos_ret=round((1 + R.loc[m, best]).prod() - 1, 4)))
    oos = pd.concat(oos); pos = pd.concat(pos); sl = R.index.isin(oos.index)
    rows = {"walk-forward (selected)": (oos, pos),
            "frozen rule fixed (k12 H24 vol)": (R[(12, 24, True, 2.0)][sl], X[(12, 24, True, 2.0)][sl]),
            "green rule fixed (k12 H24 no vol)": (R[(12, 24, False, 2.0)][sl], X[(12, 24, False, 2.0)][sl]),
            "equal mix of all variants": (R[sl].mean(axis=1), X[sl].mean(axis=1)),
            "buy & hold 8 coins": (bh.reindex(oos.index).fillna(0), pd.Series(1.0, index=oos.index))}
    e = float(pos.mean())
    rows["buy & hold x exposure of WF"] = (bh.reindex(oos.index).fillna(0) * e, pd.Series(e, index=oos.index))
    out = []
    for lab, (r, p) in rows.items():
        s = stats(r.values, p.values); s["name"] = lab
        s["dsr_%d" % len(keys)] = weekly_dsr(r, len(keys)) if lab.startswith("walk") else np.nan
        s["dsr_100"] = weekly_dsr(r, 100) if lab.startswith("walk") else np.nan
        out.append(s)
    res = pd.DataFrame(out).set_index("name")
    yr = pd.DataFrame({lab: (1 + r).groupby(r.index.year).prod() - 1 for lab, (r, p) in rows.items()})
    ch = pd.DataFrame(chosen)
    print(f"\n===== {name}: {len(keys)} variants, refit {step}, OOS {oos.index.min().date()} -> {oos.index.max().date()} =====")
    print(res.round(3).to_string()); print("\ncalendar-year OOS return:"); print(yr.round(3).to_string())
    print("\nchosen variant per block:"); print(ch.to_string(index=False))
    yr.to_csv(f"{ROOT}/src/meta_labeling/results/walkforward_{name}_years.csv")
    res.to_csv(f"{ROOT}/src/meta_labeling/results/walkforward_{name}.csv"); ch.to_csv(f"{ROOT}/src/meta_labeling/results/walkforward_{name}_choices.csv", index=False)
    return res


if __name__ == "__main__":
    # sanity: identical to the report's event generator
    from run_breakout import breakout_events
    for a in ASSETS[:3]:
        assert breakout_events(a, 12, 24, True).equals(events_zb(a, 12, 24, True, 2.0)), a
    g12 = list(itertools.product((6, 12), (6, 12, 24), (False, True), (2.0,)))
    g96 = list(itertools.product((3, 6, 12, 24), (6, 12, 24, 48), (False, True), (1.5, 2.0, 2.5)))
    g12 = [(k, H, v, z) for k, H, v, z in g12]; g96 = [(k, H, v, z) for k, H, v, z in g96]
    last = pd.Timestamp("2026-12-31")
    run(g12, "grid12_yearly", "YS", "2020-01-01", last)
    run(g12, "grid12_halfyear", "6MS", "2020-01-01", last)
    run(g96, "grid96_yearly", "YS", "2020-01-01", last)
