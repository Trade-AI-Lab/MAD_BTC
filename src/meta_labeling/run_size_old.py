"""
Idea 11 - PRE-REGISTRATION (written 2026-12-25, before any computation of p or of the weights on these trades).
This header is the pre-registration: the code added below it later must not change it.

QUESTION: does the FROZEN sizing rule 1 (results/frozen_size.json, fixed 2026-12-23 on 1 657 trades of the 50 perpetuals, 2020-2026) rank the
breakout trades of a PERIOD never used (2017-01 to 2019-08), on other exchanges? Idea 10 tested new coins at the same dates as the training
trades; this tests a new period, new venues and, in part, new coins.
  rule 1: w1 = clip(p / base_rate, 0, 2), p = logistic model on the 11 entry features of run_size_pit.feat_table (OHLCV only), no refit;
          scaler, coefficients, intercept and base rate read from the JSON file. The model was fitted on the label ret > 0.

TRADES (unchanged, no new download):
 A (PRIMARY) Bitfinex, Coinbase, Bitstamp, 2017-01-01 to 2019-08-31: run_old_venues.load_venues / choice / events + btc_gate, as in idea 03;
   must equal results/old_venues_trades.csv (373 trades, 33 coins).
 B (secondary, not a criterion) Binance spot 2018-01-01 to 2019-08-31: run_spot_old.eligibility / events + btc_gate; must equal
   results/spot_old_trades.csv (197 trades). B is not independent of A (190 trades of A are on coins of B during B's period) and is never pooled with A.
 Features at the entry bar i_in on the rows of each series (bars without trade are absent, as for the events), with run_size_pit.feat_table,
 the function of idea 10, unchanged. sigma (rule 2) with run_size_pit.sigma_at.

PRE-REGISTERED CRITERIA, on A:
 C1 (main, ranking): rho = Spearman correlation of p and the net trade return. Week-block bootstrap (2 000 draws of the weeks of the entry time,
    rho recomputed on each draw) and shuffle p = share of 2 000 permutations of p with Spearman >= rho. 'confirmed' if rho > 0 AND bootstrap
    5th percentile > 0 AND shuffle p < 0.05; 'rejected' if rho <= 0; 'inconclusive' otherwise.
 C2 (money gain): g1 = sum((w1 - mean w1) * ret) / n, week-block bootstrap of the mean of (w1 - mean w1) * ret (stats_common.boot_mean) and
    weight shuffle (2 000) as in idea 10. Same three outcomes with g1 in place of rho.
 Missing values: trades with a missing feature are excluded and counted; if more than 10 % of A trades are excluded, both verdicts are
    'inconclusive (coverage)'.
 Seed 20261229.

REPORTED, NOT CRITERIA: the same numbers on B, on A 2017 alone and on A 2018-2019; AUC of p for ret > 0; win rate and mean return by fifth of p;
 mean and sd of p and w1, base rate of A; rule 2 (w2 = w1 * clip(sigma_median / sigma, 0, 2) / scale_c, results/frozen_size_vol.json) gain and
 shuffle p; equal-weight 4h portfolio over the eligible coins of A (as run_old_venues.portfolios, each trade scaled by its weight divided by the
 mean weight, so the mean exposure is the same) for equal weight, rule 1 and rule 2: Sharpe and the curves (results/size_old_curves.csv).

POWER (estimate, written before the run; the trade returns are known from idea 03, p is not): n = 373, sd of A returns 24.6 points (B 15.2).
 C1: SE(rho) about 0.052 (iid) to 0.062 (week clusters, x1.2). A true rho of 0.124 (Spearman on the NEW coins, idea 10) is detected with
    probability 0.64 to 0.77; a true 0.08 (Pearson corr 0.086 of the 50-perp walk-forward) with 0.36 to 0.46 (one-sided 5 %).
 C2: with sd(w1) 0.17 and corr 0.082 (idea 10), expected g1 = 0.082 x 0.17 x 24.6 = 0.34 point; SE 0.22 to 0.41 point -> probability 0.21 to 0.46.
 So C2 'inconclusive' is the most likely outcome even if the rule works; an inconclusive C2 is no evidence against the rule.

READING WRITTEN NOW: C1 confirmed -> the model's ranking holds in a period and on venues never used, not only on new coins at the training dates.
 C1 rejected -> the ranking seen on new coins does not carry to 2017-2019. 2017 dominates A (124 trades at +10.7 % per trade); the 2018-2019
 split is reported so the reader can see whether the result depends on 2017. Nothing is frozen or changed by this study; the forward test of
 frozen_size.py stays the decision test.
Usage: python run_size_old.py  -> results/size_old.json, results/size_old_trades.csv, results/size_old_curves.csv
"""
# ---------------------------------------------------------------- analysis (written after the header, before the first run)
import json
import numpy as np, pandas as pd
from scipy.stats import rankdata
import run_old_venues as ov
import run_spot_old as so
from run_size_pit import feat_table, sigma_at, weights, gain, TAB
from stats_common import boot_mean, sharpe, _draws
from core import FEE, BPY, ROOT
OUT = f"{ROOT}/src/meta_labeling/results"; SEED = 20261229; B = 2000


