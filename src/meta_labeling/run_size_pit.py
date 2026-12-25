"""
Idea 10: the two FROZEN sizing rules applied unchanged to the point-in-time breakout trades, on coins never used to fit them.
  rule 1 (results/frozen_size.json):     w1 = clip(p / base_rate, 0, 2), p = logistic model fixed on 2026-12-23 (11 entry features, 1 657 trades of the 50 perpetuals)
  rule 2 (results/frozen_size_vol.json): w2 = w1 * clip(sigma_median / sigma, 0, 2) / scale_c, sigma = std of the 100 previous 4h log returns of the coin
No refit: the scaler, coefficients, base rate, sigma_median and scale_c are read from the two JSON files.
Trades: run_pit_universe.events() unchanged (frozen breakout k=12 H=24 zb>2 volume>1.5, top 50 point-in-time, 2020-02 to 2026-11; must equal results/pit_universe_trades.csv).
Features at the entry bar i_in on the point-in-time bars (data/binance/perp_pit, bars before 2026-12-01), computed as run_newdata_meta.build_events
(run_meta.features + zb, zb2) and sigma as run_volsize.sigma_at.

PRE-REGISTERED CRITERIA (written before any computation on these trades, 2026-12-25):
 Main population: NEW coins (not in data/perp4h, never used to fit anything), 1 017 trades. ALL and OLD are secondary.
 Gain per trade g = sum((w - mean w) * ret) / n. Week-block bootstrap of g (2 000 draws, weeks of the entry time) and weight shuffle
 p = share of 2 000 permutations of w with sum(perm * ret) / n >= sum(w * ret) / n. Seed 20261227.
 R1 rule 1 on NEW: 'confirmed' if g1 > 0 AND bootstrap 5th percentile > 0 AND shuffle p < 0.05; 'rejected' if g1 <= 0; 'inconclusive' otherwise.
 R2 rule 2 on NEW: same test on g2. The volatility factor 'adds' on new coins if g2 - g1 > 0 AND week-block 5th percentile of
    sum(((w2 - mean w2) - (w1 - mean w1)) * ret) / n > 0; 'not shown' otherwise.
 Missing values: trades with a missing feature or sigma are excluded from every population and counted; if more than 10 % of NEW trades
    are excluded, both verdicts are marked 'inconclusive (coverage)'.
 Reported, not criteria: the same numbers on ALL and OLD; by year; mean weight, corr(p, ret); 4h equal-weight portfolio Sharpe over eligible
    coins (as run_pit_universe.portfolio, each trade scaled by its weight) for equal, rule 1 and rule 2, full period and 2022+;
    within-week gain (w minus its week mean): if a verdict is 'confirmed' but the within-week gain <= 0, the gain may result from the time
    overlap with the training trades, not from the coins.
 Power (estimate): sd of NEW trade returns 0.353; with sd(w) 0.15-0.25, SE(g) 0.17-0.28 point: P(detect +0.37 point) 0.37-0.70, P(detect +0.70) 0.75-0.98.
 Limit: same dates as the training trades (new coins, not a new period). Nothing is frozen or changed by this study.
Usage: python run_size_pit.py  -> results/size_pit.json, results/size_pit_trades.csv, results/size_pit_years.csv
"""
import json, os
import run_pit_universe as pu
from run_pit_universe import np, pd, ROOT, FEE, BPY
from run_meta import features
from stats_common import boot_mean, sharpe
OUT = f"{ROOT}/src/meta_labeling/results"; K = 12; SEED = 20261227
M1 = json.load(open(f"{OUT}/frozen_size.json"))["model"]; MV = json.load(open(f"{OUT}/frozen_size_vol.json"))["volatility"]; TAB = M1["features"]


def feat_table(d):
    """entry features of every bar, exactly as run_newdata_meta.build_events (features at bar i use bars < i and the open of i)"""
    f = features(d, pd.Series(np.nan, index=d.index)); c = np.log(d["close"].values); r1 = pd.Series(np.diff(c, prepend=np.nan)); sig = r1.rolling(100).std()
    zb = pd.Series(np.nan, index=d.index); zb.iloc[K:] = (c[K:] - c[:-K]) / (sig.values[K:] * np.sqrt(K))
    f["zb"] = zb.shift(1); f["zb2"] = zb.shift(2); return f[TAB]


