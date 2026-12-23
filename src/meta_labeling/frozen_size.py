"""
Frozen position-size rule for the frozen breakout on the 50 other coins (hypothesis from run_newdata_meta.py, Section "The same test on 50 coins").
Entry: frozen breakout (k=12, H=24, zb>2, volume spike>1.5), as in run_newdata.py, on the 50 perpetuals of data/perp4h (Binance USDT-perpetual 4h; update with fetch_perp_klines.py).
Model: logistic regression (StandardScaler + C=0.1) on 11 entry features (TAB of run_breakout_meta.py), target "trade ends net positive", trained ONCE on every event whose exit is
more than 2 days before the freeze; NOT refitted afterwards (the walk-forward study refitted yearly). Size: w = clip(p / b, 0, 2), b = training win rate ("prop"; the "steep" variant is dropped:
one rule, chosen as the simplest, before any forward trade). No gate, no veto, funding not modelled, fee 0.1 %/side per unit weight.
`python frozen_size.py --freeze`  writes results/frozen_size.json once (model coefficients, base rate, code hashes, baselines, verdict rule).
`python frozen_size.py`           scores entries at/after the freeze timestamp with the stored model, appends to results/frozen_size_history.csv, prints the verdict.
"""
import sys, os, json, hashlib, subprocess, datetime
D0 = os.path.dirname(os.path.abspath(__file__)); ROOT0 = D0[: D0.find("MAD_BTC") + len("MAD_BTC")]
FLAGS = [a for a in sys.argv[1:] if a.startswith("--")]; sys.argv = [sys.argv[0], f"{ROOT0}/data/perp4h"]
from run_newdata_meta import *
D = f"{ROOT}/src/meta_labeling"; J = f"{D}/results/frozen_size.json"; H_CSV = f"{D}/results/frozen_size_history.csv"
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]
CODE = {f: sha(f"{D}/{f}") for f in ("run_newdata.py", "run_newdata_meta.py", "run_breakout_meta.py", "run_breakout.py", "run_meta.py", "core.py")}
MIN_TRADES = 200


def weights(ev, m):
    X = (ev[TAB].values - np.array(m["scaler_mean"])) / np.array(m["scaler_scale"]); z = X @ np.array(m["coef"]) + m["intercept"]
    p = 1 / (1 + np.exp(-z)); return p, np.clip(p / m["base_rate"], 0, 2)


def score(ev, m, since):
    t = ev[ev.t_in >= since].reset_index(drop=True)
    if not len(t): return dict(n=0)
    p, w = weights(t, m); n = len(t); gain = ((w - w.mean()) * t.ret.values).sum() / n
    out = dict(n=n, mean_all=t.ret.mean(), mean_weighted=(w * t.ret.values).sum() / w.sum(), mean_w=w.mean(), gain_per_trade=gain, corr_p_ret=float(np.corrcoef(p, t.ret.values)[0, 1]) if n > 2 else np.nan)
    if n >= 20:
        d = (w - w.mean()) * t.ret.values; g = pd.DataFrame({"d": d, "w": t.t_in.dt.to_period("W").astype(str).values}).groupby("w").d.agg(["sum", "count"]); idx = np.arange(len(g))
        bs = np.array([g["sum"].values[s].sum() / g["count"].values[s].sum() for s in (rng.choice(idx, len(idx)) for _ in range(2000))])
        out["boot5_gain"] = float(np.percentile(bs, 5)); out["p_week_gain"] = float((bs <= 0).mean())
        perm = np.array([(rng.permutation(w) * t.ret.values).sum() / n for _ in range(2000)]); out["p_shuffle"] = float((perm >= (w * t.ret.values).sum() / n).mean())
    if n >= 50:
        a, b = stats(port_w(t, np.ones(n))), stats(port_w(t, w)); out.update(sharpe_all=a["sharpe"], sharpe_size=b["sharpe"])
    return out


ev = build_events(True); last = max(df_of(a)["open_date"].max() for a in nd.A)
if "--freeze" in FLAGS:
    assert not os.path.exists(J), "already frozen; delete deliberately to refreeze"
    fz = pd.Timestamp(last) + pd.Timedelta(hours=4)
    tr = ev[ev.t_out + EMBARGO < fz.to_datetime64()]; y = (tr.ret > 0).astype(int).values
    mod = models()["logit"](0).fit(tr[TAB].values, y); sc, lr = mod.steps[0][1], mod.steps[1][1]
    m = dict(features=TAB, scaler_mean=sc.mean_.tolist(), scaler_scale=sc.scale_.tolist(), coef=lr.coef_[0].tolist(), intercept=float(lr.intercept_[0]), base_rate=float(y.mean()),
             n_train=len(tr), train_first=str(tr.t_in.min()), train_last_exit=str(tr.t_out.max()))
    wk = pd.read_csv(f"{D}/results/newdata_meta_checks.csv"); wk = wk[(wk.rule == "frozen") & (wk.model == "logit") & (wk.use == "prop")].iloc[0]
    spec = dict(rule="frozen breakout k=12 H=24 zb>2 volume>1.5 on 50 perpetuals (run_newdata.py universe); size w = clip(p/base_rate, 0, 2), logistic model fixed at the freeze",
                model=m, universe=[a[2:] for a in nd.A], freeze_ts=str(fz), frozen_at=datetime.datetime.now().isoformat(timespec="seconds"),
                git_commit=subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip(), code_sha=CODE,
                baselines={"walk_forward_2022_2026_logit_prop": dict(n=1404, sharpe_all=float(wk.sharpe_all), sharpe_size=float(wk.sharpe), gain_per_trade=float(wk.gain_per_trade), p_week=float(wk.p_week), corr=float(wk["corr"]))},
                preregistered_verdict={"min_forward_trades": MIN_TRADES, "accept_if": "gain_per_trade > 0 AND week-block bootstrap 5th pct of gain_per_trade > 0 AND p_shuffle < 0.05",
                                       "reject_if": f"n >= {MIN_TRADES} AND gain_per_trade <= 0", "otherwise": "inconclusive, keep collecting",
                                       "gain_per_trade": "sum((w - mean w) * ret) / n over forward trades; positive when large weights fall on better trades"})
    json.dump(spec, open(J, "w"), indent=1, default=float)
    print("FROZEN at", fz, "| trained on", len(tr), "trades, base rate", round(m["base_rate"], 4)); print("coef", dict(zip(TAB, np.round(m["coef"], 3)))); sys.exit()

fr = json.load(open(J)); fz = pd.Timestamp(fr["freeze_ts"]); m = fr["model"]
if fr["code_sha"] != CODE: print("WARNING: code changed since freeze:", {k: (fr["code_sha"][k], CODE[k]) for k in CODE if fr["code_sha"][k] != CODE[k]})
sc = score(ev, m, fz); sc.update(asof=str(pd.Timestamp(last).date()), freeze=str(fz))
print("forward score:", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in sc.items()})
pd.DataFrame([sc]).to_csv(H_CSV, mode="a", header=not os.path.exists(H_CSV), index=False)
need = fr["preregistered_verdict"]["min_forward_trades"]
if sc["n"] < need: print(f"verdict: inconclusive ({sc['n']}/{need} forward trades). Walk-forward baseline: {fr['baselines']['walk_forward_2022_2026_logit_prop']}")
else:
    ok = sc["gain_per_trade"] > 0 and sc.get("boot5_gain", -1) > 0 and sc.get("p_shuffle", 1) < 0.05
    print("verdict:", "ACCEPT" if ok else ("REJECT" if sc["gain_per_trade"] <= 0 else "inconclusive"))
