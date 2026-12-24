"""
Symmetric short rule (breakdown) on the survivorship-free perpetuals (idea 04). Written 2026-12-25, before any computation or download.
Nothing is frozen by this study, no existing rule or file is changed.

QUESTION: does the exact mirror of the frozen breakout rule earn on the short side, after costs and funding? The long rule gives no trade in falling
markets (0 forward trades from 2026-10-25 to 2026-12-14, coins -37 % to -46 %); a short mirror would.

RULE (mirror, no new parameter): zb = (log c[t-1] - log c[t-1-k]) / (sigma * sqrt(k)), sigma = std of the 100 previous one-bar log returns, k = 12;
 signal at open t when zb first crosses BELOW -2.0 (zb[t-1] < -2 and not zb[t-2] < -2) AND volume[t-1] > 1.5 x mean of the 50 previous volumes;
 short at open t, cover at open t+24 (4h bars); one position per coin (no new signal while a position is open).
 Return net of costs: ret = (1 - FEE) - (1 + FEE) * o[t+24] / o[t], FEE = 0.1 % per side (sell at o[t], buy back at o[t+24]).
 The event code is a copy of run_breakout.breakout_events with the sign changed, in this file; run_breakout.py is not modified.

UNIVERSE (same as run_pit_universe.py, imported, unchanged): Binance USDT perpetuals of data/perp_pit, delisted included, point-in-time top 50 by mean
 quote volume of the 180 previous bars, monthly; trades whose entry month makes the coin eligible; 2020-02-01 to 2026-11-30.

FUNDING (same convention as run_pit_funding.py, sign reversed): the short RECEIVES rate x notional at each settlement s with t_in < s <= t_out
 (rate positive = longs pay shorts), constant notional. Net after funding = ret + sum of rates. The existing data/perp_pit/fund-*.pkl cover only the
 months of the long trades: the missing (coin, month) pairs are downloaded by a new file fetch_funding_short.py, same source and same politeness as
 fetch_funding_pit.py (3 threads, 0.25 s pause, stop on 403/418/429 and do not restart). Funding still missing counts as 0; the number of such trades
 is reported.

PRE-REGISTERED CRITERIA:
 S1 survives:     ALL trades: mean net after funding > 0 AND week-block bootstrap (2 000 draws) 5th percentile of the mean > 0, with >= 500 trades.
 S2 timing:       random short entries, same number per coin, drawn among that coin's bars in its eligible months whose exit exists (1 000 draws),
                  same cost and funding; p = share of random means >= observed mean; S2 true if p < 0.05.
 S3 independent:  NEW coins only (not in data/perp4h, as in run_pit_universe.py): mean net after funding > 0 AND week-block 5th percentile > 0.
 Verdict: 'confirmed' if S1, S2 and S3; 'weakened' if S1 and S2 only; 'not confirmed' otherwise (also if fewer than 500 trades).
 If 'confirmed', the only next step is a separate frozen forward test (new file); no parameter is changed on these trades.

REPORTED, NOT CRITERIA: result before funding; mean funding per trade; by year; 2022+ only; groups ALIVE / DEAD / OLD; BTC above or below its 50-day
 SMA (the frozen gate, mirrored: does the short earn only when BTC is below?); 0.2 % per side; correlation of the weekly sums with the long trades of
 results/pit_universe_trades.csv; equal-weight portfolio Sharpe of the short alone and of long + short against the long alone (same code as
 run_pit_universe.portfolio). One run, no variants of k, threshold, spike or holding period.

OUTPUT: results/short_breakdown.json, results/short_breakdown_trades.csv. Seed 20261225.
"""
# Stages:  python run_short_breakdown.py pairs     -> data/perp_pit/short_pairs.csv (asset, i_in, i_out of the short trades; no return computed or printed)
#          python fetch_funding_short.py download / build   -> data/perp_pit/fundshort-<SYM>.pkl (new files; fund-<SYM>.pkl of the long study untouched)
#          python run_short_breakdown.py analyze   -> results
import sys, json
from run_pit_universe import *
from run_pit_universe import D, status, eligibility, btc_gate, boot_mean, boot_diff, wk, OLD, FEE, BPY, OUT, PIT, TOPN
from run_pit_universe import portfolio as long_portfolio
from run_breakout import ZB, VOLSPIKE
rng = np.random.default_rng(20261225)
K, H = 12, 24


