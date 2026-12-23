"""
Model on the breakout trades of the 50 other coins (run_newdata.py universe, 4h perpetuals, funding not modelled), two uses of one model:
  (a) VETO  : keep the trade if P(win) >= win rate of the training trades (as run_breakout_meta.py on 8 coins);
  (b) SIZE  : weight the trade by the model: prop  w = clip(p / base, 0, 2);  steep  w = clip(1 + 5 (p - base), 0, 2), base = training win rate.
Entry rules unchanged (green k12/H24 no volume, frozen k12/H24 + volume). Models: logistic, gradient boosting, MLP (5 seeds). Features at entry only (as run_breakout_meta.py).
Walk-forward by calendar year from 2021, train = earlier trades whose exit + 2 days is before the block, pooled over the 50 coins (coin identity not a feature).
Trials counted for the DSR: 2 rules x 3 models x 3 uses (veto, prop, steep) = 18, all reported.
Controls: veto -> random veto with the same number kept (2000 draws) and week-block bootstrap of kept - vetoed;
          size -> the same weights shuffled across the test trades (2000 draws; same exposure), statistic = sum(w * ret) / n.
Benchmark of sized rows: all trades at weight 1 (Sharpe is scale free; return is scaled by the mean weight).
Usage: python run_newdata_meta.py <dir with perp-<SYM>-4h.pkl>
"""
import warnings; warnings.filterwarnings("ignore")
import run_newdata as nd
from run_newdata import *
from run_meta import features
from run_breakout_meta import TAB, SEQ, models
rng = np.random.default_rng(33); K = 12; SINCE = pd.Timestamp("2021-01-01")


def build_events(vol):
    parts = []
    for a in nd.A:
        d = df_of(a); ev = breakout_events(a, K, 24, vol).reset_index(drop=True)
        if not len(ev): continue
        f = features(d, pd.Series(np.nan, index=d.index)); c = np.log(d["close"].values); r1 = pd.Series(np.diff(c, prepend=np.nan)); sig = r1.rolling(100).std()
        zb = pd.Series(np.nan, index=d.index); zb.iloc[K:] = (c[K:] - c[:-K]) / (sig.values[K:] * np.sqrt(K))
        f["zb"] = zb.shift(1); f["zb2"] = zb.shift(2)
        seq = pd.concat({f"s{i}": (r1 / sig.shift(1)).shift(i + 1) for i in range(SEQ)}, axis=1)
        X = pd.concat([f[TAB], seq], axis=1).iloc[ev["i_in"].values].reset_index(drop=True)
        ev["asset"] = a; ev["t_in"] = d["open_date"].values[ev["i_in"].values]; ev["t_out"] = d["open_date"].values[ev["i_out"].values]
        parts.append(pd.concat([ev, X], axis=1))
    ev = pd.concat(parts).sort_values("t_in").reset_index(drop=True).dropna()
    ref = nd.build(vol)[0]; keys = set(zip(ref.asset, ref.i_in))  # same events as run_newdata.py (coins with at least 200 days of history)
    return ev[[(a, i) in keys for a, i in zip(ev.asset, ev.i_in)]].reset_index(drop=True)


def walk_p(ev, name, first="2021-01-01", seeds=range(5)):
    """out-of-sample P(win) and training base rate for each trade of the test blocks (NaN elsewhere)."""
    cols = TAB + [f"s{i}" for i in range(SEQ)]; cm = TAB if name == "logit" else cols
    p = pd.Series(np.nan, index=ev.index); base = pd.Series(np.nan, index=ev.index)
    edges = list(pd.date_range(first, "2026-12-31", freq="YS")) + [pd.Timestamp("2027-01-01")]
    for t0, t1 in zip(edges[:-1], edges[1:]):
        tr = ev[ev["t_out"] + EMBARGO < t0.to_datetime64()]; te = ev[(ev["t_in"] >= t0.to_datetime64()) & (ev["t_in"] < t1.to_datetime64())]
        if len(tr) < 100 or len(te) == 0 or (tr.ret > 0).nunique() < 2: continue
        y = (tr.ret > 0).astype(int).values
        p[te.index] = np.mean([models()[name](s).fit(tr[cm].values, y).predict_proba(te[cm].values)[:, 1] for s in (seeds if name == "mlp" else [0])], axis=0)
        base[te.index] = y.mean()
    return p, base


