"""
Frozen market-state gate on the frozen breakout (k=12, H=24, volume, see frozen_breakout.py, which is NOT modified).
Gate: take the entry only if BTC close > SMA(50 days = 300 bars of 4h), read at the close of the bar before entry.
Chosen after the full-sample table of run_market_state.py (2018-2026-12-14), so it is frozen as a hypothesis and scored ONLY on entries at/after the freeze timestamp.
`python frozen_gate.py --freeze`  writes results/frozen_gate.json once.
`python frozen_gate.py`           scores forward entries (data must have been appended with fetch_klines.py), appends to results/frozen_gate_history.csv, prints the verdict.
"""
import sys, json, hashlib, subprocess, datetime
from core import *
from run_breakout import random_mean
from run_market_state import build
D = f"{ROOT}/src/meta_labeling"; J = f"{D}/results/frozen_gate.json"; H_CSV = f"{D}/results/frozen_gate_history.csv"
rng = np.random.default_rng(7)
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]
CODE = {f: sha(f"{D}/{f}") for f in ("run_breakout.py", "core.py", "run_market_state.py")}


def score(ev, since, until=None):
    m = ev.t_in >= since
    if until is not None: m &= ev.t_in < until
    e = ev[m]; k = e[e.btc50 == 1.0]; v = e[e.btc50 == 0.0]
    out = dict(n_all=len(e), n_kept=len(k), n_vetoed=len(v), mean_all=e.ret.mean() if len(e) else np.nan,
               mean_kept=k.ret.mean() if len(k) else np.nan, mean_vetoed=v.ret.mean() if len(v) else np.nan, win_kept=(k.ret > 0).mean() if len(k) else np.nan)
    if len(k) >= 10:
        g = k.assign(wk=k.t_in.dt.to_period("W")).groupby("wk").ret.agg(["sum", "count"]); idx = np.arange(len(g))
        bs = [g["sum"].values[s].sum() / g["count"].values[s].sum() for s in (rng.choice(idx, len(idx)) for _ in range(2000))]
        out["boot5_kept"] = float(np.percentile(bs, 5))
        perm = sum(random_mean(a, int((k.asset == a).sum()), 24, 500) * int((k.asset == a).sum()) for a in ASSETS if (k.asset == a).sum())
        out["p_random_kept"] = float(((perm / len(k)) >= k.ret.mean()).mean())
    return out


ev, _ = build(True)
last = max(df_of(a)["open_date"].max() for a in ASSETS)
if "--freeze" in sys.argv:
    assert not os.path.exists(J), "already frozen; delete deliberately to refreeze"
    fz = pd.Timestamp(last) + pd.Timedelta(hours=4)
    spec = dict(rule=dict(base="frozen breakout k=12 H=24 zb>2 volume spike>1.5 (frozen_breakout.json)", gate="BTC close[t-1] > SMA(300 bars of 4h)[t-1], i.e. 50 days", fee_per_side=FEE),
                assets=ASSETS, freeze_ts=str(fz), frozen_at=datetime.datetime.now().isoformat(timespec="seconds"),
                git_commit=subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip(), code_sha=CODE,
                baselines={"in_sample_2018-11-04_to_freeze": score(ev, pd.Timestamp("2018-01-01"), fz), "since_2021": score(ev, pd.Timestamp("2021-01-01"), fz)},
                preregistered_verdict={"min_forward_gated_trades": 100,
                                       "accept_if": "mean_kept > 0 AND week-block bootstrap 5th pct of kept > 0 AND p_random_kept < 0.05 AND mean_kept > mean_vetoed",
                                       "reject_if": "n_kept >= 100 AND (mean_kept <= 0 OR mean_kept <= mean_vetoed)",
                                       "otherwise": "inconclusive, keep collecting"})
    json.dump(spec, open(J, "w"), indent=1, default=float)
    print("FROZEN at", fz); print(json.dumps(spec["baselines"], indent=1, default=float)); sys.exit()

fr = json.load(open(J)); fz = pd.Timestamp(fr["freeze_ts"])
if fr["code_sha"] != CODE:
    print("WARNING: code changed since freeze:", {k: (fr["code_sha"][k], CODE[k]) for k in CODE if fr["code_sha"][k] != CODE[k]})
sc = score(ev, fz); sc.update(asof=str(pd.Timestamp(last).date()), freeze=str(fz))
print("forward score:", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in sc.items()})
pd.DataFrame([sc]).to_csv(H_CSV, mode="a", header=not os.path.exists(H_CSV), index=False)
need = fr["preregistered_verdict"]["min_forward_gated_trades"]
if sc["n_kept"] < need:
    b = fr["baselines"]["since_2021"]
    print(f"verdict: inconclusive ({sc['n_kept']}/{need} forward gated trades). Baseline since 2021: n_kept={b['n_kept']}, kept mean {b['mean_kept']:.4f}, vetoed mean {b['mean_vetoed']:.4f}.")
else:
    ok = sc["mean_kept"] > 0 and sc.get("boot5_kept", -1) > 0 and sc.get("p_random_kept", 1) < 0.05 and sc["mean_kept"] > sc["mean_vetoed"]
    print("verdict:", "ACCEPT" if ok else ("REJECT" if sc["mean_kept"] <= 0 or sc["mean_kept"] <= sc["mean_vetoed"] else "inconclusive"))
