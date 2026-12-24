"""
Volume-weighted version of the survivorship-free breakout portfolio (follow-up of run_pit_universe.py, same trades, same point-in-time top 50 by volume, nothing refitted).
Question (asked by the user): instead of equal weight on the 50 eligible coins, weight each coin by its liquidity, as a cap-weighted index fund would (market capitalisation on each date is not in
the data, so the proxy is the mean quote volume of the 180 bars before the month, the same number that ranks the coins).

PRE-REGISTERED (written before the first run; 3 weightings, no other variant will be run):
 EW   : weight 1/50 per eligible coin (the portfolio of run_pit_universe.py; fraction not invested is cash, bar return 0).
 VW   : weight proportional to the 180-bar mean quote volume among the eligible coins of the month (weights sum to 1).
 SQRT : weight proportional to the square root of that volume (compromise between EW and VW).
 V1 verdict : 'helps' if the Sharpe of VW minus the Sharpe of EW has a week-block bootstrap 5th percentile > 0 (2000 resamples of whole weeks, paired); 'no gain' otherwise. Same test reported for SQRT.
 V2 (rank information): Spearman correlation, over all trades, between the net return of the trade and the log of the coin's 180-bar mean quote volume at the start of its month; permutation p (2000), the
      check is 'volume carries information' if p < 0.05. Also reported: the trade-level mean weighted by volume against the plain mean (week-block 90 % interval of the difference).
 Reported, not criteria: CAGR, max drawdown, Sharpe 2022+, average share of the two largest weights, share of the weight on coins that are dead today.
 Costs: fee 0.1 %/side as in the frozen rule; market impact is not modelled (it would favour VW, whose weight sits on the most liquid coins).
"""
import json, sys
from run_pit_universe import *
from run_pit_universe import D, syms, status, END, MONTHS, NB, TOPN, OUT

rng2 = np.random.default_rng(20261227)


def month_volume():
    """month x coin: 180-bar mean quote volume before the month start, NaN if not eligible (same rule as eligibility())"""
    q = pd.DataFrame({s: d.set_index("open_date").qvol for s, d in D.items()}).sort_index(); rows = {}
    for m in MONTHS:
        hist = q[q.index < m.start_time].tail(NB); ok = hist.notna().sum() >= NB - 6; v = hist.mean().where(ok); rows[m] = v.where(v.rank(ascending=False) <= TOPN)
    return pd.DataFrame(rows).T


def bar_returns(ev):
    cols = {}
    for s, e in ev.groupby("asset"):
        d = D[s]; o = d.open.values; r = np.zeros(len(d)); ix = pd.DatetimeIndex(d.open_date)
        for i0, i1 in zip(e.i_in, e.i_out):
            r[i0:i1] = o[i0 + 1:i1 + 1] / o[i0:i1] - 1; r[i0] -= FEE; r[i1 - 1] -= FEE
        cols[s] = pd.Series(r, index=ix)
    P = pd.DataFrame(cols).sort_index(); return P[P.index >= "2020-02-01"]


def weighted_portfolio(P, MV, power):
    """MV: month x coin volume (NaN = not eligible). power 0 = equal weight, 1 = volume, 0.5 = square root."""
    per = P.index.to_period("M"); W = MV.reindex(per).values; W = np.where(np.isnan(W), 0.0, np.where(W > 0, W, 0.0) ** power if power else (~np.isnan(W)).astype(float))
    cols = [c for c in MV.columns]; Wd = pd.DataFrame(W, index=P.index, columns=cols); Wd = Wd.div(Wd.sum(axis=1).replace(0, np.nan), axis=0)
    Pr = P.reindex(columns=cols).fillna(0.0)
    r = (Wd.fillna(0.0) * Pr).sum(axis=1); r = r[Wd.sum(axis=1) > 0.5]
    return r, Wd


def sharpe(r): return r.mean() / r.std() * np.sqrt(BPY)


def paired_boot(a, b, B=2000):
    """week-block bootstrap of Sharpe(a) - Sharpe(b) on aligned 4h returns"""
    df = pd.concat([a, b], axis=1, keys=["a", "b"]).dropna(); w = df.index.to_period("W")
    g = df.assign(a2=df.a ** 2, b2=df.b ** 2, n=1.0).groupby(w).sum(); M = g[["n", "a", "a2", "b", "b2"]].values; idx = np.arange(len(M)); out = []
    for _ in range(B):
        t = M[rng2.choice(idx, len(idx))].sum(axis=0); n = t[0]
        sa = (t[1] / n) / np.sqrt(t[2] / n - (t[1] / n) ** 2); sb = (t[3] / n) / np.sqrt(t[4] / n - (t[3] / n) ** 2); out.append((sa - sb) * np.sqrt(BPY))
    return np.percentile(out, [5, 50, 95])