def short_events(s):
    """copy of run_breakout.breakout_events (vol=True) with the sign changed; short return net of costs"""
    d = D[s]; c = np.log(d["close"].values); n = len(d)
    r1 = pd.Series(np.diff(c, prepend=np.nan)); sig = r1.rolling(100).std().values
    zb = np.full(n, np.nan); zb[K:] = (c[K:] - c[:-K]) / (sig[K:] * np.sqrt(K))
    vr = (d["volume"] / d["volume"].rolling(50).mean()).values
    z1 = np.r_[np.nan, zb[:-1]]; z2 = np.r_[np.nan, np.nan, zb[:-2]]; v1 = np.r_[np.nan, vr[:-1]]
    sig_bar = (z1 < -ZB) & ~(z2 < -ZB) & (v1 > VOLSPIKE)
    o = d["open"].values; out = []; busy = -1
    for t in np.flatnonzero(sig_bar):
        if t <= busy or t + H >= n: continue
        out.append((t, t + H, (1 - FEE) - (1 + FEE) * o[t + H] / o[t])); busy = t + H
    return pd.DataFrame(out, columns=["i_in", "i_out", "ret"])


def short_trades(el, fee_extra=0.0):
    parts = []
    for s, d in D.items():
        ev = short_events(s)
        if not len(ev): continue
        t = pd.DatetimeIndex(d.open_date.values[ev.i_in.values]); ev["asset"] = s; ev["t_in"] = t; ev["ret"] = ev.ret - fee_extra
        ev["ok"] = [bool(el.loc[p, s]) if p in el.index else False for p in t.to_period("M")]; parts.append(ev[ev.ok])
    ev = pd.concat(parts).sort_values("t_in").reset_index(drop=True); ev["grp"] = ev.asset.map(status); ev["new"] = ~ev.asset.isin(OLD)
    return ev[ev.t_in >= "2020-02-01"].reset_index(drop=True)


def stage_pairs():
    el = eligibility(TOPN); ev = short_trades(el)
    ev[["asset", "i_in", "i_out", "t_in"]].to_csv(f"{PIT}/short_pairs.csv", index=False); print("pairs written:", len(ev), "trades,", ev.asset.nunique(), "coins")


def settle_bars(s, F):
    """funding per bar: settlements in (open_b, open_{b+1}] (as run_pit_funding.settle_bars)"""
    d = D[s]; od = d.open_date.values; out = np.zeros(len(d)); pos = np.searchsorted(od, F.t.values, side="left")
    for p_, r in zip(pos, F.rate.values):
        if 1 <= p_ <= len(d) - 1: out[p_ - 1] += r
    return out


def line(name, e, col="retf"):
    e = e.assign(ret=e[col]); b = boot_mean(e) if len(e) > 30 else [np.nan] * 3
    return dict(group=name, n=len(e), coins=e.asset.nunique(), mean_pct=100 * e.ret.mean(), win=float((e.ret > 0).mean()), boot5=100 * b[0], boot95=100 * b[2])


