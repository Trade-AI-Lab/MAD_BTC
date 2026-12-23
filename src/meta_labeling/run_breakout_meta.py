"""
Meta-labeling of the breakout events (primary rule: no ML in the entry; the model only vetoes). Walk-forward, pooled over 8 coins.
Primary rules (2): green k12/H24 no volume, and frozen k12/H24 + volume. Models (3): logistic, gradient boosting, small neural net (sklearn MLP, 5-seed average;
torch is not installed, 770 events cannot support a deep sequence model anyway). One fixed keep rule: keep if P(win) >= base rate of the training events.
Features at entry only: zb, zb(t-2), volume ratio, realised-vol ratio, 1/6/24-bar returns, ADX, hour, plus the last 24 one-bar returns / sigma (sequence for the net).
Walk-forward: yearly test blocks from 2021; train = events whose exit + 2 days < block start. Trials counted for DSR: 2 primaries x 3 models = 6.
Controls: unfiltered events, random veto with the same number kept (2000 draws, p-value on mean net per trade).
"""
import warnings; warnings.filterwarnings("ignore")
from core import *
from run_meta import features
from run_breakout import breakout_events
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline

rng = np.random.default_rng(11); K, SEQ = 12, 24
TAB = ["zb", "zb2", "vol_ratio", "rv_ratio", "rv_rel", "ret_1", "ret_6", "ret_24", "adx", "hr_sin", "hr_cos"]


def build(vol):
    parts = []
    for a in ASSETS:
        d = df_of(a); ev = breakout_events(a, K, 24, vol)
        f = features(d, pd.Series(np.nan, index=d.index))
        c = np.log(d["close"].values); r1 = pd.Series(np.diff(c, prepend=np.nan)); sig = r1.rolling(100).std()
        zb = pd.Series(np.nan, index=d.index); zb.iloc[K:] = (c[K:] - c[:-K]) / (sig.values[K:] * np.sqrt(K))
        f["zb"] = zb.shift(1); f["zb2"] = zb.shift(2)
        seq = pd.concat({f"s{i}": (r1 / sig.shift(1)).shift(i + 1) for i in range(SEQ)}, axis=1)
        X = pd.concat([f[TAB], seq], axis=1).iloc[ev["i_in"].values].reset_index(drop=True)
        ev = ev.reset_index(drop=True); ev["asset"] = a; ev["t_in"] = d["open_date"].values[ev["i_in"].values]; ev["t_out"] = d["open_date"].values[ev["i_out"].values]
        parts.append(pd.concat([ev, X], axis=1))
    return pd.concat(parts).sort_values("t_in").reset_index(drop=True).dropna()


def models():
    return {"logit": lambda s: make_pipeline(StandardScaler(), LogisticRegression(C=0.1, max_iter=500)),
            "gboost": lambda s: HistGradientBoostingClassifier(max_depth=3, learning_rate=0.05, max_iter=100, min_samples_leaf=20, random_state=s),
            "mlp": lambda s: make_pipeline(StandardScaler(), MLPClassifier((32, 16), alpha=1e-1, early_stopping=True, validation_fraction=0.2, n_iter_no_change=15, max_iter=300, random_state=s))}


def walk(ev, name, first="2021-01-01"):
    cols = TAB + [f"s{i}" for i in range(SEQ)]; keep = pd.Series(False, index=ev.index); tested = pd.Series(False, index=ev.index)
    edges = list(pd.date_range(first, "2026-12-31", freq="YS")) + [pd.Timestamp("2027-01-01")]
    for t0, t1 in zip(edges[:-1], edges[1:]):
        tr = ev[ev["t_out"] + EMBARGO < t0.to_datetime64()]; te = ev[(ev["t_in"] >= t0.to_datetime64()) & (ev["t_in"] < t1.to_datetime64())]
        if len(tr) < 100 or len(te) == 0 or (tr.ret > 0).nunique() < 2: continue
        y = (tr.ret > 0).astype(int).values; cols_m = TAB if name == "logit" else cols
        ps = np.mean([models()[name](s).fit(tr[cols_m].values, y).predict_proba(te[cols_m].values)[:, 1] for s in (range(5) if name == "mlp" else [0])], axis=0)
        keep[te.index] = ps >= y.mean(); tested[te.index] = True
    return keep, tested


if __name__ == "__main__":
    out = []
    for pname, vol in (("green", False), ("frozen", True)):
        ev = build(vol)
        for mname in ("logit", "gboost", "mlp"):
            keep, tested = walk(ev, mname); t = ev[tested]; k = t[keep[tested]]
            perm = np.array([rng.choice(t.ret.values, len(k), replace=False).mean() for _ in range(2000)])
            curves = lambda e: pd.concat([curve(a, e[e.asset == a]).ret for a in ASSETS], axis=1).mean(axis=1)
            ra, rk = curves(t), curves(k); lo = pd.Timestamp("2021-01-01"); ra, rk = ra[pd.to_datetime(ra.index) >= lo], rk[pd.to_datetime(rk.index) >= lo]
            out.append(dict(primary=pname, model=mname, n_all=len(t), n_kept=len(k), mean_all=t.ret.mean(), mean_kept=k.ret.mean(), win_all=(t.ret > 0).mean(), win_kept=(k.ret > 0).mean(),
                            p_random=(perm >= k.ret.mean()).mean(), sharpe_all=stats(ra)["sharpe"], sharpe_kept=stats(rk)["sharpe"], dd_all=stats(ra)["maxdd"], dd_kept=stats(rk)["maxdd"],
                            dsr6_kept=weekly_dsr(rk, 6)))
    r = pd.DataFrame(out); pd.set_option("display.width", 250); print(r.round(3).to_string(index=False)); r.to_csv(f"{ROOT}/src/meta_labeling/results/breakout_meta.csv", index=False)