def sigma_at(d, i):
    """as run_volsize.sigma_at"""
    c = np.log(d["close"].values); r = np.diff(c[max(0, i - 101):i]); return r.std() if len(r) > 20 else np.nan


def weights(X, sigma):
    Z = (X - np.array(M1["scaler_mean"])) / np.array(M1["scaler_scale"]); p = 1 / (1 + np.exp(-(Z @ np.array(M1["coef"]) + M1["intercept"])))
    w1 = np.clip(p / M1["base_rate"], 0, 2); w2 = w1 * np.clip(MV["sigma_median"] / sigma, 0, 2) / MV["scale_c"]; return p, w1, w2


def gain(w, r): return float(((w - w.mean()) * r).sum() / len(r))


def score(t, rng):
    r = t.ret.values; n = len(r); out = dict(n=n, mean_pct=100 * r.mean())
    for k in ("w1", "w2"):
        w = t[k].values; d = (w - w.mean()) * r; lo, md, hi = boot_mean(t.t_in, d, 2000, rng)
        perm = np.array([(rng.permutation(w) * r).sum() / n for _ in range(2000)])
        wk = pd.Series(w).groupby(t.t_in.dt.to_period("W").values).transform("mean").values
        out.update({f"g_{k}": 100 * gain(w, r), f"boot5_{k}": 100 * lo, f"boot95_{k}": 100 * hi, f"p_shuffle_{k}": float((perm >= (w * r).sum() / n).mean()),
                    f"mean_{k}": float(w.mean()), f"sd_{k}": float(w.std()), f"g_within_week_{k}": 100 * float(((w - wk) * r).sum() / n)})
    dd = ((t.w2.values - t.w2.mean()) - (t.w1.values - t.w1.mean())) * r; lo, md, hi = boot_mean(t.t_in, dd, 2000, rng)
    out.update(g_diff=100 * dd.sum() / n, boot5_diff=100 * lo, corr_p_ret=float(np.corrcoef(t.p, r)[0, 1])); return out


def portfolio_w(ev, el, w):
    """as run_pit_universe.portfolio, each trade's bar returns and fees scaled by its weight"""
    cols = {}
    for s, e in ev.assign(w=w).groupby("asset"):
        d = pu.D[s]; o = d.open.values; r = np.zeros(len(d))
        for i0, i1, wi in zip(e.i_in, e.i_out, e.w):
            r[i0:i1] = wi * (o[i0 + 1:i1 + 1] / o[i0:i1] - 1); r[i0] -= wi * FEE; r[i1 - 1] -= wi * FEE
        cols[s] = pd.Series(r, index=pd.DatetimeIndex(d.open_date))
    P = pd.DataFrame(cols).sort_index(); P = P[P.index >= "2020-02-01"]
    allc = pd.DataFrame({s: pd.Series(0.0, index=pd.DatetimeIndex(pu.D[s].open_date)) for s in el.columns}).sort_index(); allc = allc[allc.index >= "2020-02-01"]
    mask = pd.DataFrame({s: [bool(el.loc[p, s]) if p in el.index else False for p in allc.index.to_period("M")] for s in el.columns}, index=allc.index)
    num = P.reindex(allc.index).fillna(0.0).where(mask).sum(axis=1); den = mask.sum(axis=1)
    return (num / den.where(den > 0)).dropna()


