"""
Is the model's position size (frozen_size.py, logistic p / base) anything more than a volatility weighting? Control on the frozen breakout of the 50 perpetuals (same trades as run_newdata_meta.py).
Weights, all normalised to mean 1 over the test trades so that exposure and costs are comparable:
  equal : 1
  vol   : clip(m / sigma, 0, 2), sigma = std of the 100 previous 4h log returns of the coin (known at entry), m = median sigma of the training trades of the block (no model, no outcome)
  model : clip(p / base, 0, 2), logistic walk-forward p (yearly refit, as run_newdata_meta.py; the frozen rule)
  both  : model * vol  (clipped at 2 before normalising)
Tests: Sharpe at 4 h (equal-weight portfolio of 50 coins, 2022-2026), gain per trade d = sum((w - mean w) * ret) / n with week-block bootstrap and weight-shuffle p, and the gain of the model weights
*within* terciles of sigma (d_within = sum((w - mean of w in the sigma tercile) * ret) / n), which removes any dependence of the model weight on volatility.
Cost scenario for a capital of $5 million (trade notional $100 000 at weight 1): extra cost per side = w * (half Corwin-Schultz spread + 5-minute VWAP latency, measured, results/exec_cost_trades.csv)
+ w^1.5 * Y * sigma_day * sqrt(100000 / ADV) (modelled impact, Y = 0.5 and 1), on top of the 0.1 %/side.
Usage: python run_volsize.py   -> results/volsize.json, results/volsize_years.csv
"""
import sys, os, json
D0 = os.path.dirname(os.path.abspath(__file__)); ROOT0 = D0[: D0.find("MAD_BTC") + len("MAD_BTC")]
sys.argv = [sys.argv[0], f"{ROOT0}/data/perp4h"]
from run_newdata_meta import *
from run_newdata_meta_checks import wk_gain
R = f"{ROOT}/src/meta_labeling/results"; Q = 1e5


def sigma_at(a, i):
    c = np.log(df_of(a)["close"].values); r = np.diff(c[max(0, i - 101):i]); return r.std() if len(r) > 20 else np.nan


def vol_weights(ev, t):
    """per test block (calendar year): m = median sigma of earlier closed trades; w = clip(m / sigma, 0, 2)."""
    w = pd.Series(np.nan, index=t.index)
    for y in sorted(t.t_in.dt.year.unique()):
        t0 = pd.Timestamp(f"{y}-01-01"); tr = ev[ev["t_out"] + EMBARGO < t0.to_datetime64()]; te = t.index[t.t_in.dt.year == y]
        w[te] = np.clip(tr.sigma.median() / t.loc[te, "sigma"], 0, 2)
    return w.values


def curve_x(a, sel, w, cin, cout):
    d = df_of(a); o = d["open"].values; r = np.zeros(len(d))
    for i, j, wi, ci, co in zip(sel["i_in"].values, sel["i_out"].values, w, cin, cout):
        r[i:j] = wi * (o[i + 1:j + 1] / o[i:j] - 1); r[i] -= wi * FEE + ci; r[j - 1] -= wi * FEE + co
    return pd.Series(r, index=pd.to_datetime(d["open_date"].values))


def port_x(t, w, cin, cout):
    s = pd.concat([curve_x(a, t[t.asset == a], w[(t.asset == a).values], cin[(t.asset == a).values], cout[(t.asset == a).values]) for a in nd.A], axis=1).mean(axis=1)
    return s[s.index >= SINCE]


def shuffle_p(w, ret, B=3000):
    obs = ((w - w.mean()) * ret).sum(); perm = np.array([((rng.permutation(w) - w.mean()) * ret).sum() for _ in range(B)]); return float((perm >= obs).mean())