def curve_w(a, sel, w):
    """per-bar net return of coin a with trade weights w (fee scales with the weight)."""
    d = df_of(a); o = d["open"].values; r = np.zeros(len(d))
    for i, j, wi in zip(sel["i_in"].values, sel["i_out"].values, w):
        r[i:j] = wi * (o[i + 1:j + 1] / o[i:j] - 1); r[i] -= wi * FEE; r[j - 1] -= wi * FEE
    return pd.Series(r, index=pd.to_datetime(d["open_date"].values))


def port_w(t, w):
    s = pd.concat([curve_w(a, t[t.asset == a], w[(t.asset == a).values]) for a in nd.A], axis=1).mean(axis=1)
    return s[s.index >= SINCE]


def main():
    pd.set_option("display.width", 250); out = []
    for rname, vol in (("green", False), ("frozen", True)):
        ev = build_events(vol)
        for mname in ("logit", "gboost", "mlp"):
            p, base = walk_p(ev, mname); m = p.notna(); t = ev[m].copy(); pp, bb = p[m].values, base[m].values
            ra = port_w(t, np.ones(len(t))); sa = stats(ra); n = len(t)
            print(f"{rname} {mname}: {n} test trades, mean {t.ret.mean():.4f}, Sharpe all {sa['sharpe']:.2f}", flush=True)
            # (a) veto
            keep = pp >= bb; k, v = t[keep], t[~keep]; rk = port_w(t, keep.astype(float)); sk = stats(rk)
            perm = np.array([rng.choice(t.ret.values, len(k), replace=False).mean() for _ in range(2000)]); b5, pb = nd.wk_diff(k, v)
            out.append(dict(rule=rname, model=mname, use="veto", n=n, mean_w=keep.mean(), mean_ret=k.ret.mean(), mean_all=t.ret.mean(), sharpe=sk["sharpe"], sharpe_all=sa["sharpe"], ann=sk["ann"], dd=sk["maxdd"],
                            p_ctrl=(perm >= k.ret.mean()).mean(), boot5=b5, p_boot=pb, dsr18=weekly_dsr(rk, 18)))
            # (b) size
            for sname, w in (("prop", np.clip(pp / bb, 0, 2)), ("steep", np.clip(1 + 5 * (pp - bb), 0, 2))):
                rw = port_w(t, w); sw = stats(rw); obs = (w * t.ret.values).sum() / n
                perm = np.array([(rng.permutation(w) * t.ret.values).sum() / n for _ in range(2000)])
                out.append(dict(rule=rname, model=mname, use=sname, n=n, mean_w=w.mean(), mean_ret=(w * t.ret.values).sum() / w.sum(), mean_all=t.ret.mean(), sharpe=sw["sharpe"], sharpe_all=sa["sharpe"],
                                ann=sw["ann"], dd=sw["maxdd"], p_ctrl=(perm >= obs).mean(), ann_all_scaled=sa["ann"] if False else stats(ra * w.mean())["ann"], dd_all_scaled=stats(ra * w.mean())["maxdd"],
                                corr_p_ret=float(np.corrcoef(pp, t.ret.values)[0, 1]), dsr18=weekly_dsr(rw, 18)))
            out[-3]["corr_p_ret"] = float(np.corrcoef(pp, t.ret.values)[0, 1])
    r = pd.DataFrame(out); print(r.round(3).to_string(index=False)); r.to_csv("results/newdata_meta.csv", index=False)


if __name__ == "__main__":
    main()