def stats_of(r):
    eq = (1 + r).cumprod(); return dict(sharpe=sharpe(r), sharpe22=sharpe(r[r.index >= "2022-01-01"]), cagr=eq.iloc[-1] ** (BPY / len(r)) - 1, maxdd=float((eq / eq.cummax() - 1).min()))


def main():
    ev, el = events(); MV = month_volume(); assert (MV.notna() == el.reindex(MV.index)[MV.columns]).all().all()
    P = bar_returns(ev)
    out, series = {}, {}
    for name, pw in (("EW", 0), ("VW", 1), ("SQRT", 0.5)):
        r, Wd = weighted_portfolio(P, MV, pw); series[name] = r; st = stats_of(r)
        top2 = Wd.apply(lambda x: x.nlargest(2).sum(), axis=1).mean(); dead = (Wd[[s for s in Wd.columns if status[s] == "DEAD"]].sum(axis=1)).mean()
        st.update(top2_share=float(top2), dead_weight=float(dead), n_bars=len(r)); out[name] = st
        print(f"{name:5s} Sharpe {st['sharpe']:.2f} (2022+ {st['sharpe22']:.2f}) CAGR {st['cagr']:.3f} maxDD {st['maxdd']:.2f} top-2 weight {top2:.2f} dead-coin weight {dead:.3f}")
    for name in ("VW", "SQRT"):
        lo, md, hi = paired_boot(series[name], series["EW"]); out[name]["diff_boot"] = [lo, md, hi]; out[name]["diff"] = sharpe(series[name]) - sharpe(series["EW"])
        print(f"{name} - EW Sharpe difference {out[name]['diff']:+.2f}, bootstrap 90 % [{lo:+.2f}, {hi:+.2f}] (5th pct > 0 -> helps: {lo > 0})")
    # V2: does volume carry information about the trade return?
    v = np.array([MV.loc[p, a] for p, a in zip(ev.t_in.dt.to_period("M"), ev.asset)]); ev["lv"] = np.log(v)
    from scipy.stats import spearmanr
    rho = spearmanr(ev.lv, ev.ret).statistic; perm = np.array([spearmanr(ev.lv.values, rng2.permutation(ev.ret.values)).statistic for _ in range(2000)]); pval = float((np.abs(perm) >= abs(rho)).mean())
    print(f"V2 Spearman(log volume, trade return) = {rho:+.3f}, permutation p {pval:.3f}, n {len(ev)}")
    # trade-level mean weighted by volume vs plain mean (week-block bootstrap of the difference)
    w = np.exp(ev.lv.values); wk_ = ev.t_in.dt.to_period("W"); g = pd.DataFrame(dict(n=1.0, r=ev.ret.values, w=w, wr=w * ev.ret.values)).groupby(wk_.values).sum(); M = g.values; idx = np.arange(len(M)); dd = []
    for _ in range(2000):
        t = M[rng2.choice(idx, len(idx))].sum(axis=0); dd.append(t[3] / t[2] - t[1] / t[0])
    vwm, pm = float((w * ev.ret.values).sum() / w.sum()), float(ev.ret.mean()); d5, d95 = np.percentile(dd, [5, 95])
    print(f"trade-level mean: plain {100*pm:.2f} %, volume-weighted {100*vwm:.2f} %, difference 90 % [{100*d5:.2f}, {100*d95:.2f}] pts")
    verdict = "helps" if out["VW"]["diff_boot"][0] > 0 else "no gain"
    print(f"V1 verdict (VW vs EW): {verdict}; V2 information: {pval < 0.05}")
    json.dump(dict(weightings=out, spearman=dict(rho=float(rho), p=pval, n=len(ev)), trade_level=dict(plain_pct=100 * pm, vw_pct=100 * vwm, diff5=100 * d5, diff95=100 * d95), verdict=verdict, info=bool(pval < 0.05)),
              open(f"{OUT}/pit_volweight.json", "w"), indent=1, default=float)
    pd.DataFrame(series).to_csv(f"{OUT}/pit_volweight_series.csv")


if __name__ == "__main__": main()
