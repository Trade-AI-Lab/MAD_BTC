"""Do the funding rate and the open interest add information to the model sizing of the frozen breakout on the 50 perpetuals? Offline test, no frozen file is touched.
Data: funding settlements (quant_crypto/data/perp_universe, exported by export_perp_funding.py, extended to today by fetch_oi_funding.py) and open interest (data.binance.vision daily 'metrics' archives, 5-minute, reduced to 4h bins, from 2021).
Six features written down before the run, all known at the entry open (the last funding settlement strictly before the entry; open interest of the 4h bin that closed at the entry):
  fund_last : last settlement rate, converted to a daily rate, z-score against the 100 previous settlements of the coin
  fund_3d   : mean daily rate over the last 3 days, (mean - mean of the 100 previous settlements) / std of the 100 previous settlements
  fund_lvl  : mean daily rate over the last 3 days in percent, clipped at +-0.3
  oi_chg6   : log change of the open interest (contracts) over 6 bars (24 h), z-score against the 100 previous values
  oi_chgbo  : log change over the 12 bars of the breakout window, z-score against the 100 previous values
  oi_rel    : log open interest minus its mean over the 100 previous bars, divided by the std of the log over the same bars
A missing value (no archive, or less than 60 bars of history) is set to 0 (the mean) and counted. Model: the frozen logistic on 11 features against 11 + funding (3), + open interest (3), + both (6), walk-forward by calendar year as run_taker.py.
Controls: the open-interest features lagged one more bar; 100 draws of 3 and of 6 random normal features; one-variable rank correlations with the trade return, by year; gains on the trades that have open-interest data.
Usage: python run_oi_funding.py -> results/oi_funding.json, results/oi_funding_years.csv
"""
import sys, os, json
D0 = os.path.dirname(os.path.abspath(__file__)); ROOT0 = D0[: D0.find("MAD_BTC") + len("MAD_BTC")]
sys.argv = [sys.argv[0], f"{ROOT0}/data/perp4h"]
from run_taker import *
FF = ["fund_last", "fund_3d", "fund_lvl"]; OF = ["oi_chg6", "oi_chgbo", "oi_rel"]


def zroll(x, w=100, mp=60):
    m = x.shift(1).rolling(w, min_periods=mp).mean(); s = x.shift(1).rolling(w, min_periods=mp).std(); return (x - m) / s


def fund_feats(a, ts, lag_h=0):
    f = pd.read_pickle(f"{ROOT}/data/perp4h/fund-{a[2:]}.pkl").sort_values("t").reset_index(drop=True)
    h = f.t.diff().dt.total_seconds().div(3600).fillna(8).clip(lower=1); f["day"] = f.rate * 24 / h
    mu, sd = f.day.shift(1).rolling(100, min_periods=30).mean(), f.day.shift(1).rolling(100, min_periods=30).std()
    f["zlast"] = (f.day - mu) / sd; tt = f.t.values; out = np.full((len(ts), 3), np.nan)
    for j, T in enumerate(ts - np.timedelta64(lag_h, "h")):
        k = np.searchsorted(tt, T, side="left") - 1  # last settlement strictly before T
        if k < 30: continue
        m3 = f.day.values[: k + 1][tt[: k + 1] > T - np.timedelta64(3, "D")].mean(); out[j] = (f.zlast.values[k], (m3 - mu.values[k]) / sd.values[k] if sd.values[k] > 0 else np.nan, np.clip(m3 * 100, -0.3, 0.3))
    return out


def oi_feats(a, d_open, lag):
    f = f"{ROOT}/data/perp4h_oi/oi-{a[2:]}.pkl"
    if not os.path.exists(f): return None
    st = pd.read_pickle(f)["df"]
    if not len(st): return None
    s = pd.Series(np.log(st.oi.values), index=pd.to_datetime(st.t.values)).reindex(pd.to_datetime(d_open)); s.index = range(len(s))
    c6, c12 = s - s.shift(6), s - s.shift(12); lm, ls = s.shift(1).rolling(100, min_periods=60).mean(), s.shift(1).rolling(100, min_periods=60).std()
    return pd.DataFrame({"oi_chg6": zroll(c6), "oi_chgbo": zroll(c12), "oi_rel": (s - lm) / ls})


