"""
Second frozen sizing rule: model x volatility, run in parallel with the first one (frozen_size.py, unchanged) on the same forward trades.
Trades: frozen breakout (k=12, H=24, zb>2, volume spike>1.5) on the 50 perpetuals of data/perp4h. Weight = clip(p/b, 0, 2) * clip(m/sigma, 0, 2) / c where
  p, b      : probability and base rate of the logistic model stored in results/frozen_size.json (not refitted),
  sigma     : std of the 100 previous 4h log returns of the coin, known at entry,
  m         : median sigma of the training trades (those with exit + 2 days before the freeze), stored,
  c         : mean of the product over the 1 426 walk-forward test trades 2022-2026 (so that the mean weight is about 1), stored. Maximum weight 4 / c.
The freeze time is the one of frozen_size.json (entries from 2026-12-23 16:00 on are forward; none had closed when this rule was frozen, and weights do not use any outcome).
Funding not modelled; fee 0.1 %/side per unit weight.
`python frozen_size_vol.py --freeze`  writes results/frozen_size_vol.json once.   `python frozen_size_vol.py`  scores the forward trades and appends to results/frozen_size_vol_history.csv.
"""
import sys, os, json, hashlib, subprocess, datetime
D0 = os.path.dirname(os.path.abspath(__file__)); ROOT0 = D0[: D0.find("MAD_BTC") + len("MAD_BTC")]
FLAGS = [a for a in sys.argv[1:] if a.startswith("--")]; sys.argv = [sys.argv[0], f"{ROOT0}/data/perp4h"]
from run_volsize import *
D = f"{ROOT}/src/meta_labeling"; J = f"{D}/results/frozen_size_vol.json"; J1 = f"{D}/results/frozen_size.json"; H_CSV = f"{D}/results/frozen_size_vol_history.csv"
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]
CODE = {f: sha(f"{D}/{f}") for f in ("run_newdata.py", "run_newdata_meta.py", "run_newdata_meta_checks.py", "run_breakout_meta.py", "run_breakout.py", "run_meta.py", "core.py", "run_volsize.py", "frozen_size.py")}
CODE["frozen_size.json"] = sha(J1); MIN_TRADES = 200


def parts(ev, m1, mv):
    X = (ev[TAB].values - np.array(m1["scaler_mean"])) / np.array(m1["scaler_scale"]); p = 1 / (1 + np.exp(-(X @ np.array(m1["coef"]) + m1["intercept"])))
    wm = np.clip(p / m1["base_rate"], 0, 2); wv = np.clip(mv["sigma_median"] / ev.sigma.values, 0, 2); return p, wm, wv


def gain_boot(t, w, B=2000):
    g = pd.DataFrame({"d": (w - w.mean()) * t.ret.values, "w": t.t_in.dt.to_period("W").astype(str).values}).groupby("w").d.agg(["sum", "count"]); idx = np.arange(len(g))
    bs = np.array([g["sum"].values[s].sum() / g["count"].values[s].sum() for s in (rng.choice(idx, len(idx)) for _ in range(B))]); return bs


def score(ev, m1, mv, since):
    t = ev[ev.t_in >= since].reset_index(drop=True)
    if not len(t): return dict(n=0)
    p, wm, wv = parts(t, m1, mv); w = wm * wv / mv["scale_c"]; n = len(t); r = t.ret.values
    out = dict(n=n, mean_all=float(r.mean()), mean_w=float(w.mean()), max_w=float(w.max()), gain_both=float(((w - w.mean()) * r).sum() / n), gain_model=float(((wm - wm.mean()) * r).sum() / n), gain_vol=float(((wv - wv.mean()) * r).sum() / n))
    if n >= 20:
        bs = gain_boot(t, w); out["boot5_both"] = float(np.percentile(bs, 5)); out["p_week_both"] = float((bs <= 0).mean())
        perm = np.array([(rng.permutation(w) * r).sum() / n for _ in range(2000)]); out["p_shuffle_both"] = float((perm >= (w * r).sum() / n).mean())
        gd = pd.DataFrame({"d": ((w - w.mean()) - (wm - wm.mean())) * r, "w": t.t_in.dt.to_period("W").astype(str).values}).groupby("w").d.agg(["sum", "count"]); idx = np.arange(len(gd))
        bd = np.array([gd["sum"].values[s].sum() / gd["count"].values[s].sum() for s in (rng.choice(idx, len(idx)) for _ in range(2000))]); out["boot5_both_minus_model"] = float(np.percentile(bd, 5)); out["gain_both_minus_model"] = float(out["gain_both"] - out["gain_model"])
    if n >= 50:
        a, b, c = stats(port_w(t, np.ones(n))), stats(port_w(t, w)), stats(port_w(t, wm)); out.update(sharpe_all=a["sharpe"], sharpe_both=b["sharpe"], sharpe_model=c["sharpe"])
    return out


