"""
Third frozen sizing rule: model x volatility x open-interest tilt, run in parallel with the first two (frozen_size.py, frozen_size_vol.py, unchanged) on the same forward trades.
Weight = clip(p/b,0,2) * clip(m/sigma,0,2) * tilt / c3 where p, b, m are those of the first two rules (not refitted) and
  tilt : 1.5 / 1.0 / 0.5 when oi_chg6 is <= q1 / between q1 and q2 / > q2. oi_chg6 = log change of the open interest over the 6 bars (24 h) before the entry open, z-score against the 100 previous values of the coin, cut at +-5
         (run_oi_funding.py). q1, q2 = terciles of oi_chg6 over the events with open interest closed (exit + 2 days) before the freeze, stored. A missing open interest gives tilt 1.
  c3   : mean of the product over the walk-forward test trades 2023-2026 with open interest (fixed cuts), stored.
Origin: the tilt was designed after seeing the rank correlations of Section 7.5 of the report (not pre-registered, p = 0.05 for the product): this freeze is the pre-registered forward test.
Open interest source: the public daily archive (data.binance.vision, last 5-minute record of the 4h bar), downloaded for the forward trades by fetch_oi_funding.oi() at each update (trades are scored once closed, so the archive of their day exists).
Funding not modelled; fee 0.1 %/side per unit weight.
`python frozen_size_oi.py --freeze`  writes results/frozen_size_oi.json once.   `python frozen_size_oi.py`  scores the forward trades and appends to results/frozen_size_oi_history.csv.
Update procedure: python fetch_perp_klines.py; python frozen_size.py; python frozen_size_vol.py; python frozen_size_oi.py
"""
import sys, os, json, hashlib, subprocess, datetime
D0 = os.path.dirname(os.path.abspath(__file__)); ROOT0 = D0[: D0.find("MAD_BTC") + len("MAD_BTC")]
FLAGS = [a for a in sys.argv[1:] if a.startswith("--")]
from run_oi_funding import *
D = f"{ROOT}/src/meta_labeling"; J = f"{D}/results/frozen_size_oi.json"; J1 = f"{D}/results/frozen_size.json"; J2 = f"{D}/results/frozen_size_vol.json"; H_CSV = f"{D}/results/frozen_size_oi_history.csv"
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]
CODE = {f: sha(f"{D}/{f}") for f in ("run_newdata.py", "run_newdata_meta.py", "run_newdata_meta_checks.py", "run_breakout_meta.py", "run_breakout.py", "run_meta.py", "core.py", "run_volsize.py", "frozen_size.py", "frozen_size_vol.py", "run_taker.py", "run_oi_funding.py", "fetch_oi_funding.py")}
CODE["frozen_size.json"] = sha(J1); CODE["frozen_size_vol.json"] = sha(J2); MIN_TRADES = 200; TILT = (1.5, 1.0, 0.5)


def fwd_feature(t):
    """oi_chg6 of the forward trades from the public daily archive (a trade is scored only once closed, >= 4 days after entry, so the archive of its day exists)."""
    import fetch_oi_funding as fo
    fo.oi(t[["asset", "t_in"]]); return add_feats(t, 0)["oi_chg6"].clip(-5, 5).values


def tilt_of(x, mv):
    return np.where(np.isnan(x), 1.0, np.where(x <= mv["q1"], TILT[0], np.where(x <= mv["q2"], TILT[1], TILT[2])))


def parts(ev, m1, mv2):
    X = (ev[TAB].values - np.array(m1["scaler_mean"])) / np.array(m1["scaler_scale"]); p = 1 / (1 + np.exp(-(X @ np.array(m1["coef"]) + m1["intercept"])))
    return np.clip(p / m1["base_rate"], 0, 2), np.clip(mv2["sigma_median"] / ev.sigma.values, 0, 2)


def boot(d, wk_, B=2000):
    g = pd.DataFrame({"d": d, "w": wk_}).groupby("w").d.agg(["sum", "count"]); idx = np.arange(len(g))
    return np.array([g["sum"].values[s].sum() / g["count"].values[s].sum() for s in (rng.choice(idx, len(idx)) for _ in range(B))])


