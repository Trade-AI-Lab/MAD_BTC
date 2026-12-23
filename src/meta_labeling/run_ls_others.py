"""Do the all-accounts long/short ratio and the taker long/short volume ratio carry information on the breakout trades of the 8 original coins? Exploratory test, nothing frozen, no rule changed.
Data: same 'metrics' archive as run_toptrader.py, already stored in data/perp4h_ls (no download): ga = count_long_short_ratio (all accounts), tk = sum_taker_long_short_vol_ratio (taker volume); last 5-minute record of the 4h bin that closed at the entry.
Events of the frozen breakout rule (k=12 H=24 zb>2 vol>1.5) of BTC ETH BNB ADA DOT SOL XRP LINK, all events for which the features exist (same cut as run_toptrader.py: closing before 2026-02-28, for comparability).
Four features written before the run (z-score against the 100 previous bins, minimum 60, cut at +-5): ga_lvl = log of the all-accounts ratio; tk_lvl = log of the taker ratio; ga_chg6 and tk_chg6 = change of these logs over 6 bars (24 h). No prior on the sign: two-sided tests.
Test: Spearman correlation with the net return, permutation p (5000), by-year signs (years with at least 40 trades), tercile means, same correlation with the feature lagged one more bar.
Criteria written in advance: 4 features, threshold 0.05 / 4 = 0.0125 (two-sided). 'Signal' = p < 0.0125 AND same sign in every year with at least 40 trades AND lagged correlation keeps the sign with p < 0.05. 'Hint' = uncorrected p < 0.05 (would need the 50 coins before any use). Else 'no information'.
Usage: python run_ls_others.py -> results/ls_others.json"""

import sys, os, json
D0 = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0]]
from core import *
from run_breakout import breakout_events
from scipy.stats import spearmanr
R = f"{D0}/results"; rng = np.random.default_rng(20261225)


def zroll(x, w=100, mp=60):
    m = x.shift(1).rolling(w, min_periods=mp).mean(); s = x.shift(1).rolling(w, min_periods=mp).std(); return (x - m) / s


def feats(a):
    st = pd.read_pickle(f"{ROOT}/data/perp4h_ls/ls-{a}.pkl")["df"]; ts = pd.to_datetime(df_of(a)["open_date"].values); out = {}
    for c in ("ga", "tk"):
        s = pd.Series(np.log(st[c].astype(float).values), index=pd.to_datetime(st.t.values)).reindex(ts); s.index = range(len(s)); s = s.replace([np.inf, -np.inf], np.nan)
        out[c + "_lvl"] = zroll(s); out[c + "_chg6"] = zroll(s - s.shift(6))
    return pd.DataFrame(out)


def main():
    rows = []
    for a in ASSETS:
        e = breakout_events(a, 12, 24, True); ts = pd.to_datetime(df_of(a)["open_date"].values); F = feats(a)
        for r in e.itertuples():
            d = dict(asset=a, t_in=ts[r.i_in], ret=r.ret)
            for c in F.columns: d[c] = F[c].values[r.i_in - 1]; d[c + "_l1"] = F[c].values[r.i_in - 2]
            rows.append(d)
    t = pd.DataFrame(rows); t = t[t.t_in < pd.Timestamp("2026-02-28")]; names = ["ga_lvl", "tk_lvl", "ga_chg6", "tk_chg6"]; out = dict(n_events=len(t), features={}); thr = 0.05 / 4
    for c in names:
        g = t.dropna(subset=[c, c + "_l1"]).copy(); g[c] = g[c].clip(-5, 5); g[c + "_l1"] = g[c + "_l1"].clip(-5, 5); n = len(g); ret = g.ret.values
        rho = spearmanr(g[c], ret)[0]; perm = np.array([spearmanr(g[c], rng.permutation(ret))[0] for _ in range(5000)]); p = float((np.abs(perm) >= abs(rho)).mean())
        rl = spearmanr(g[c + "_l1"], ret)[0]; pl = float((np.abs(np.array([spearmanr(g[c + "_l1"], rng.permutation(ret))[0] for _ in range(2000)])) >= abs(rl)).mean())
        yrs = {int(y): float(spearmanr(h[c], h.ret)[0]) for y, h in g.groupby(g.t_in.dt.year) if len(h) >= 40}; q = np.quantile(g[c], [1 / 3, 2 / 3]); tr = np.where(g[c] <= q[0], 0, np.where(g[c] <= q[1], 1, 2))
        same = all(np.sign(v) == np.sign(rho) for v in yrs.values())
        verdict = "signal" if (p < thr and same and np.sign(rl) == np.sign(rho) and pl < 0.05) else ("hint" if p < 0.05 else "no information")
        out["features"][c] = dict(n=n, rho=float(rho), p=p, rho_lag1=float(rl), p_lag1=pl, by_year=yrs, tercile_mean_ret=[float(ret[tr == k].mean()) for k in range(3)], tercile_n=[int((tr == k).sum()) for k in range(3)], verdict=verdict)
    out["threshold"] = thr; h = t.dropna(subset=["ga_lvl", "tk_lvl"]); out["corr_ga_tk"] = float(spearmanr(h.ga_lvl, h.tk_lvl)[0])
    json.dump(out, open(f"{R}/ls_others.json", "w"), indent=1); print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
