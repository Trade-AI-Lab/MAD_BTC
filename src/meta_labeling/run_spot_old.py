"""
The FROZEN breakout rule (k=12, H=24, zb>2.0 first cross, volume spike >1.5x mean50, long, 0.1 %/side, one position per coin; events from run_breakout.breakout_events, unchanged)
on a period never used in this project: Binance SPOT USDT pairs, 4h bars, 2018-01-01 to 2019-08-31 (data/spot_old, built by fetch_spot_old.py; delisted pairs that the archive keeps are included).
All earlier tests start in 2019-09 or later and use perpetuals (spot is not perpetual: no funding, thinner volume, so the numbers are not strictly comparable). 2018 is a bear market (BTC about -73 %).
Nothing is refitted. Written before any result:

POINT-IN-TIME UNIVERSE: at the first bar of each month a coin is eligible if it has >= 174 non-missing 4h bars among the 180 bars before that bar and ranks in the top TOPN = 20 by mean quote volume of
those 180 bars (the universe is small in 2018: months with fewer than 20 eligible coins use all of them; the number is reported). A trade is kept if its entry bar is in an eligible month of its coin.

PRE-REGISTERED CRITERIA:
 N  enough trades:  ALL trades >= 200, else the verdict is 'inconclusive'.
 S1 survives:       ALL mean net per trade > 0 AND week-block bootstrap 5th percentile of the mean > 0.
 S2 beats chance:   random-entry control: for each coin, the same number of trades is drawn among its eligible bars (24-bar hold, same fee), 2000 draws pooled; observed mean above the 95th percentile (p < 0.05).
                    This control removes the drift of a falling market, which a long-only rule would otherwise suffer from.
 S3 gate:           frozen BTC > SMA50d (300 bars) gate: kept minus blocked mean, week-block bootstrap 5th percentile > 0 confirms.
 Verdict: 'confirmed' if S1 and S2; 'weakened' if S1 only or S2 only; 'not confirmed' otherwise ('inconclusive' if N fails). S3 is reported whatever happens. Nothing is frozen by this study.
Reported, not criteria: by half-year, number of eligible coins per month, equal-weight portfolio Sharpe against an equal-weight hold of the eligible coins, share of trades on the 3 busiest coins.
"""
import sys, glob, os, json
from core import *
import core
from run_breakout import breakout_events
SP = f"{ROOT}/data/spot_old"; OUT = f"{ROOT}/src/meta_labeling/results"; TOPN, NB = 20, 180
T0, T1 = pd.Timestamp("2018-01-01"), pd.Timestamp("2019-09-01")
rng = np.random.default_rng(20261228)
D = {}
for f in sorted(glob.glob(f"{SP}/spot-*-4h.pkl")):
    s = os.path.basename(f).split("-")[1]; d = pd.read_pickle(f).sort_values("open_date").reset_index(drop=True); d = d[d.open_date < T1].reset_index(drop=True)
    if len(d) > 300: D[s] = d; core._dfs["S_" + s] = d
MONTHS = pd.period_range(T0.to_period("M"), (T1 - pd.Timedelta(days=1)).to_period("M"), freq="M")


def eligibility():
    q = pd.DataFrame({s: d.set_index("open_date").qvol for s, d in D.items()}).sort_index(); rows = {}
    for m in MONTHS:
        hist = q[q.index < m.start_time].tail(NB); ok = hist.notna().sum() >= NB - 6; v = hist.mean().where(ok); rows[m] = v.rank(ascending=False) <= TOPN
    return pd.DataFrame(rows).T.fillna(False)


def events(el):
    parts = []
    for s, d in D.items():
        ev = breakout_events("S_" + s, 12, 24, True).reset_index(drop=True)
        if not len(ev): continue
        t = pd.DatetimeIndex(d.open_date.values[ev.i_in.values]); ev["asset"] = s; ev["t_in"] = t
        ev["ok"] = [bool(el.loc[p, s]) if p in el.index else False for p in t.to_period("M")]; parts.append(ev[ev.ok & (ev.t_in >= T0)])
    return pd.concat(parts).sort_values("t_in").reset_index(drop=True)