def score(t, m1, mv2, mo):
    if not len(t): return dict(n=0)
    wm, wv = parts(t, m1, mv2); w2 = wm * wv / mv2["scale_c"]; til = tilt_of(t.oi_z.values, mo); w3 = wm * wv * til / mo["scale_c"]; n = len(t); r = t.ret.values; wkk = t.t_in.dt.to_period("W").astype(str).values
    g = lambda w: float(((w - w.mean()) * r).sum() / n)
    out = dict(n=n, n_missing_oi=int(np.isnan(t.oi_z.values).sum()), mean_all=float(r.mean()), mean_w3=float(w3.mean()), max_w3=float(w3.max()), gain_oi=g(w3), gain_vol=g(w2), gain_model=g(wm))
    if n >= 20:
        bs = boot((w3 - w3.mean()) * r, wkk); out["boot5_oi"] = float(np.percentile(bs, 5)); out["p_week_oi"] = float((bs <= 0).mean())
        perm = np.array([(rng.permutation(w3) * r).sum() / n for _ in range(2000)]); out["p_shuffle_oi"] = float((perm >= (w3 * r).sum() / n).mean())
        bd = boot((w3 - w3.mean()) * r - (w2 - w2.mean()) * r, wkk); out["boot5_oi_minus_vol"] = float(np.percentile(bd, 5)); out["gain_oi_minus_vol"] = float(out["gain_oi"] - out["gain_vol"]); out["p_week_oi_minus_vol"] = float((bd <= 0).mean())
    if n >= 50:
        a, b, c = stats(port_w(t, np.ones(n))), stats(port_w(t, w3)), stats(port_w(t, w2)); out.update(sharpe_all=a["sharpe"], sharpe_oi=b["sharpe"], sharpe_vol=c["sharpe"])
    return out