def main():
    ev = build_events(True); ev["sigma"] = [sigma_at(a, i) for a, i in zip(ev.asset, ev.i_in)]
    p, base = walk_p(ev, "logit"); m = p.notna(); t = ev[m].copy().reset_index(drop=True); pp, bb = p[m].values, base[m].values; n = len(t)
    ex = pd.read_csv(f"{R}/exec_cost_trades.csv", parse_dates=["t_in"]).drop_duplicates(["asset", "i_in"]).set_index(["asset", "i_in"])
    e = ex.reindex(list(zip(t.asset, t.i_in))).reset_index(drop=True)
    sp_in, sp_out = e.in_spread.fillna(e.in_spread.median()).values / 2, e.out_spread.fillna(e.out_spread.median()).values / 2
    la_in, la_out = np.maximum(e.in_lat5.fillna(e.in_lat5.median()).values, -0.01), np.maximum(e.out_lat5.fillna(e.out_lat5.median()).values, -0.01)
    sd, adv = e.sigma_day.fillna(e.sigma_day.median()).values, e.adv.fillna(e.adv.median()).values
    wm = np.clip(pp / bb, 0, 2); wv = vol_weights(ev, t); both = wm * wv
    W = {"equal": np.ones(n), "vol": wv / wv.mean(), "model": wm / wm.mean(), "both": both / both.mean()}
    ret = t.ret.values; tert = pd.qcut(t.sigma, 3, labels=False).values; out = dict(n=n, corr_model_vol=float(np.corrcoef(wm, wv)[0, 1]), corr_p_sigma=float(np.corrcoef(pp, t.sigma)[0, 1]),
                                                                                  corr_sigma_ret=float(np.corrcoef(t.sigma, ret)[0, 1]), mean_ret_by_sigma_tercile=[float(ret[tert == k].mean()) for k in range(3)], rows={})
    z = np.zeros(n)
    for k, w in W.items():
        r0 = stats(port_w(t, w)); gain = ((w - w.mean()) * ret).sum() / n; b5, pw = wk_gain(t, w) if k != "equal" else (np.nan, np.nan)
        row = dict(mean_w_raw=float(1.0), sharpe=r0["sharpe"], ann=r0["ann"], dd=r0["maxdd"], gain_per_trade=float(gain), boot5=b5, p_week=pw, p_shuffle=shuffle_p(w, ret) if k != "equal" else np.nan, mean_ret_w=float((w * ret).sum() / w.sum()))
        for y in (0.5, 1.0):
            imp = y * sd * np.sqrt(Q * w / adv)  # w^1.5 in total after multiplying by w below
            cin = w * (sp_in + la_in) + w * imp; cout = w * (sp_out + la_out) + w * imp
            rc = stats(port_x(t, w, cin, cout)); row[f"sharpe_cost_Y{y}"] = rc["sharpe"]; row[f"ann_cost_Y{y}"] = rc["ann"]
        out["rows"][k] = row; print(k, {a: round(float(b), 3) for a, b in row.items()}, flush=True)
    # model gain within sigma terciles (removes volatility dependence of the model weight)
    wmn = W["model"]; adj = wmn - pd.Series(wmn).groupby(tert).transform("mean").values; dwithin = (adj * ret).sum() / n
    grp = t.assign(adj=adj); wk = grp.t_in.dt.to_period("W").astype(str).values; g = pd.DataFrame({"d": adj * ret, "w": wk}).groupby("w").d.agg(["sum", "count"]); idx = np.arange(len(g))
    bs = np.array([g["sum"].values[s].sum() / g["count"].values[s].sum() for s in (rng.choice(idx, len(idx)) for _ in range(3000))])
    perm = np.array([((pd.Series(rng.permutation(wmn)).groupby(tert).transform(lambda x: x - x.mean()).values) * ret).sum() / n for _ in range(1500)])
    out["model_within_sigma_terciles"] = dict(gain_per_trade=float(dwithin), boot5=float(np.percentile(bs, 5)), p_week=float((bs <= 0).mean()), p_shuffle_within=float((perm >= dwithin * n / n).mean()))
    print("model within sigma terciles", out["model_within_sigma_terciles"])
    # model gain on top of vol weights: both vs vol, by year
    yrs = []
    for y, g in t.assign(**{f"w_{k}": w for k, w in W.items()}).groupby(t.t_in.dt.year):
        rr = g.ret.values; row = dict(year=int(y), n=len(g), mean_all=float(rr.mean()))
        for k in ("vol", "model", "both"): w = g[f"w_{k}"].values; row[f"gain_{k}"] = float(((w - w.mean()) * rr).sum() / len(g))
        yrs.append(row)
    pd.DataFrame(yrs).to_csv(f"{R}/volsize_years.csv", index=False); print(pd.DataFrame(yrs).round(4).to_string(index=False))
    json.dump(out, open(f"{R}/volsize.json", "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
