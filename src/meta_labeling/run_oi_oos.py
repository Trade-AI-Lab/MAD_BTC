"""Out-of-sample test of the open-interest tilt on coins that were NOT in the 50-perpetual sample where the tilt was found (report section 7.5, frozen rule 3).
Data: the 8 original coins (BTC ETH BNB ADA DOT SOL XRP LINK, 4h spot bars from herc_llm, events of the frozen breakout rule k=12 H=24 zb>2 vol>1.5, the rule itself was designed on these coins) and
their open interest from the public archive (fetch_oi_oos.py). None of these coins is among the 50 used to find the tilt.
Feature and cuts are NOT refitted: oi_chg6 as in run_oi_funding.py (24 h log change of open interest, z-score against the 100 previous values, cut at +-5, bin that closed at the entry);
cuts q1 and q2 and the multipliers 1.5 / 1 / 0.5 read from results/frozen_size_oi.json. No logistic model here (the 11 entry features are not built for these coins): the tilt alone is compared with equal weights.
Written before the run. Success = rank correlation (Spearman) between oi_chg6 and the trade net return < 0 with one-sided permutation p < 0.05 AND tilt gain > 0 with week-block bootstrap 5th percentile > 0
(gain = sum((w - mean w) * ret) / n, w = tilt / mean tilt). Weaker = correlation < 0 with p < 0.10 and gain > 0 (consistent, not confirmed). Anything else = not confirmed. Report n and the interval whatever the result; low power is expected (about 300 trades).
Usage: python run_oi_oos.py -> results/oi_oos.json, results/oi_oos_trades.csv"""
import sys, os, json
D0 = os.path.dirname(os.path.abspath(__file__)); sys.argv = [sys.argv[0]]
from core import *
from run_breakout import breakout_events
from scipy.stats import spearmanr
R = f"{D0}/results"; rng = np.random.default_rng(20261223)
fz = json.load(open(f"{R}/frozen_size_oi.json"))["open_interest"]; Q1, Q2, TILT = fz["q1"], fz["q2"], np.array(fz["tilt"])


def zroll(x, w=100, mp=60):
    m = x.shift(1).rolling(w, min_periods=mp).mean(); s = x.shift(1).rolling(w, min_periods=mp).std(); return (x - m) / s


def oi_chg6(a):
    st = pd.read_pickle(f"{ROOT}/data/perp4h_oi/oi-{a}.pkl")["df"]; d = df_of(a); ts = pd.to_datetime(d["open_date"].values)
    s = pd.Series(np.log(st.oi.values), index=pd.to_datetime(st.t.values)).reindex(ts); s.index = range(len(s)); return zroll(s - s.shift(6))


def wk(w, ret, wkid, B=5000):
    g = pd.DataFrame({"d": (w - w.mean()) * ret, "w": wkid}).groupby("w").d.agg(["sum", "count"]); idx = np.arange(len(g))
    return np.array([g["sum"].values[s].sum() / g["count"].values[s].sum() for s in (rng.choice(idx, len(idx)) for _ in range(B))])


def main():
    rows = []
    for a in ASSETS:
        e = breakout_events(a, 12, 24, True); d = df_of(a); z = oi_chg6(a); ts = pd.to_datetime(d["open_date"].values)
        for r in e.itertuples():
            rows.append(dict(asset=a, i_in=r.i_in, t_in=ts[r.i_in], ret=r.ret, z=z.values[r.i_in - 1]))
    t = pd.DataFrame(rows); n_all = len(t); t = t[t.z.notna()].copy(); t["z"] = t.z.clip(-5, 5); t = t[t.t_in < pd.Timestamp("2026-02-28")].sort_values("t_in").reset_index(drop=True)
    n = len(t); ret = t.ret.values; z = t.z.values; tier = np.where(z <= Q1, 0, np.where(z <= Q2, 1, 2)); w = TILT[tier]; w = w / w.mean()
    rho, _ = spearmanr(z, ret); perm = np.array([spearmanr(z, rng.permutation(ret))[0] for _ in range(5000)]); p_rho = float((perm <= rho).mean())
    gain = float(((w - w.mean()) * ret).sum() / n); bs = wk(w, ret, t.t_in.dt.to_period("W").astype(str).values); b5 = float(np.percentile(bs, 5)); pw = float((bs <= 0).mean())
    pm = np.array([((rng.permutation(w) - w.mean()) * ret).sum() / n for _ in range(5000)]); p_sh = float((pm >= gain).mean())
    yrs = {}
    for y, g in t.groupby(t.t_in.dt.year):
        if len(g) >= 15: yrs[int(y)] = dict(n=len(g), rho=float(spearmanr(g.z, g.ret)[0]))
    ter = {k: dict(n=int((tier == k).sum()), mean_ret=float(ret[tier == k].mean())) for k in range(3)}
    ok = (rho < 0 and p_rho < 0.05 and gain > 0 and b5 > 0); weak = (rho < 0 and p_rho < 0.10 and gain > 0)
    out = dict(n_events_total=n_all, n=n, first=str(t.t_in.min()), last=str(t.t_in.max()), by_asset=t.groupby("asset").size().to_dict(), rho=float(rho), p_rho=p_rho, gain=gain, boot5=b5, p_week=pw, p_shuffle=p_sh, mean_ret_equal=float(ret.mean()), mean_ret_tilt=float((w * ret).sum() / w.sum()),
               terciles=ter, by_year=yrs, cuts=dict(q1=Q1, q2=Q2), verdict="confirmed" if ok else ("consistent, not confirmed" if weak else "not confirmed"))
    json.dump(out, open(f"{R}/oi_oos.json", "w"), indent=1); t.assign(w=w, tier=tier).to_csv(f"{R}/oi_oos_trades.csv", index=False); print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