ev = build_events(True); ev["sigma"] = [sigma_at(a, i) for a, i in zip(ev.asset, ev.i_in)]; last = max(df_of(a)["open_date"].max() for a in nd.A)
f1 = json.load(open(J1)); f2 = json.load(open(J2)); fz = pd.Timestamp(f1["freeze_ts"]); m1 = f1["model"]; mv2 = f2["volatility"]
if "--freeze" in FLAGS:
    assert not os.path.exists(J), "already frozen; delete deliberately to refreeze"
    T0 = add_feats(ev, 0); ev["oi_z"] = T0["oi_chg6"].clip(-5, 5).values; ev["has_oi"] = T0[OF].notna().all(axis=1).values
    tr = ev[(ev.t_out + EMBARGO < fz.to_datetime64()) & ev.has_oi]; mo = dict(q1=float(tr.oi_z.quantile(1 / 3)), q2=float(tr.oi_z.quantile(2 / 3)), n_train=len(tr), tilt=list(TILT))
    # walk-forward baseline of the research (yearly cuts), on the trades with open interest
    eo = ev[ev.has_oi].reset_index(drop=True); p, base = walk_cols(eo, TAB); mk = p.notna(); t = eo[mk].copy().reset_index(drop=True); wmw = np.clip(p[mk].values / base[mk].values, 0, 2); wvw = vol_weights(eo, t); n = len(t); r = t.ret.values
    mo["scale_c"] = float((wmw * wvw * tilt_of(t.oi_z.values, mo)).mean()); w3 = wmw * wvw * tilt_of(t.oi_z.values, mo) / mo["scale_c"]; w2 = wmw * wvw / (wmw * wvw).mean()
    ys = t.t_in.dt.year.values; til = np.ones(n)
    for y in np.unique(ys):
        trn = eo[(eo.t_out + EMBARGO < pd.Timestamp(f"{y}-01-01").to_datetime64())]
        if len(trn) >= 100: q1, q2 = trn.oi_z.quantile([1 / 3, 2 / 3]); til[ys == y] = tilt_of(t.oi_z.values[ys == y], dict(q1=q1, q2=q2))
    ww = wmw * wvw * til; ww = ww / ww.mean(); g = lambda w: float(((w - w.mean()) * r).sum() / n)
    wkk = t.t_in.dt.to_period("W").astype(str).values; bs = boot((ww - ww.mean()) * r, wkk, 3000)
    base_stats = dict(n=n, sharpe_equal=stats(port_w(t, np.ones(n)))["sharpe"], sharpe_vol=stats(port_w(t, w2))["sharpe"], sharpe_oi_walkforward_cuts=stats(port_w(t, ww))["sharpe"], sharpe_oi_fixed_cuts=stats(port_w(t, w3))["sharpe"],
                      gain_vol=g(w2), gain_oi_walkforward_cuts=g(ww), gain_oi_fixed_cuts=g(w3), boot5_oi=float(np.percentile(bs, 5)), p_week_oi=float((bs <= 0).mean()), max_w=float(w3.max()), shares_by_tilt=[float((t.oi_z.values <= mo["q1"]).mean()), float(((t.oi_z.values > mo["q1"]) & (t.oi_z.values <= mo["q2"])).mean()), float((t.oi_z.values > mo["q2"]).mean())])
    spec = dict(rule="frozen breakout k=12 H=24 zb>2 volume>1.5 on the 50 perpetuals; size w = clip(p/b,0,2) * clip(m/sigma,0,2) * tilt(oi_chg6) / c3; p, b, m from frozen_size.json and frozen_size_vol.json (not refitted)", open_interest=mo,
                freeze_ts=str(fz), frozen_at=datetime.datetime.now().isoformat(timespec="seconds"), first_rules="results/frozen_size.json (model), results/frozen_size_vol.json (model x volatility), both unchanged",
                origin="tilt designed after the rank correlations of report section 7.5 (post hoc, p = 0.05); this is the forward test", git_commit=subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip(),
                code_sha=CODE, baselines={"walk_forward_2023_2026_events_with_open_interest": base_stats},
                preregistered_verdict={"min_forward_trades": MIN_TRADES, "accept_if": "gain_oi > 0 AND week-block bootstrap 5th pct of gain_oi > 0 AND p_shuffle_oi < 0.05 AND gain_oi > gain_vol (the second rule) on the same trades",
                                       "reject_if": f"n >= {MIN_TRADES} AND (gain_oi <= 0 OR gain_oi <= gain_vol)", "otherwise": "inconclusive, keep collecting",
                                       "tilt retained": "only on accept; otherwise the second rule (model x volatility) or the first one stays the rule, per their own verdicts", "gain": "sum((w - mean w) * ret) / n over forward trades"})
    json.dump(spec, open(J, "w"), indent=1, default=float); print("FROZEN, cuts", round(mo["q1"], 3), round(mo["q2"], 3), "scale c3", round(mo["scale_c"], 4), "| baseline", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in base_stats.items()}); sys.exit()

fr = json.load(open(J)); mo = fr["open_interest"]
if fr["code_sha"] != CODE: print("WARNING: code or frozen json changed since freeze:", {k: (fr["code_sha"].get(k), CODE[k]) for k in CODE if fr["code_sha"].get(k) != CODE[k]})
t = ev[ev.t_in >= fz].reset_index(drop=True); t["oi_z"] = fwd_feature(t) if len(t) else np.array([])
sc = score(t, m1, mv2, mo); sc.update(asof=str(pd.Timestamp(last).date()), freeze=fr["freeze_ts"])
print("forward score:", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in sc.items()})
pd.DataFrame([sc]).to_csv(H_CSV, mode="a", header=not os.path.exists(H_CSV), index=False)
need = fr["preregistered_verdict"]["min_forward_trades"]
if sc["n"] < need: print(f"verdict: inconclusive ({sc['n']}/{need} forward trades). Baseline: {fr['baselines']}")
else:
    ok = sc["gain_oi"] > 0 and sc.get("boot5_oi", -1) > 0 and sc.get("p_shuffle_oi", 1) < 0.05 and sc["gain_oi"] > sc["gain_vol"]
    print("verdict:", "ACCEPT" if ok else ("REJECT" if (sc["gain_oi"] <= 0 or sc["gain_oi"] <= sc["gain_vol"]) else "inconclusive"))
