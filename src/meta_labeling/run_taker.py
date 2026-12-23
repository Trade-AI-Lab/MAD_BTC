"""Does the aggressive (taker) buy volume add information to the model sizing of the frozen breakout on the 50 perpetuals? Offline test, no frozen file is touched.
Data: taker-buy base volume of every 4h bar (Binance perpetual klines, data/perp4h_taker, fetch_taker.py). Three features written down before the run, all known at the close of the bar before entry (as the 11 features of the frozen model):
  tbz1  : taker-buy share of the volume of the signal bar, z-score against the 100 previous bars of the coin
  tbz6  : mean share over the last 6 bars, z-score against the 100 previous values
  flow12: net taker flow sum(2*taker_buy - volume) / sum(volume) over the last 12 bars (the window of the breakout), z-score against the 100 previous values
Model: the frozen logistic (StandardScaler + LogisticRegression C=0.1) on the 11 features, against the same model on 11 + 3, walk-forward by calendar year as run_newdata_meta.py. Weights w = clip(p/b, 0, 2), and the product with the volatility factor (run_volsize.py).
Controls: (1) 100 draws of 3 random normal features in place of the taker features (distribution of the change of gain by chance), (2) the taker features lagged one more bar, (3) one-variable rank correlation of each feature with the trade return, by year.
Usage: python run_taker.py -> results/taker.json, results/taker_years.csv
"""
import sys, os, json
D0 = os.path.dirname(os.path.abspath(__file__)); ROOT0 = D0[: D0.find("MAD_BTC") + len("MAD_BTC")]
sys.argv = [sys.argv[0], f"{ROOT0}/data/perp4h"]
from run_volsize import *
from scipy.stats import spearmanr
TF = ["tbz1", "tbz6", "flow12"]; Q = 1e5


def taker_series(a):
    d = df_of(a); k = pd.read_pickle(f"{ROOT}/data/perp4h_taker/taker-{a[2:]}-4h.pkl").set_index("timestamp_open")
    tb = k["taker_buy"].reindex(d["timestamp_open"].values).values; v = k["volume"].reindex(d["timestamp_open"].values).values
    sh = pd.Series(tb / np.where(v > 0, v, np.nan)); net = pd.Series(2 * tb - v); vv = pd.Series(v)
    z = lambda x: (x - x.shift(1).rolling(100, min_periods=30).mean()) / x.shift(1).rolling(100, min_periods=30).std()
    return pd.DataFrame({"tbz1": z(sh), "tbz6": z(sh.rolling(6).mean()), "flow12": z(net.rolling(12).sum() / vv.rolling(12).sum())})


def add_taker(ev, lag=0):
    out = pd.DataFrame(np.nan, index=ev.index, columns=[f"{c}" for c in TF])
    for a, g in ev.groupby("asset"):
        S = taker_series(a); idx = g.i_in.values - 1 - lag
        for c in TF: out.loc[g.index, c] = S[c].values[idx]
    return out


def walk_cols(ev, cols, first="2021-01-01"):
    p = pd.Series(np.nan, index=ev.index); base = pd.Series(np.nan, index=ev.index); edges = list(pd.date_range(first, "2026-12-31", freq="YS")) + [pd.Timestamp("2027-01-01")]
    for t0, t1 in zip(edges[:-1], edges[1:]):
        tr = ev[ev["t_out"] + EMBARGO < t0.to_datetime64()]; te = ev[(ev["t_in"] >= t0.to_datetime64()) & (ev["t_in"] < t1.to_datetime64())]
        if len(tr) < 100 or len(te) == 0 or (tr.ret > 0).nunique() < 2: continue
        y = (tr.ret > 0).astype(int).values; p[te.index] = models()["logit"](0).fit(tr[cols].values, y).predict_proba(te[cols].values)[:, 1]; base[te.index] = y.mean()
    return p, base


def wk(w, ret, t, B=3000):
    g = pd.DataFrame({"d": (w - w.mean()) * ret, "w": t.t_in.dt.to_period("W").astype(str).values}).groupby("w").d.agg(["sum", "count"]); idx = np.arange(len(g))
    return np.array([g["sum"].values[s].sum() / g["count"].values[s].sum() for s in (rng.choice(idx, len(idx)) for _ in range(B))])


