"""
Checks of the model results of run_newdata_meta.py (the one cell that looked significant: frozen rule, MLP):
(1) four disjoint seed sets of 5 seeds (the 8-coin veto failed this test); (2) per-year weighted vs plain mean return per trade;
(3) week-block bootstrap of d = sum((w - mean w) * ret) / n, the gain of the weights over equal weights (trades of one week and many coins are correlated,
so the trade-level shuffle of run_newdata_meta.py is optimistic); share of draws <= 0 is the p-value.
Usage: python run_newdata_meta_checks.py <dir with perp-<SYM>-4h.pkl>
"""
from run_newdata_meta import *


def wk_gain(t, w, B=3000):
    d = (w - w.mean()) * t.ret.values; wk = t.t_in.dt.to_period("W").astype(str).values
    g = pd.DataFrame({"d": d, "w": wk}).groupby("w").d.agg(["sum", "count"]); idx = np.arange(len(g)); out = []
    for _ in range(B):
        s = rng.choice(idx, len(idx)); out.append(g["sum"].values[s].sum() / g["count"].values[s].sum())
    out = np.array(out); return float(np.percentile(out, 5)), float((out <= 0).mean())


def main():
    rows, yrs = [], []
    for rname, vol in (("green", False), ("frozen", True)):
        ev = build_events(vol)
        for mname in ("mlp", "gboost", "logit"):
            sets = [range(5), range(5, 10), range(10, 15), range(15, 20)] if mname == "mlp" else [None]
            for si, sd in enumerate(sets):
                p, base = walk_p(ev, mname, seeds=sd) if sd is not None else walk_p(ev, mname); m = p.notna(); t = ev[m].copy(); pp, bb = p[m].values, base[m].values
                ra = port_w(t, np.ones(len(t))); sa = stats(ra)
                for sname, w in (("veto", (pp >= bb).astype(float)), ("prop", np.clip(pp / bb, 0, 2)), ("steep", np.clip(1 + 5 * (pp - bb), 0, 2))):
                    rw = port_w(t, w); sw = stats(rw); n = len(t); obs = (w * t.ret.values).sum() / n
                    perm = np.array([(rng.permutation(w) * t.ret.values).sum() / n for _ in range(1000)]); b5, pb = wk_gain(t, w)
                    rows.append(dict(rule=rname, model=mname, seedset=si, use=sname, sharpe=sw["sharpe"], sharpe_all=sa["sharpe"], gain_per_trade=obs - t.ret.mean() * w.mean(), p_trade=(perm >= obs).mean(), boot5=b5, p_week=pb,
                                     corr=float(np.corrcoef(pp, t.ret.values)[0, 1])))
                    if sname == "prop" and si == 0:
                        for y, g in t.assign(w=w, y=t.t_in.dt.year).groupby("y"):
                            yrs.append(dict(rule=rname, model=mname, year=y, n=len(g), mean_all=g.ret.mean(), mean_weighted=(g.w * g.ret).sum() / g.w.sum(), corr=float(np.corrcoef(pp[(t.t_in.dt.year == y).values], g.ret.values)[0, 1])))
    r = pd.DataFrame(rows); y = pd.DataFrame(yrs); pd.set_option("display.width", 250)
    print(r.round(3).to_string(index=False)); print(y.round(3).to_string(index=False)); r.to_csv("results/newdata_meta_checks.csv", index=False); y.to_csv("results/newdata_meta_years.csv", index=False)


if __name__ == "__main__":
    main()