def wk(e): return e.assign(w=e.t_in.dt.to_period("W")).groupby("w").ret.agg(["sum", "count"])


def boot_mean(e, B=2000):
    a = wk(e); idx = np.arange(len(a)); out = []
    for _ in range(B):
        s = rng.choice(idx, len(idx)); n = a["count"].values[s].sum()
        if n: out.append(a["sum"].values[s].sum() / n)
    return np.percentile(out, [5, 50, 95])


def boot_diff(k, v, B=2000):
    a, b = wk(k), wk(v); w = a.index.union(b.index); a = a.reindex(w, fill_value=0); b = b.reindex(w, fill_value=0); idx = np.arange(len(w)); out = []
    for _ in range(B):
        s = rng.choice(idx, len(idx))
        if a["count"].values[s].sum() and b["count"].values[s].sum(): out.append(a["sum"].values[s].sum() / a["count"].values[s].sum() - b["sum"].values[s].sum() / b["count"].values[s].sum())
    return np.percentile(out, [5, 50, 95]), float((np.array(out) <= 0).mean())


def random_control(ev, el, H=24, draws=2000):
    """pooled mean of random entries: per coin, as many entries as observed trades, drawn among its eligible bars"""
    pools = {}
    for s, e in ev.groupby("asset"):
        d = D[s]; o = d.open.values; n = len(d); t = pd.DatetimeIndex(d.open_date); inw = (t >= T0) & (t < T1)
        okm = np.array([bool(el.loc[p, s]) if p in el.index else False for p in t.to_period("M")]); idx = np.flatnonzero(inw & okm & (np.arange(n) + H < n))
        if len(idx) < len(e): continue
        pools[s] = ((o[idx + H] / o[idx]) * (1 - FEE) ** 2 - 1, len(e))
    tot = sum(k for _, k in pools.values()); out = np.array([sum(rng.choice(r, k, replace=False).sum() for r, k in pools.values()) / tot for _ in range(draws)])
    return out, tot


def btc_gate(ev):
    c = D["BTCUSDT"].set_index("open_date").close; m = c.rolling(300).mean(); g = (c > m).where(m.notna()).astype(float).shift(1)
    return g.reindex(pd.DatetimeIndex(ev.t_in), method="ffill").values


def sharpe(r): return r.mean() / r.std() * np.sqrt(BPY)


def portfolios(ev, el):
    """equal weight over eligible coins: strategy (fee at entry and exit) and hold"""
    ret, hold = {}, {}
    for s, d in D.items():
        o = d.open.values; ix = pd.DatetimeIndex(d.open_date); h = np.r_[o[1:] / o[:-1] - 1, 0.0]; hold[s] = pd.Series(h, index=ix); r = np.zeros(len(d))
        for i0, i1 in zip(*[ev[ev.asset == s][c] for c in ("i_in", "i_out")]):
            r[i0:i1] = o[i0 + 1:i1 + 1] / o[i0:i1] - 1; r[i0] -= FEE; r[i1 - 1] -= FEE
        ret[s] = pd.Series(r, index=ix)
    R, H = pd.DataFrame(ret).sort_index(), pd.DataFrame(hold).sort_index(); R = R[(R.index >= T0) & (R.index < T1)]; H = H.reindex(R.index)
    mask = pd.DataFrame({s: [bool(el.loc[p, s]) if p in el.index else False for p in R.index.to_period("M")] for s in D}, index=R.index); den = mask.sum(axis=1).replace(0, np.nan)
    return (R.where(mask, 0.0).sum(axis=1) / den).dropna(), (H.where(mask & H.notna(), 0.0).sum(axis=1) / den).dropna()


def line(name, e):
    b = boot_mean(e) if len(e) > 30 else [np.nan] * 3
    return dict(group=name, n=len(e), coins=e.asset.nunique(), mean_pct=100 * e.ret.mean(), win=(e.ret > 0).mean(), boot5=100 * b[0], boot95=100 * b[2])


