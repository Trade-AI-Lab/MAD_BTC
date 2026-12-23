"""
Model veto on breakout events detected on 1-HOUR bars (more events than the 4h version). Same protocol as run_breakout_meta.py.
Rules are the 4h rules re-expressed in clock time: A = k48/H96 (= k12/H24 at 4h), B = k24/H48 (faster, more events); windows scaled x4 (sigma 400, volume 200); no volume filter.
Data: local 1h files, which end 2026-02-27 (ADA and DOT end 2024-05-27), so the walk-forward covers 2021 to Feb 2026. Sequence input = 24 block returns of 4 bars.
Trials for DSR: 2 rules x 3 models = 6. Controls: unfiltered events, random veto (2000 draws), seed check (4 seed sets) for the neural net.
"""
import core
core.TF = "1h"; core.BPY = 24 * 365; core._dfs.clear()
import run_breakout_meta as m
from run_breakout_meta import *

SIG_W, VOL_W, SPIKE = 400, 200, 1.5


def events_1h(a, k, H):
    d = df_of(a); c = np.log(d["close"].values); n = len(d); r1 = pd.Series(np.diff(c, prepend=np.nan)); sig = r1.rolling(SIG_W).std()
    zb = np.full(n, np.nan); zb[k:] = (c[k:] - c[:-k]) / (sig.values[k:] * np.sqrt(k))
    z1 = np.r_[np.nan, zb[:-1]]; z2 = np.r_[np.nan, np.nan, zb[:-2]]
    s = (z1 > 2.0) & ~(z2 > 2.0); o = d["open"].values; out = []; busy = -1
    for t in np.flatnonzero(s):
        if t <= busy or t + H >= n: continue
        out.append((t, t + H, (o[t + H] / o[t]) * (1 - FEE) ** 2 - 1)); busy = t + H
    ev = pd.DataFrame(out, columns=["i_in", "i_out", "ret"])
    f = features(d, pd.Series(np.nan, index=d.index)); f["zb"] = pd.Series(zb, index=d.index).shift(1); f["zb2"] = pd.Series(zb, index=d.index).shift(2)
    r4 = (r1 / sig.shift(1))  # sigma of 1-bar return; 4-bar block return / (sigma*2)
    blk = pd.Series(c, index=d.index).diff(4) / (sig.shift(1) * 2)
    seq = pd.concat({f"s{i}": blk.shift(1 + 4 * i) for i in range(SEQ)}, axis=1)
    X = pd.concat([f[TAB], seq], axis=1).iloc[ev["i_in"].values].reset_index(drop=True)
    ev["asset"] = a; ev["t_in"] = d["open_date"].values[ev["i_in"].values]; ev["t_out"] = d["open_date"].values[ev["i_out"].values]
    return pd.concat([ev, X], axis=1)


def build_1h(k, H):
    return pd.concat([events_1h(a, k, H) for a in ASSETS]).sort_values("t_in").reset_index(drop=True).dropna()


if __name__ == "__main__":
    lo = pd.Timestamp("2021-01-01"); out = []
    cv = lambda e: pd.concat([curve(a, e[e.asset == a]).ret for a in ASSETS], axis=1).mean(axis=1).pipe(lambda r: r[pd.to_datetime(r.index) >= lo])
    orig = m.models
    for rname, (k, H) in (("A k48 H96", (48, 96)), ("B k24 H48", (24, 48))):
        ev = build_1h(k, H); print(rname, "events:", len(ev), "since 2021:", int((pd.to_datetime(ev.t_in) >= lo).sum()))
        for mname in ("logit", "gboost", "mlp"):
            res = {}
            for base in ((0, 5, 10, 20) if mname == "mlp" else (0,)):
                m.models = lambda b=base: {**orig(), "mlp": (lambda s, b=b: orig()["mlp"](s + b))}
                keep, tested = walk(ev, mname); t = ev[tested]; kk = t[keep[tested]]; res[base] = (t, kk)
            t, kk = res[0]
            perm = np.array([rng.choice(t.ret.values, len(kk), replace=False).mean() for _ in range(2000)])
            ra, rk = cv(t), cv(kk)
            row = dict(rule=rname, model=mname, n_all=len(t), n_kept=len(kk), mean_all=t.ret.mean(), mean_kept=kk.ret.mean(), win_all=(t.ret > 0).mean(), win_kept=(kk.ret > 0).mean(),
                       p_random=(perm >= kk.ret.mean()).mean(), sharpe_all=stats(ra)["sharpe"], sharpe_kept=stats(rk)["sharpe"], dd_all=stats(ra)["maxdd"], dd_kept=stats(rk)["maxdd"], dsr6_kept=weekly_dsr(rk, 6),
                       dsr6_all=weekly_dsr(ra, 6))
            if mname == "mlp":
                row["seed_means"] = "/".join(f"{res[b][1].ret.mean():.4f}" for b in res); row["seed_sharpes"] = "/".join(f"{stats(cv(res[b][1]))['sharpe']:.2f}" for b in res)
                row["seed_kept"] = "/".join(str(len(res[b][1])) for b in res)
            out.append(row)
    m.models = orig
    r = pd.DataFrame(out); pd.set_option("display.width", 300); pd.set_option("display.max_columns", 30); print(r.round(3).to_string(index=False)); r.to_csv(f"{ROOT}/src/meta_labeling/results/breakout_meta_1h.csv", index=False)