def add_features(ev, frames):
    """frames: asset -> DataFrame whose rows i_in index (the same frames the events were computed on)"""
    X = np.full((len(ev), len(TAB)), np.nan); sg = np.full(len(ev), np.nan)
    for a, ix in ev.groupby("asset").groups.items():
        d = frames[a]; F = feat_table(d).values; ii = ev.loc[ix, "i_in"].values; X[ix] = F[ii]; sg[ix] = [sigma_at(d, i) for i in ii]
    ev = ev.copy(); ev[TAB] = X; ev["sigma"] = sg; return ev


def spear(x, y): return float(np.corrcoef(rankdata(x), rankdata(y))[0, 1])


def boot_spear(t, x, y, rng):
    wk = pd.DatetimeIndex(t).to_period("W"); groups = [np.flatnonzero(wk == w) for w in wk.unique()]; out = []
    for i in _draws(rng, len(groups), B):
        k = np.concatenate([groups[j] for j in i])
        if len(k) > 10: out.append(spear(x[k], y[k]))
    return np.nanpercentile(out, [5, 95])


def auc(p, win):
    r = rankdata(p); n1 = win.sum(); n0 = len(win) - n1; return float((r[win].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def score(t, rng):
    r = t.ret.values; p = t.p.values; n = len(r); out = dict(n=n, coins=int(t.coin.nunique()), mean_pct=100 * r.mean(), win=float((r > 0).mean()),
                                                             mean_p=float(p.mean()), auc=auc(p, r > 0))
    rho = spear(p, r); lo, hi = boot_spear(t.t_in, p, r, rng); rr = rankdata(r); rp = rankdata(p)
    perm = np.array([np.corrcoef(rng.permutation(rp), rr)[0, 1] for _ in range(B)])
    out.update(rho=rho, rho_boot5=lo, rho_boot95=hi, rho_p_shuffle=float((perm >= rho).mean()))
    for k in ("w1", "w2"):
        m = ~np.isnan(t[k].values); w = t[k].values[m]; r = t.ret.values[m]; n = len(r)      # w2 needs sigma; rho and w1 use every trade
        lo, md, hi = boot_mean(t.t_in[m], (w - w.mean()) * r, B, rng)
        pm = np.array([(rng.permutation(w) * r).sum() / n for _ in range(B)])
        out.update({f"g_{k}": 100 * gain(w, r), f"boot5_{k}": 100 * lo, f"boot95_{k}": 100 * hi, f"p_shuffle_{k}": float((pm >= (w * r).sum() / n).mean()),
                    f"mean_{k}": float(w.mean()), f"sd_{k}": float(w.std())})
    out["n"] = len(t)
    return out


def verdict(G, key, lo, ps):
    return "confirmed" if (G[key] > 0 and G[lo] > 0 and G[ps] < 0.05) else ("rejected" if G[key] <= 0 else "inconclusive")


def fifths(t):
    q = pd.qcut(t.p.rank(method="first"), 5, labels=False)
    return [dict(fifth=int(i) + 1, n=int(len(e)), p=float(e.p.mean()), win=float((e.ret > 0).mean()), mean_pct=100 * float(e.ret.mean())) for i, e in t.groupby(q)]


def portfolio_w(S, ch, ev, w):
    """as run_old_venues.portfolios (strategy part), each trade's bar returns and fees scaled by its weight"""
    ret, mask = {}, {}; ev = ev.assign(w=w)
    for (v, c), d in S.items():
        o = d.open.values; ix = pd.DatetimeIndex(d.open_date); r = np.zeros(len(d)); e = ev[ev.asset == f"{c}@{v}"]
        for i0, i1, wi in zip(e.i_in, e.i_out, e.w): r[i0:i1] = wi * (o[i0 + 1:i1 + 1] / o[i0:i1] - 1); r[i0] -= wi * FEE; r[i1 - 1] -= wi * FEE
        k = f"{c}@{v}"; ret[k] = pd.Series(r, index=ix).reindex(ov.GRID); mask[k] = pd.Series(ov.chosen(ch, v, c, ov.GRID), index=ov.GRID)
    R, M = pd.DataFrame(ret), pd.DataFrame(mask); keep = (ov.GRID >= ov.T0) & (ov.GRID < ov.T1); R, M = R[keep], M[keep]
    den = M.sum(axis=1).replace(0, np.nan); return (R.where(M & R.notna(), 0.0).sum(axis=1) / den).dropna()


def main():
    rng = np.random.default_rng(SEED); pd.set_option("display.width", 250)
    # A: other venues, exactly as run_old_venues.main
    S = ov.load_venues(); ch, ne = ov.choice(S); A = ov.events(S, ch); A["btc50"] = ov.btc_gate(S, A); A = A.dropna(subset=["btc50"]).reset_index(drop=True)
    ref = pd.read_csv(f"{OUT}/old_venues_trades.csv")
    assert len(A) == len(ref) and (A.asset.values == ref.asset.values).all() and (A.i_in.values == ref.i_in.values).all() and np.allclose(A.ret.values, ref.ret.values), "A differs from old_venues_trades.csv"
    A = add_features(A, {f"{c}@{v}": d for (v, c), d in S.items()})
    # B: Binance spot, exactly as run_spot_old.main
    Bt = so.events(so.eligibility()); Bt["btc50"] = so.btc_gate(Bt); Bt = Bt.dropna(subset=["btc50"]).reset_index(drop=True)
    refb = pd.read_csv(f"{OUT}/spot_old_trades.csv")
    assert len(Bt) == len(refb) and (Bt.asset.values == refb.asset.values).all() and (Bt.i_in.values == refb.i_in.values).all() and np.allclose(Bt.ret.values, refb.ret.values), "B differs from spot_old_trades.csv"
    Bt = add_features(Bt, so.D); Bt["coin"] = Bt.asset.str.replace("USDT", ""); Bt["venue"] = "binance"
    excl = {}
    for nm, e in (("A", A), ("B", Bt)):
        ok = ~e[TAB].isna().any(axis=1); excl[nm] = dict(n=int((~ok).sum()), share=float((~ok).mean()), no_sigma=int(e.sigma.isna().sum()))
    A = A[~A[TAB].isna().any(axis=1)].reset_index(drop=True); Bt = Bt[~Bt[TAB].isna().any(axis=1)].reset_index(drop=True)
    for e in (A, Bt): e["p"], e["w1"], e["w2"] = weights(e[TAB].values, e.sigma.values)
    a17 = A[A.t_in < "2018-01-01"].reset_index(drop=True); a1819 = A[A.t_in >= "2018-01-01"].reset_index(drop=True)
    res = {}
    for nm, e in (("A", A), ("A_2017", a17), ("A_2018_2019", a1819), ("B", Bt)):
        res[nm] = score(e, rng); res[nm]["n_w2"] = int(e.w2.notna().sum())
    G = res["A"]; cov_ok = excl["A"]["share"] <= 0.10
    c1 = verdict(G, "rho", "rho_boot5", "rho_p_shuffle"); c2 = verdict(G, "g_w1", "boot5_w1", "p_shuffle_w1")
    if not cov_ok: c1 = c2 = "inconclusive (coverage)"
    # portfolio of A: equal weight, rule 1, rule 2 (weights divided by their mean weight)
    port, curves = {}, {}
    for k in ("eq", "w1", "w2"):
        w = np.ones(len(A)) if k == "eq" else A[k].fillna(A[k].mean()).values / A[k].mean()
        pr = portfolio_w(S, ch, A, w); curves[k] = pr
        port[k] = dict(sharpe=sharpe(pr, BPY), sharpe_2018_2019=sharpe(pr[pr.index >= "2018-01-01"], BPY), final=float((1 + pr).prod()))
    C = pd.DataFrame(curves); C.index.name = "time"; C.to_csv(f"{OUT}/size_old_curves.csv")
    out = dict(seed=SEED, n=dict(A=len(A), B=len(Bt)), excluded=excl, groups=res, fifths=dict(A=fifths(A), B=fifths(Bt)), portfolio_A=port,
               verdict=dict(C1_rank=c1, C2_gain=c2))
    json.dump(out, open(f"{OUT}/size_old.json", "w"), indent=1, default=float)
    cols = ["venue", "coin", "asset", "t_in", "i_in", "i_out", "ret", "btc50", "sigma"] + TAB + ["p", "w1", "w2"]
    pd.concat([A.assign(set="A")[["set"] + cols], Bt.assign(set="B")[["set"] + cols]]).to_csv(f"{OUT}/size_old_trades.csv", index=False)
    print(f"A {len(A)} trades, B {len(Bt)}; excluded {excl}")
    print(pd.DataFrame(res).T.round(3).to_string()); print(pd.DataFrame(out["fifths"]["A"]).round(3).to_string(index=False))
    print(pd.DataFrame(out["fifths"]["B"]).round(3).to_string(index=False)); print(pd.DataFrame(port).T.round(2).to_string())
    print("VERDICT", out["verdict"])


if __name__ == "__main__": main()