def short_portfolio(ev, el, FB, miss_col=True):
    """equal weight over eligible coins; constant-notional short: bar pnl (o_b - o_b+1)/o_entry + funding received; fee at entry and exit"""
    cols = {}
    for s, e in ev.groupby("asset"):
        d = D[s]; o = d.open.values; r = np.zeros(len(d))
        for i0, i1, m in zip(e.i_in, e.i_out, e.miss):
            r[i0:i1] = (o[i0:i1] - o[i0 + 1:i1 + 1]) / o[i0]; r[i0] -= FEE; r[i1 - 1] -= FEE
            if miss_col and not m and s in FB: r[i0:i1] += FB[s][i0:i1]
        cols[s] = pd.Series(r, index=pd.DatetimeIndex(d.open_date))
    P = pd.DataFrame(cols).sort_index(); P = P[P.index >= "2020-02-01"]
    mask = pd.DataFrame({s: [bool(el.loc[p, s]) if p in el.index else False for p in P.index.to_period("M")] for s in el.columns}, index=P.index)
    allc = pd.DataFrame({s: pd.Series(0.0, index=pd.DatetimeIndex(D[s].open_date)) for s in el.columns}).sort_index(); allc = allc[allc.index >= "2020-02-01"]
    num = P.reindex(allc.index).fillna(0.0).where(mask.reindex(allc.index, fill_value=False)).sum(axis=1); den = mask.reindex(allc.index, fill_value=False).sum(axis=1)
    return (num / den.where(den > 0)).dropna()


def sharpe(r): return float(r.mean() / r.std() * np.sqrt(BPY))