def add_feats(ev, lag=0):
    out = pd.DataFrame(np.nan, index=ev.index, columns=FF + OF)
    for a, g in ev.groupby("asset"):
        d = df_of(a); ts = d["open_date"].values; idx = g.i_in.values
        fa = fund_feats(a, ts[idx], 4 * lag); out.loc[g.index, FF] = fa
        S = oi_feats(a, ts, lag)
        if S is not None:
            for c in OF: out.loc[g.index, c] = S[c].values[idx - 1 - lag]
    return out


def main():
    ev = build_events(True); ev["sigma"] = [sigma_at(a, i) for a, i in zip(ev.asset, ev.i_in)]
    T0 = add_feats(ev, 0); T1 = add_feats(ev, 1); miss = {c: float(T0[c].isna().mean()) for c in FF + OF}; print("missing share", {k: round(v, 3) for k, v in miss.items()}, flush=True)
    for c in FF + OF: ev[c] = T0[c].fillna(0).values; ev[c + "_l1"] = T1[c].fillna(0).values
    for c in FF[:2] + OF:
        for s_ in ("", "_l1"): ev[c + s_] = ev[c + s_].clip(-5, 5)  # z-scores cut at +-5 (heavy tails seen in the first run)
    ev["has_oi"] = T0[OF].notna().all(axis=1).values
    pf, bf = walk_cols(ev, TAB); el = ev.has_oi.values; pf, bf = pf[el].reset_index(drop=True), bf[el].reset_index(drop=True)  # frozen model, trained on all events (reference)
    ev = ev[el].reset_index(drop=True); out_n_all = int(len(el)); print("events with open interest:", len(ev), "of", out_n_all, flush=True)  # every variant is trained and tested on events that have open interest
    p0, b0 = walk_cols(ev, TAB); mk = p0.notna(); t = ev[mk].copy().reset_index(drop=True); n = len(t); ret = t.ret.values; hasoi = t.has_oi.values
    L1 = lambda cs: [c + "_l1" for c in cs]
    F = {"base": TAB, "fund": TAB + FF, "oi": TAB + OF, "both": TAB + FF + OF, "both_lag1": TAB + L1(FF) + L1(OF)}
    P = {k: walk_cols(ev, cols) for k, cols in F.items()}; P["basefull"] = (pf, bf); F["basefull"] = TAB; wv = vol_weights(ev, t); W = {}
    for k in F:
        p, b = P[k]; wm = np.clip(p[mk].values / b[mk].values, 0, 2); W["model_" + k] = wm / wm.mean(); W["both_" + k] = wm * wv / (wm * wv).mean()
    ex = pd.read_csv(f"{R}/exec_cost_trades.csv", parse_dates=["t_in"]).drop_duplicates(["asset", "i_in"]).set_index(["asset", "i_in"]); e = ex.reindex(list(zip(t.asset, t.i_in))).reset_index(drop=True)
    sp_in, sp_out = e.in_spread.fillna(e.in_spread.median()).values / 2, e.out_spread.fillna(e.out_spread.median()).values / 2
    la_in, la_out = np.maximum(e.in_lat5.fillna(e.in_lat5.median()).values, -0.01), np.maximum(e.out_lat5.fillna(e.out_lat5.median()).values, -0.01)
    sd, adv = e.sigma_day.fillna(e.sigma_day.median()).values, e.adv.fillna(e.adv.median()).values
    out = dict(n=n, n_events_all=out_n_all, n_events_oi=int(len(ev)), missing=miss, rows={}); tt = t.t_in.dt.to_period("W").astype(str).values
    gf = lambda w, m=slice(None): float(((w - w.mean()) * ret)[m].sum() / len(ret[m]))
    for k, w in W.items():
        r0 = stats(port_w(t, w)); bs = wk(w, ret, t); pk = k.split("_", 1)[1]
        row = dict(sharpe=r0["sharpe"], ann=r0["ann"], gain_per_trade=gf(w), gain_oi_trades=gf(w, hasoi), boot5=float(np.percentile(bs, 5)), p_week=float((bs <= 0).mean()), ic_p_ret=float(spearmanr(P[pk][0][mk].values, ret)[0]))
        for y_ in (0.5, 1.0):
            imp = y_ * sd * np.sqrt(Q * w / adv); cin = w * (sp_in + la_in) + w * imp; cout = w * (sp_out + la_out) + w * imp; row[f"sharpe_cost_Y{y_}"] = stats(port_x(t, w, cin, cout))["sharpe"]
        out["rows"][k] = row
    for kind in ("model", "both"):
        b_ = W[f"{kind}_base"]
        for pk in ("fund", "oi", "both", "both_lag1", "basefull"):
            a = W[f"{kind}_{pk}"]; d = (a - a.mean()) * ret - (b_ - b_.mean()) * ret; g = pd.DataFrame({"d": d, "w": tt}).groupby("w").d.agg(["sum", "count"]); idx = np.arange(len(g))
            bs = np.array([g["sum"].values[s].sum() / g["count"].values[s].sum() for s in (rng.choice(idx, len(idx)) for _ in range(3000))])
            out["rows"][f"{kind}_{pk}"].update(dgain_vs_base=float(d.sum() / n), dgain_oi_trades=float(d[hasoi].sum() / hasoi.sum()), dgain_boot5=float(np.percentile(bs, 5)), dgain_p_week=float((bs <= 0).mean()))
    for k, r in out["rows"].items(): print(k, {a: round(float(b), 4) for a, b in r.items()}, flush=True)
    # random controls
    rg = np.random.default_rng(77); rc = {}
    for nm, nf in (("r3", 3), ("r6", 6)):
        dm, db = [], []
        for s in range(100):
            e2 = ev.copy(); cols = [f"rnd{j}" for j in range(nf)]; e2[cols] = rg.normal(size=(len(ev), nf)); p, b = walk_cols(e2, TAB + cols); wm = np.clip(p[mk].values / b[mk].values, 0, 2)
            w1 = wm / wm.mean(); w2 = wm * wv / (wm * wv).mean(); dm.append(gf(w1) - out["rows"]["model_base"]["gain_per_trade"]); db.append(gf(w2) - out["rows"]["both_base"]["gain_per_trade"])
        rc[nm] = dict(model_mean=float(np.mean(dm)), model_sd=float(np.std(dm)), both_mean=float(np.mean(db)), both_sd=float(np.std(db)), dm=dm, db=db)
    pv = lambda dd, x: float((np.array(dd) >= x).mean())
    out["random"] = {k: {a: b for a, b in v.items() if a not in ("dm", "db")} for k, v in rc.items()}
    out["random"]["p_model_fund"] = pv(rc["r3"]["dm"], out["rows"]["model_fund"]["dgain_vs_base"]); out["random"]["p_model_oi"] = pv(rc["r3"]["dm"], out["rows"]["model_oi"]["dgain_vs_base"]); out["random"]["p_model_both"] = pv(rc["r6"]["dm"], out["rows"]["model_both"]["dgain_vs_base"])
    out["random"]["p_both_fund"] = pv(rc["r3"]["db"], out["rows"]["both_fund"]["dgain_vs_base"]); out["random"]["p_both_oi"] = pv(rc["r3"]["db"], out["rows"]["both_oi"]["dgain_vs_base"]); out["random"]["p_both_both"] = pv(rc["r6"]["db"], out["rows"]["both_both"]["dgain_vs_base"])
    print("random", out["random"], flush=True)
    uni = {}; yr = t.t_in.dt.year.values
    for c in FF + OF:
        x = t[c].values; m = (x != 0)
        uni[c] = dict(rho=float(spearmanr(x[m], ret[m])[0]), n=int(m.sum()), by_year={int(y): float(spearmanr(x[m & (yr == y)], ret[m & (yr == y)])[0]) for y in np.unique(yr) if (m & (yr == y)).sum() > 30}, mean_ret_terciles=[float(ret[m][pd.qcut(x[m], 3, labels=False, duplicates="drop") == q].mean()) for q in range(3)])
    rk = lambda v: pd.Series(v).rank().values; pb = rk(P["base"][0][mk].values); rr = rk(ret)
    def resid(y, x): c = np.polyfit(x, y, 1); return y - np.polyval(c, x)
    for c in FF + OF:
        x = rk(t[c].values); uni[c]["rho_with_model_p"] = float(spearmanr(x, pb)[0]); uni[c]["partial_rho_ret_given_p"] = float(np.corrcoef(resid(x, pb), resid(rr, pb))[0, 1])
    for c in TAB: uni.setdefault("_tab", {})[c] = float(spearmanr(t[c].values, ret)[0])
    out["univariate"] = uni; print(json.dumps(uni, default=float))
    tr = ev[ev.t_out + EMBARGO < pd.Timestamp("2026-01-01").to_datetime64()]; m = models()["logit"](0).fit(tr[TAB + FF + OF].values, (tr.ret > 0).astype(int).values); out["coef"] = {c: float(v) for c, v in zip(TAB + FF + OF, m[-1].coef_[0])}
    # diagnostic after seeing the univariate result (not part of the pre-written design): tilt of the base weights by the walk-forward tercile of oi_chg6 (low 1.5, mid 1, high 0.5; cuts from events closed before January 1st)
    til = np.ones(n); ys = t.t_in.dt.year.values
    for y in np.unique(ys):
        trn = ev[ev.t_out + EMBARGO < pd.Timestamp(f"{y}-01-01").to_datetime64()]; trn = trn[trn.has_oi]
        if len(trn) < 100: continue
        q1, q2 = np.quantile(trn.oi_chg6, [1 / 3, 2 / 3]); x = t.oi_chg6.values; m = ys == y; til[m] = np.where(x[m] <= q1, 1.5, np.where(x[m] <= q2, 1.0, 0.5))
    out["tilt"] = {}
    for kind in ("model", "both"):
        b_ = W[f"{kind}_base"]; a_ = b_ * til; a_ = a_ / a_.mean(); d = (a_ - a_.mean()) * ret - (b_ - b_.mean()) * ret; g = pd.DataFrame({"d": d, "w": tt}).groupby("w").d.agg(["sum", "count"]); idx = np.arange(len(g))
        bs = np.array([g["sum"].values[s_].sum() / g["count"].values[s_].sum() for s_ in (rng.choice(idx, len(idx)) for _ in range(3000))]); r0 = stats(port_w(t, a_)); sub = ys >= 2023
        row = dict(sharpe=r0["sharpe"], gain_per_trade=gf(a_), dgain_vs_base=float(d.sum() / n), dgain_boot5=float(np.percentile(bs, 5)), dgain_p_week=float((bs <= 0).mean()), dgain_by_year={int(y): float(d[ys == y].sum() / (ys == y).sum()) for y in np.unique(ys)})
        for y_ in (0.5, 1.0):
            imp = y_ * sd * np.sqrt(Q * a_ / adv); cin = a_ * (sp_in + la_in) + a_ * imp; cout = a_ * (sp_out + la_out) + a_ * imp; row[f"sharpe_cost_Y{y_}"] = stats(port_x(t, a_, cin, cout))["sharpe"]
        out["tilt"][kind] = row
    print("tilt", json.dumps(out["tilt"], default=float))
    yrs = []
    for y, g in t.assign(**{f"w_{k}": w for k, w in W.items()}).groupby(t.t_in.dt.year):
        row = dict(year=int(y), n=len(g))
        for k in ("model_base", "model_fund", "model_oi", "model_both"): w = g[f"w_{k}"].values; row[f"gain_{k}"] = float(((w - w.mean()) * g.ret.values).sum() / len(g))
        yrs.append(row)
    pd.DataFrame(yrs).to_csv(f"{R}/oi_funding_years.csv", index=False); print(pd.DataFrame(yrs).round(4).to_string(index=False)); json.dump(out, open(f"{R}/oi_funding.json", "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
