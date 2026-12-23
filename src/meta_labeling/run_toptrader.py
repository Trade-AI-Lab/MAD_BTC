"""Do the long/short ratios of the top Binance traders carry information on the breakout trades of the 8 original coins? Exploratory test, nothing frozen, no rule changed.
Data: 'metrics' archive (fetch_toptrader.py), last 5-minute record of the 4h bin that closed at the entry; events of the frozen breakout rule (k=12 H=24 zb>2 vol>1.5) of BTC ETH BNB ADA DOT SOL XRP LINK, closing before 2026-02-28.
Four features written before the run (z-score against the 100 previous bins, minimum 60, cut at +-5, as for open interest): ta_lvl = log of the account ratio of top traders; tp_lvl = log of their position ratio;
ta_chg6 and tp_chg6 = change of these logs over 6 bars (24 h). Unlike open interest there is no prior on the sign, so the tests are two-sided.
Test: Spearman correlation with the net return of the trade, permutation p (5000), by-year signs (years with at least 40 trades), tercile means, and the same correlation with the feature lagged one more bar.
Criteria written in advance: 4 features, so the threshold is 0.05 / 4 = 0.0125 (two-sided). 'Signal' = p < 0.0125 AND the sign is the same in every year with at least 40 trades AND the lagged correlation keeps the sign and a p < 0.05.
'Hint' = uncorrected p < 0.05, to be tested on the 50 coins before any use (it would need the same archives for 50 perpetuals). Else 'no information'.
Usage: python run_toptrader.py -> results/toptrader.json"""
import sys, os, json
D0 = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0]]
from core import *
from run_breakout import breakout_events
from scipy.stats import spearmanr
R = f"{D0}/results"; rng = np.random.default_rng(20261224)


def zroll(x, w=100, mp=60):
    m = x.shift(1).rolling(w, min_periods=mp).mean(); s = x.shift(1).rolling(w, min_periods=mp).std(); return (x - m) / s


def feats(a):
    st = pd.read_pickle(f"{ROOT}/data/perp4h_ls/ls-{a}.pkl")["df"]; ts = pd.to_datetime(df_of(a)["open_date"].values); out = {}
    for c in ("ta", "tp"):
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
    t = pd.DataFrame(rows); t = t[t.t_in < pd.Timestamp("2026-02-28")]; names = ["ta_lvl", "tp_lvl", "ta_chg6", "tp_chg6"]; out = dict(n_events=len(t), features={}); thr = 0.05 / 4
    for c in names:
        g = t.dropna(subset=[c, c + "_l1"]).copy(); g[c] = g[c].clip(-5, 5); g[c + "_l1"] = g[c + "_l1"].clip(-5, 5); n = len(g); ret = g.ret.values
        rho = spearmanr(g[c], ret)[0]; perm = np.array([spearmanr(g[c], rng.permutation(ret))[0] for _ in range(5000)]); p = float((np.abs(perm) >= abs(rho)).mean())
        rl = spearmanr(g[c + "_l1"], ret)[0]; pl = float((np.abs(np.array([spearmanr(g[c + "_l1"], rng.permutation(ret))[0] for _ in range(2000)])) >= abs(rl)).mean())
        yrs = {int(y): float(spearmanr(h[c], h.ret)[0]) for y, h in g.groupby(g.t_in.dt.year) if len(h) >= 40}; q = np.quantile(g[c], [1 / 3, 2 / 3]); tr = np.where(g[c] <= q[0], 0, np.where(g[c] <= q[1], 1, 2))
        same = all(np.sign(v) == np.sign(rho) for v in yrs.values())
        verdict = "signal" if (p < thr and same and np.sign(rl) == np.sign(rho) and pl < 0.05) else ("hint" if p < 0.05 else "no information")
        out["features"][c] = dict(n=n, rho=float(rho), p=p, rho_lag1=float(rl), p_lag1=pl, by_year=yrs, tercile_mean_ret=[float(ret[tr == k].mean()) for k in range(3)], tercile_n=[int((tr == k).sum()) for k in range(3)], verdict=verdict)
    out["threshold"] = thr; h = t.dropna(subset=["ta_lvl", "tp_lvl"]); out["corr_ta_tp"] = float(spearmanr(h.ta_lvl, h.tp_lvl)[0])
    json.dump(out, open(f"{R}/toptrader.json", "w"), indent=1); print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