ev = build_events(True); ev["sigma"] = [sigma_at(a, i) for a, i in zip(ev.asset, ev.i_in)]; last = max(df_of(a)["open_date"].max() for a in nd.A)
f1 = json.load(open(J1)); fz = pd.Timestamp(f1["freeze_ts"]); m1 = f1["model"]
if "--freeze" in FLAGS:
    assert not os.path.exists(J), "already frozen; delete deliberately to refreeze"
    tr = ev[ev.t_out + EMBARGO < fz.to_datetime64()]; mv = dict(sigma_median=float(tr.sigma.median()), n_train=len(tr))
    p, base = walk_p(ev, "logit"); mk = p.notna(); t = ev[mk].copy().reset_index(drop=True); pp, bb = p[mk].values, base[mk].values
    wmw = np.clip(pp / bb, 0, 2); wvw = vol_weights(ev, t); mv["scale_c"] = float((wmw * wvw).mean()); both = wmw * wvw / mv["scale_c"]; n = len(t)
    base_stats = dict(n=n, sharpe_equal=stats(port_w(t, np.ones(n)))["sharpe"], sharpe_both=stats(port_w(t, both))["sharpe"], sharpe_model=stats(port_w(t, wmw / wmw.mean()))["sharpe"],
                      gain_both=float(((both - both.mean()) * t.ret.values).sum() / n), gain_model=float(((wmw - wmw.mean()) * t.ret.values).sum() / n), max_w=float(both.max()))
    b5, pw = wk_gain(t, both); base_stats.update(boot5_both=b5, p_week_both=pw)
    spec = dict(rule="frozen breakout k=12 H=24 zb>2 volume>1.5 on the 50 perpetuals; size w = clip(p/b,0,2) * clip(m/sigma,0,2) / c; p, b from frozen_size.json (not refitted)", volatility=mv,
                freeze_ts=str(fz), frozen_at=datetime.datetime.now().isoformat(timespec="seconds"), first_rule="results/frozen_size.json (model only), unchanged",
                git_commit=subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip(), code_sha=CODE, baselines={"walk_forward_2022_2026": base_stats},
                preregistered_verdict={"min_forward_trades": MIN_TRADES, "accept_if": "gain_both > 0 AND week-block bootstrap 5th pct of gain_both > 0 AND p_shuffle_both < 0.05",
                                       "reject_if": f"n >= {MIN_TRADES} AND gain_both <= 0", "otherwise": "inconclusive, keep collecting",
                                       "volatility factor retained": "at the verdict, only if gain_both > gain_model on the same forward trades; otherwise the model-only rule of frozen_size.json stays the rule",
                                       "gain": "sum((w - mean w) * ret) / n over forward trades"})
    json.dump(spec, open(J, "w"), indent=1, default=float); print("FROZEN, sigma median", round(mv["sigma_median"], 5), "scale c", round(mv["scale_c"], 4), "| baseline", {k: round(v, 4) for k, v in base_stats.items()}); sys.exit()

fr = json.load(open(J)); mv = fr["volatility"]
if fr["code_sha"] != CODE: print("WARNING: code or frozen_size.json changed since freeze:", {k: (fr["code_sha"].get(k), CODE[k]) for k in CODE if fr["code_sha"].get(k) != CODE[k]})
sc = score(ev, m1, mv, pd.Timestamp(fr["freeze_ts"])); sc.update(asof=str(pd.Timestamp(last).date()), freeze=fr["freeze_ts"])
print("forward score:", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in sc.items()})
pd.DataFrame([sc]).to_csv(H_CSV, mode="a", header=not os.path.exists(H_CSV), index=False)
need = fr["preregistered_verdict"]["min_forward_trades"]
if sc["n"] < need: print(f"verdict: inconclusive ({sc['n']}/{need} forward trades). Baseline: {fr['baselines']['walk_forward_2022_2026']}")
else:
    ok = sc["gain_both"] > 0 and sc.get("boot5_both", -1) > 0 and sc.get("p_shuffle_both", 1) < 0.05
    print("verdict:", "ACCEPT" if ok else ("REJECT" if sc["gain_both"] <= 0 else "inconclusive"), "| volatility factor retained:", sc["gain_both"] > sc["gain_model"])
