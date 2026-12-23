"""WFO with a less greedy selector: at each refit, trade the equal-weight average of the top-N variants by TRAIN Sharpe (N=1 is run_walkforward.py).
N in {1,5,10,20} is itself a choice, so DSR trial counts below are grid size x 4. Same blocks / bars / costs as run_walkforward.py."""
from run_walkforward import *

def run_topn(grid, name, ns=(1, 5, 10, 20), first="2020-01-01"):
    keys = list(grid); P = {k: portfolio(*k) for k in keys}
    R = pd.DataFrame({k: P[k][0] for k in keys}); X = pd.DataFrame({k: P[k][1] for k in keys}); idx = R.index
    edges = list(pd.date_range(first, "2026-12-31", freq="YS")) + [idx.max() + pd.Timedelta(hours=4)]
    bh = pd.concat([buyhold(a) for a in ASSETS], axis=1).mean(axis=1); bh.index = pd.to_datetime(bh.index)
    rows = []
    for n in ns:
        oos, pos = [], []
        for t0, t1 in zip(edges[:-1], edges[1:]):
            tr = R[R.index < t0]; sc = pd.Series({k: sharpe(tr[k]) for k in keys}); top = sc.nlargest(n).index
            m = (idx >= t0) & (idx < t1); oos.append(R.loc[m, top].mean(axis=1)); pos.append(X.loc[m, top].mean(axis=1))
        oos, pos = pd.concat(oos), pd.concat(pos); s = stats(oos.values, pos.values)
        yr = (1 + oos).groupby(oos.index.year).prod() - 1
        s.update(grid=name, topN=n, dsr_trials=weekly_dsr(oos, len(keys) * len(ns)), worst_year=yr.min(), y2026=yr.get(2026, np.nan)); rows.append(s)
    return pd.DataFrame(rows)

if __name__ == "__main__":
    g12 = list(itertools.product((6, 12), (6, 12, 24), (False, True), (2.0,)))
    g96 = list(itertools.product((3, 6, 12, 24), (6, 12, 24, 48), (False, True), (1.5, 2.0, 2.5)))
    res = pd.concat([run_topn(g12, "grid12"), run_topn(g96, "grid96")]); pd.set_option("display.width", 200)
    print(res.round(3).to_string(index=False)); res.to_csv(f"{ROOT}/src/meta_labeling/results/walkforward_topn.csv", index=False)