def stage_analyze():
    pd.set_option("display.width", 250)
    el = eligibility(TOPN); ev = short_trades(el)
    F = {s: pd.read_pickle(f"{PIT}/fundshort-{s}.pkl") for s in ev.asset.unique() if os.path.exists(f"{PIT}/fundshort-{s}.pkl")}
    FB = {s: settle_bars(s, F[s]) for s in F}; cov = {s: (F[s].t.min(), F[s].t.max()) for s in F}
    def missing(s, t_in, i_out):
        t_out = D[s].open_date.iloc[min(i_out, len(D[s]) - 1)]
        return s not in F or cov[s][0] > t_in + pd.Timedelta(days=1) or cov[s][1] < t_out - pd.Timedelta(days=1)
    ev["miss"] = [missing(s, t, o) for s, t, o in zip(ev.asset, ev.t_in, ev.i_out)]
    ev["fund"] = [0.0 if m else FB[s][i0:i1].sum() for s, i0, i1, m in zip(ev.asset, ev.i_in, ev.i_out, ev.miss)]
    ev["retf"] = ev.ret + ev.fund                                   # short receives positive funding
    ev["btc50"] = btc_gate(ev)
    print(f"{len(ev)} short trades, {ev.asset.nunique()} coins, funding missing for {int(ev.miss.sum())} trades")
    R = pd.DataFrame([line("ALL", ev), line("ALL before funding", ev, "ret"), line("NEW coins", ev[ev.new]), line("OLD coins", ev[~ev.new]),
                      line("ALIVE", ev[ev.grp == "ALIVE"]), line("DEAD", ev[ev.grp == "DEAD"]), line("ALL 2022+", ev[ev.t_in >= "2022-01-01"]),
                      line("BTC above SMA50d", ev[ev.btc50 == 1]), line("BTC below SMA50d", ev[ev.btc50 == 0])])
    print(R.round(3).to_string(index=False))
    # S2 random short entries, same count per coin, bars of eligible months with an exit, same cost and funding
    obs = ev.retf.mean(); cand = {}
    for s, g in ev.groupby("asset"):
        d = D[s]; o = d.open.values; n = len(d); i = np.arange(n - H)
        m = np.array([bool(el.loc[p, s]) if p in el.index else False for p in pd.DatetimeIndex(d.open_date.values[i]).to_period("M")])
        m &= d.open_date.values[i] >= np.datetime64("2020-02-01"); i = i[m]
        rr = (1 - FEE) - (1 + FEE) * o[i + H] / o[i]
        if s in FB:
            cs = np.r_[0, np.cumsum(FB[s])]; fs = cs[i + H] - cs[i]
            ok = np.array([not missing(s, t, j + H) for t, j in zip(pd.DatetimeIndex(d.open_date.values[i]), i)]); rr = rr + np.where(ok, fs, 0.0)
        cand[s] = (rr, len(g))
    tot = len(ev); rm = np.zeros(1000)
    for rr, k in cand.values():
        rm += np.array([rng.choice(rr, k, replace=False).sum() for _ in range(1000)])
    rm /= tot; p_rand = float((rm >= obs).mean())
    print(f"S2 random short entries: mean {100*rm.mean():.2f}%, 95th {100*np.percentile(rm,95):.2f}%, observed {100*obs:.2f}%, p {p_rand:.3f}")
    # gate difference (reported)
    (glo, _, ghi), pg = boot_diff(ev[ev.btc50 == 0].assign(ret=lambda x: x.retf), ev[ev.btc50 == 1].assign(ret=lambda x: x.retf))
    print(f"BTC below minus above: 5th {100*glo:.2f}, 95th {100*ghi:.2f}")
    # by year, fee 0.2 %
    Y = ev.assign(y=ev.t_in.dt.year).groupby("y").apply(lambda x: pd.Series(dict(n=len(x), mean_pct=100 * x.retf.mean(), before_fund=100 * x.ret.mean(), fund=100 * x.fund.mean())), include_groups=False)
    print("by year\n", Y.round(2).to_string())
    e2 = ev.assign(retf=ev.retf - 0.002); fee2 = line("fee 0.2%/side", e2)
    # correlation with the long trades, weekly sums
    L = pd.read_csv(f"{OUT}/pit_universe_trades.csv", parse_dates=["t_in"])
    a = wk(L).iloc[:, 0]; b = wk(ev.assign(ret=ev.retf)).iloc[:, 0]; w = a.index.union(b.index); corr = float(np.corrcoef(a.reindex(w, fill_value=0), b.reindex(w, fill_value=0))[0, 1])
    # portfolios
    ps = short_portfolio(ev, el, FB); pl = long_portfolio(L, el); idx = pl.index.intersection(ps.index)
    port = dict(short=sharpe(ps), long=sharpe(pl.loc[idx]), long_plus_short=sharpe(pl.loc[idx] + ps.loc[idx]),
                short_maxdd=float(((1 + ps).cumprod() / (1 + ps).cumprod().cummax() - 1).min()))
    print(f"fee 0.2%: {fee2['mean_pct']:.2f}% (5th {fee2['boot5']:.2f}); weekly correlation with long {corr:.2f}; portfolio Sharpe {port}")
    all_ = R.iloc[0]; new = R.iloc[2]
    S1 = bool(all_.mean_pct > 0 and all_.boot5 > 0 and all_.n >= 500); S2 = p_rand < 0.05; S3 = bool(new.mean_pct > 0 and new.boot5 > 0)
    verdict = "confirmed" if S1 and S2 and S3 else "weakened" if S1 and S2 else "not confirmed"
    print(f"S1 {S1}, S2 {S2}, S3 {S3} -> verdict: {verdict}")
    json.dump(dict(n=len(ev), coins=int(ev.asset.nunique()), missing_funding=int(ev.miss.sum()), fund_mean_pct=100 * ev.fund.mean(), groups=R.to_dict("records"),
                   random=dict(mean=100 * rm.mean(), p95=100 * np.percentile(rm, 95), obs=100 * obs, p=p_rand), gate_diff=dict(lo=100 * glo, hi=100 * ghi, p=pg),
                   by_year=Y.reset_index().to_dict("records"), fee02=fee2, corr_weekly_long=corr, portfolio=port, S1=S1, S2=bool(S2), S3=S3, verdict=verdict),
              open(f"{OUT}/short_breakdown.json", "w"), indent=1, default=float)
    ev.to_csv(f"{OUT}/short_breakdown_trades.csv", index=False)


if __name__ == "__main__": {"pairs": stage_pairs, "analyze": stage_analyze}[sys.argv[1]]()