def main():
    ev = build_events(True); ev["sigma"] = [sigma_at(a, i) for a, i in zip(ev.asset, ev.i_in)]
    T0 = add_taker(ev, 0); T1 = add_taker(ev, 1); miss = float(T0.isna().any(axis=1).mean()); print("events with a missing taker feature:", round(miss, 4))
    for c in TF: ev[c] = T0[c].fillna(0).values; ev[c + "_l1"] = T1[c].fillna(0).values
    p0, b0 = walk_p(ev, "logit"); mk = p0.notna(); t = ev[mk].copy().reset_index(drop=True); n = len(t); ret = t.ret.values
    F = {"base": TAB, "taker": TAB + TF, "taker_lag1": TAB + [c + "_l1" for c in TF], "taker_only_extra": TF}
    P = {}
    for k, cols in F.items(): p, b = walk_cols(ev, cols); P[k] = (p[mk].values, b[mk].values)
    wv = vol_weights(ev, t); W = {}
    for k in ("base", "taker", "taker_lag1"):
        wm = np.clip(P[k][0] / P[k][1], 0, 2); W["model_" + k] = wm / wm.mean(); W["both_" + k] = wm * wv / (wm * wv).mean()
    W["equal"] = np.ones(n)
    ex = pd.read_csv(f"{R}/exec_cost_trades.csv", parse_dates=["t_in"]).drop_duplicates(["asset", "i_in"]).set_index(["asset", "i_in"]); e = ex.reindex(list(zip(t.asset, t.i_in))).reset_index(drop=True)
    sp_in, sp_out = e.in_spread.fillna(e.in_spread.median()).values / 2, e.out_spread.fillna(e.out_spread.median()).values / 2
    la_in, la_out = np.maximum(e.in_lat5.fillna(e.in_lat5.median()).values, -0.01), np.maximum(e.out_lat5.fillna(e.out_lat5.median()).values, -0.01)
    sd, adv = e.sigma_day.fillna(e.sigma_day.median()).values, e.adv.fillna(e.adv.median()).values
    out = dict(n=n, events_missing_taker=miss, rows={}); gb = {}
    for k, w in W.items():
        r0 = stats(port_w(t, w)); gain = ((w - w.mean()) * ret).sum() / n; row = dict(sharpe=r0["sharpe"], ann=r0["ann"], gain_per_trade=float(gain))
        if k != "equal":
            bs = wk(w, ret, t); row["boot5"] = float(np.percentile(bs, 5)); row["p_week"] = float((bs <= 0).mean()); row["p_shuffle"] = shuffle_p(w, ret, 1500)
            pk = k.split("_", 1)[1]; row["ic_p_ret"] = float(spearmanr(P[pk][0], ret)[0])
        for y_ in (0.5, 1.0):
            imp = y_ * sd * np.sqrt(Q * w / adv); cin = w * (sp_in + la_in) + w * imp; cout = w * (sp_out + la_out) + w * imp; row[f"sharpe_cost_Y{y_}"] = stats(port_x(t, w, cin, cout))["sharpe"]
        out["rows"][k] = row; print(k, {a: round(float(b), 3) for a, b in row.items()}, flush=True)
    # paired difference of gain: taker versus base
    tt = t.t_in.dt.to_period("W").astype(str).values
    for a, b_ in (("model_taker", "model_base"), ("both_taker", "both_base"), ("model_taker_lag1", "model_base"), ("both_taker_lag1", "both_base")):
        d = (W[a] - W[a].mean()) * ret - (W[b_] - W[b_].mean()) * ret; g = pd.DataFrame({"d": d, "w": tt}).groupby("w").d.agg(["sum", "count"]); idx = np.arange(len(g))
        bs = np.array([g["sum"].values[s].sum() / g["count"].values[s].sum() for s in (rng.choice(idx, len(idx)) for _ in range(3000))])
        out["rows"][a].update(dgain_vs_base=float(d.sum() / n), dgain_boot5=float(np.percentile(bs, 5)), dgain_p_week=float((bs <= 0).mean()))
    # random-feature control: 3 random normal features in place of the taker ones
    rg = np.random.default_rng(99); dm, db, ic_r = [], [], []; gm0 = out["rows"]["model_base"]["gain_per_trade"]; gb0 = out["rows"]["both_base"]["gain_per_trade"]
    for s in range(100):
        e2 = ev.copy(); R3 = rg.normal(size=(len(ev), 3)); cols = ["rnd0", "rnd1", "rnd2"]; e2[cols] = R3; p, b = walk_cols(e2, TAB + cols); wm = np.clip(p[mk].values / b[mk].values, 0, 2)
        w1 = wm / wm.mean(); w2 = wm * wv / (wm * wv).mean(); dm.append(((w1 - w1.mean()) * ret).sum() / n - gm0); db.append(((w2 - w2.mean()) * ret).sum() / n - gb0); ic_r.append(spearmanr(p[mk].values, ret)[0])
    out["random_control"] = dict(model_dgain_mean=float(np.mean(dm)), model_dgain_sd=float(np.std(dm)), model_dgain_p95=float(np.percentile(dm, 95)), both_dgain_mean=float(np.mean(db)), both_dgain_sd=float(np.std(db)), both_dgain_p95=float(np.percentile(db, 95)),
                                 p_model=float((np.array(dm) >= out["rows"]["model_taker"]["dgain_vs_base"]).mean()), p_both=float((np.array(db) >= out["rows"]["both_taker"]["dgain_vs_base"]).mean()), ic_mean=float(np.mean(ic_r)))
    print("random control", out["random_control"])
    # one-variable rank correlations with the trade return, by year
    uni = {}; yr = t.t_in.dt.year.values
    for c in TF:
        x = t[c].values; uni[c] = dict(rho=float(spearmanr(x, ret)[0]), by_year={int(y): float(spearmanr(x[yr == y], ret[yr == y])[0]) for y in np.unique(yr)}, mean_ret_terciles=[float(ret[pd.qcut(x, 3, labels=False, duplicates="drop") == q].mean()) for q in range(3)])
    out["univariate"] = uni; print(json.dumps(uni, default=float))
    # coefficients of the 14-feature logistic trained on all trades closed before 2026 (descriptive)
    tr = ev[ev.t_out + EMBARGO < pd.Timestamp("2026-01-01").to_datetime64()]; m = models()["logit"](0).fit(tr[TAB + TF].values, (tr.ret > 0).astype(int).values); out["coef_taker"] = {c: float(v) for c, v in zip(TAB + TF, m[-1].coef_[0])}
    yrs = []
    for y, g in t.assign(**{f"w_{k}": w for k, w in W.items()}).groupby(t.t_in.dt.year):
        row = dict(year=int(y), n=len(g))
        for k in ("model_base", "model_taker", "both_base", "both_taker"): w = g[f"w_{k}"].values; row[f"gain_{k}"] = float(((w - w.mean()) * g.ret.values).sum() / len(g))
        yrs.append(row)
    pd.DataFrame(yrs).to_csv(f"{R}/taker_years.csv", index=False); print(pd.DataFrame(yrs).round(4).to_string(index=False)); json.dump(out, open(f"{R}/taker.json", "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
