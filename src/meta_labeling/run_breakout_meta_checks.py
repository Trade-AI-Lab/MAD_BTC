"""Checks on the MLP veto of run_breakout_meta.py: random-veto Sharpe/drawdown distribution at equal kept count, and seed stability (seeds 0-4 vs +5, +10, +20)."""
import run_breakout_meta as m
from run_breakout_meta import *
ev = build(False); lo = pd.Timestamp("2021-01-01")
cv = lambda e: pd.concat([curve(a, e[e.asset == a]).ret for a in ASSETS], axis=1).mean(axis=1).pipe(lambda r: r[pd.to_datetime(r.index) >= lo])
keep, tested = walk(ev, "mlp"); t = ev[tested]; k = t[keep[tested]]
print("mlp seeds0-4: kept", len(k), "mean", round(k.ret.mean(),4))
sh, dd = [], []
for _ in range(300):
    kk = t.sample(len(k), random_state=int(rng.integers(1e9))); r = cv(kk); s = stats(r); sh.append(s["sharpe"]); dd.append(s["maxdd"])
rk = stats(cv(k)); print("MLP kept Sharpe %.2f DD %.2f | random veto same n: Sharpe pct %.2f, mean %.2f, DD mean %.2f, share random Sharpe>=MLP %.3f, share DD better %.3f" % (rk["sharpe"], rk["maxdd"], np.percentile(sh,50), np.mean(sh), np.mean(dd), np.mean(np.array(sh)>=rk["sharpe"]), np.mean(np.array(dd)>=rk["maxdd"])))
# seed robustness
orig = m.models
for base in (5, 10, 20):
    def mk(s, base=base): return orig()["mlp"](s + base)
    m.models = lambda: {**orig(), "mlp": mk}
    kp, ts = walk(ev, "mlp"); tt = ev[ts]; kk = tt[kp[ts]]; print("seeds +%d: kept %d mean %.4f win %.3f Sharpe %.2f" % (base, len(kk), kk.ret.mean(), (kk.ret>0).mean(), stats(cv(kk))["sharpe"]))
# per year of the MLP-kept vs all
y = t.assign(y=pd.to_datetime(t.t_in).dt.year, kept=keep[tested]); print(y.groupby("y").apply(lambda g: pd.Series(dict(n=len(g), mean_all=g.ret.mean(), n_kept=g.kept.sum(), mean_kept=g[g.kept].ret.mean()))).round(3))