def main():
    pd.set_option("display.width", 250)
    el = eligibility(); ev = events(el); ev["btc50"] = btc_gate(ev); ev = ev.dropna(subset=["btc50"]).reset_index(drop=True)
    ne = el.sum(axis=1); print(f"{len(D)} coins loaded; eligible per month: min {ne.min()}, median {int(ne.median())}, max {ne.max()}; {len(ev)} trades on {ev.asset.nunique()} coins, {ev.t_in.min().date()} to {ev.t_in.max().date()}")
    half = lambda a, b: ev[(ev.t_in >= a) & (ev.t_in < b)]
    R = pd.DataFrame([line("ALL", ev), line("2018 H1", half("2018-01-01", "2018-07-01")), line("2018 H2", half("2018-07-01", "2019-01-01")), line("2019 Jan-Aug", half("2019-01-01", "2019-09-01"))])
    print(R.round(3).to_string(index=False))
    rnd, tot = random_control(ev, el); obs = ev.ret.mean(); p_rnd = float((rnd >= obs).mean())
    print(f"S2 random entries (same coins and counts, {tot} draws per rep): mean {100*rnd.mean():.2f} %, 95th pct {100*np.percentile(rnd, 95):.2f} %, observed {100*obs:.2f} %, p {p_rnd:.3f}")
    k, v = ev[ev.btc50 == 1], ev[ev.btc50 == 0]; (glo, gmd, ghi), pg = boot_diff(k, v)
    print(f"S3 gate: kept {100*k.ret.mean():.2f} % (n {len(k)}) vs blocked {100*v.ret.mean():.2f} % (n {len(v)}); diff 5th pct {100*glo:.2f}, 95th {100*ghi:.2f}, p {pg:.3f}")
    ps, ph = portfolios(ev.drop(columns=["btc50"]), el); sh, shh = sharpe(ps), sharpe(ph); eq = (1 + ps).cumprod(); eh = (1 + ph).cumprod()
    print(f"portfolio equal weight: strategy Sharpe {sh:.2f}, maxdd {(eq/eq.cummax()-1).min():.2f}, total {eq.iloc[-1]-1:+.2f}; hold of the eligible coins Sharpe {shh:.2f}, maxdd {(eh/eh.cummax()-1).min():.2f}, total {eh.iloc[-1]-1:+.2f}")
    top3 = ev.asset.value_counts().head(3); print("busiest coins:", dict(top3), f"= {top3.sum()/len(ev):.2f} of trades")
    N = len(ev) >= 200; S1 = R.loc[0, "mean_pct"] > 0 and R.loc[0, "boot5"] > 0; S2 = p_rnd < 0.05
    verdict = "inconclusive" if not N else "confirmed" if (S1 and S2) else "weakened" if (S1 or S2) else "not confirmed"
    print(f"N {N}, S1 {S1}, S2 {S2}, S3 {glo > 0} -> verdict: {verdict}")
    json.dump(dict(coins=len(D), elig=dict(min=int(ne.min()), median=int(ne.median()), max=int(ne.max())), groups=R.to_dict("records"), random=dict(mean=100 * rnd.mean(), p95=100 * np.percentile(rnd, 95), obs=100 * obs, p=p_rnd),
                   gate=dict(kept=100 * k.ret.mean(), blocked=100 * v.ret.mean(), n_kept=len(k), n_blocked=len(v), diff5=100 * glo, diff95=100 * ghi, p=pg),
                   portfolio=dict(sharpe=sh, maxdd=float((eq / eq.cummax() - 1).min()), total=float(eq.iloc[-1] - 1), hold_sharpe=shh, hold_maxdd=float((eh / eh.cummax() - 1).min()), hold_total=float(eh.iloc[-1] - 1)),
                   top3_share=float(top3.sum() / len(ev)), N=bool(N), S1=bool(S1), S2=bool(S2), S3=bool(glo > 0), verdict=verdict), open(f"{OUT}/spot_old.json", "w"), indent=1, default=float)
    ev.to_csv(f"{OUT}/spot_old_trades.csv", index=False)


if __name__ == "__main__": main()