def main():
    rng = np.random.default_rng(SEED)
    ev, el = pu.events(); ev["btc50"] = pu.btc_gate(ev); ev = ev.dropna(subset=["btc50"]).reset_index(drop=True)
    ref = pd.read_csv(f"{OUT}/pit_universe_trades.csv"); assert len(ev) == len(ref) and (ev.asset.values == ref.asset.values).all() and (ev.i_in.values == ref.i_in.values).all() and np.allclose(ev.ret.values, ref.ret.values), "trades differ from pit_universe_trades.csv"
    X = np.full((len(ev), len(TAB)), np.nan); sg = np.full(len(ev), np.nan)
    for s, ix in ev.groupby("asset").groups.items():
        d = pu.D[s]; F = feat_table(d).values; ii = ev.loc[ix, "i_in"].values; X[ix] = F[ii]; sg[ix] = [sigma_at(d, i) for i in ii]
    ev["sigma"] = sg; ev[TAB] = X; ok = ~np.isnan(X).any(axis=1) & ~np.isnan(sg)
    excl = dict(all=int((~ok).sum()), new=int((~ok & ev.new.values).sum()), new_share=float((~ok & ev.new.values).sum() / ev.new.sum()))
    t = ev[ok].reset_index(drop=True); t["p"], t["w1"], t["w2"] = weights(t[TAB].values, t.sigma.values)
    # data check (not a criterion): for OLD coins, the same features on data/perp4h bars at the same entry time
    chk = []
    for s, e in t[~t.new].groupby("asset"):
        f4 = f"{ROOT}/data/perp4h/perp-{s}-4h.pkl"
        if not os.path.exists(f4): continue
        d4 = pd.read_pickle(f4).sort_values("open_date").reset_index(drop=True); pos = pd.Series(np.arange(len(d4)), index=pd.DatetimeIndex(d4.open_date))
        ii = pos.reindex(pd.DatetimeIndex(e.t_in)).values; m = ~np.isnan(ii)
        if not m.any(): continue
        F4 = feat_table(d4).values[ii[m].astype(int)]; s4 = np.array([sigma_at(d4, int(i)) for i in ii[m]]); p4 = weights(F4, s4)[0]
        chk.append(pd.DataFrame({"p_pit": e.p.values[m], "p_perp4h": p4}))
    chk = pd.concat(chk).dropna(); data_check = dict(n=len(chk), median_abs_dp=float((chk.p_pit - chk.p_perp4h).abs().median()), corr=float(chk.corr().iloc[0, 1]))
    res = {g: score(x.reset_index(drop=True), rng) for g, x in (("NEW", t[t.new]), ("ALL", t), ("OLD", t[~t.new]))}
    N = res["NEW"]; cov_ok = excl["new_share"] <= 0.10
    r1 = "confirmed" if (N["g_w1"] > 0 and N["boot5_w1"] > 0 and N["p_shuffle_w1"] < 0.05) else ("rejected" if N["g_w1"] <= 0 else "inconclusive")
    r2 = "confirmed" if (N["g_w2"] > 0 and N["boot5_w2"] > 0 and N["p_shuffle_w2"] < 0.05) else ("rejected" if N["g_w2"] <= 0 else "inconclusive")
    if not cov_ok: r1 = r2 = "inconclusive (coverage)"
    vol = "adds" if (N["g_diff"] > 0 and N["boot5_diff"] > 0) else "not shown"
    yrs = []
    for g, x in (("NEW", t[t.new]), ("ALL", t)):
        for y, e in x.groupby(x.t_in.dt.year):
            yrs.append(dict(group=g, year=y, n=len(e), mean_pct=100 * e.ret.mean(), g_w1=100 * gain(e.w1.values, e.ret.values), g_w2=100 * gain(e.w2.values, e.ret.values)))
    Y = pd.DataFrame(yrs)
    port = {}
    for g, x in (("ALL", t), ("NEW", t[t.new])):
        for k in ("eq", "w1", "w2"):
            pr = portfolio_w(x, el, np.ones(len(x)) if k == "eq" else x[k].values)
            port[f"{g}_{k}"] = dict(sharpe=sharpe(pr, BPY), sharpe22=sharpe(pr[pr.index >= "2022-01-01"], BPY))
    out = dict(seed=SEED, n_trades=len(ev), excluded=excl, data_check=data_check, groups=res, portfolio=port, by_year=Y.to_dict("records"),
               verdict=dict(R1_rule1=r1, R2_rule2=r2, vol_factor=vol))
    json.dump(out, open(f"{OUT}/size_pit.json", "w"), indent=1, default=float)
    t[["asset", "t_in", "i_in", "i_out", "ret", "new", "grp", "sigma"] + TAB + ["p", "w1", "w2"]].to_csv(f"{OUT}/size_pit_trades.csv", index=False); Y.to_csv(f"{OUT}/size_pit_years.csv", index=False)
    pd.set_option("display.width", 250)
    print(f"trades {len(ev)}, excluded {excl}; data check {data_check}")
    print(pd.DataFrame(res).T.round(3).to_string()); print(pd.DataFrame(port).T.round(2).to_string()); print(Y.round(2).to_string(index=False))
    print("VERDICT", out["verdict"])


if __name__ == "__main__": main()
