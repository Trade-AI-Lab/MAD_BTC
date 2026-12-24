"""
Survivorship-free universe: the FROZEN breakout rule (k=12, H=24, zb>2.0 first cross, volume spike >1.5x mean50, long, 0.1 %/side, one position per coin)
applied to every Binance USDT perpetual that was liquid at the time, delisted coins included (data/perp_pit, built by fetch_universe.py from data.binance.vision, monthly 4h bars to 2026-11-30).
Nothing is refitted: the events come from run_breakout.breakout_events unchanged.

POINT-IN-TIME UNIVERSE (written before any result): at the first bar of each month a coin is eligible if it has >= 180 complete 4h bars before that bar and ranks in the top TOPN=50
by mean quote volume of those 180 bars (information up to the bar before only). A trade is kept if its entry bar falls in a month where its coin is eligible. Excluded: tokenised stocks and
commodities (TRADIFI_PERPETUAL), stablecoin / metal underlyings. Trades from 2020-02-01 to 2026-11-30 (last complete month on data.binance.vision).
Groups (status on 2026-12-24 from exchangeInfo): ALIVE = contract TRADING; DEAD = delisted (no data after the last month) or SETTLING (delisting announced);
NEW = coins never used in the earlier studies (not in data/perp4h: the 8 main coins and the 53 other perpetuals).

PRE-REGISTERED CRITERIA (written before the first run on this universe):
 C1 survives:        ALL (point-in-time, delisted included) mean net per trade > 0 AND week-block bootstrap 5th percentile of the mean > 0, with >= 1500 trades.
 C2 independent:     NEW coins only: mean net per trade > 0 AND week-block bootstrap 5th percentile > 0 (these coins were never looked at).
 C3 survivorship:    bias = mean(ALIVE trades) - mean(DEAD trades) per trade, week-block bootstrap 90 % interval; material if the 5th percentile > 0.5 point (so the 8-coin and 50-coin results were flattered).
 C4 frozen gate:     BTC > SMA50d (as frozen): kept minus blocked mean on ALL, week-block bootstrap 5th percentile > 0 confirms; else not confirmed.
 Verdict: 'confirmed' if C1 and C2; 'weakened' if C1 only; 'not confirmed' otherwise. C3 and C4 are reported whatever happens. Nothing is frozen by this study, no rule changed.
 Also reported (not criteria): by year, 2022+ only, equal-weight portfolio Sharpe over eligible coins (bar return averaged over eligible coins, 0 when flat), top-10 and top-100 variants, 0.2 %/side cost.
"""
import sys, glob, os
from core import *
import core
from run_breakout import breakout_events
PIT = f"{ROOT}/data/perp_pit"; OUT = f"{ROOT}/src/meta_labeling/results"; TOPN, NB = 50, 180
rng = np.random.default_rng(20261226)
E = pd.read_csv(f"{PIT}/exchange_info.csv").set_index("symbol")
bad = set(E[E.contractType == "TRADIFI_PERPETUAL"].index) | {x + "USDT" for x in "XAU XAG PAXG XPT XPD USDC BUSD TUSD FDUSD USDP EUR GBP".split()}
syms = sorted(os.path.basename(f).split("-")[1] for f in glob.glob(f"{PIT}/perp-*-4h.pkl")); syms = [s for s in syms if s not in bad]
OLD = {os.path.basename(f).split("-")[1] for f in glob.glob(f"{ROOT}/data/perp4h/perp-*-4h.pkl")}
D = {}
for s in syms:
    d = pd.read_pickle(f"{PIT}/perp-{s}-4h.pkl").sort_values("open_date").reset_index(drop=True)
    d = d[d.open_date < "2026-12-01"].reset_index(drop=True); D[s] = d; core._dfs["P_" + s] = d
END = max(d.open_date.max() for d in D.values())
status = {s: ("ALIVE" if (s in E.index and E.loc[s, "status"] == "TRADING") else "DEAD") for s in syms}   # absent from exchangeInfo = delisted
status = {s: ("DEAD" if D[s].open_date.max() < END - pd.Timedelta(days=30) else status[s]) for s in syms}
MONTHS = pd.period_range("2020-02", END.to_period("M"), freq="M")


def eligibility(topn):
    """DataFrame month x coin of booleans, point-in-time"""
    q = pd.DataFrame({s: d.set_index("open_date").qvol for s, d in D.items()}).sort_index()
    rows = {}
    for m in MONTHS:
        t0 = m.start_time; hist = q[q.index < t0].tail(NB); ok = hist.notna().sum() >= NB - 6   # at most 6 missing bars of 180
        v = hist.mean().where(ok); rows[m] = v.rank(ascending=False) <= topn
    return pd.DataFrame(rows).T.fillna(False)


def events(vol=True, topn=TOPN, fee_extra=0.0):
    el = eligibility(topn); parts = []
    for s, d in D.items():
        ev = breakout_events("P_" + s, 12, 24, vol).reset_index(drop=True)
        if not len(ev): continue
        t = pd.DatetimeIndex(d.open_date.values[ev.i_in.values]); ev["asset"] = s; ev["t_in"] = t; ev["ret"] = ev.ret - fee_extra
        ev["ok"] = [bool(el.loc[p, s]) if p in el.index else False for p in t.to_period("M")]; parts.append(ev[ev.ok])
    ev = pd.concat(parts).sort_values("t_in").reset_index(drop=True); ev["grp"] = ev.asset.map(status); ev["new"] = ~ev.asset.isin(OLD)
    return ev[(ev.t_in >= "2020-02-01")].reset_index(drop=True), el


def btc_gate(ev):
    c = D["BTCUSDT"].set_index("open_date").close; m = c.rolling(300).mean(); g = (c > m).where(m.notna()).astype(float).shift(1)
    return g.reindex(pd.DatetimeIndex(ev.t_in), method="ffill").values


def wk(e):
    return e.assign(w=e.t_in.dt.to_period("W")).groupby("w").ret.agg(["sum", "count"])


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


def portfolio(ev, el):
    """4h equal-weight portfolio: bar return of each coin in a trade (open to open, fee at entry and exit), averaged over the coins eligible that month."""
    cols = {}
    for s, e in ev.groupby("asset"):
        d = D[s]; o = d.open.values; r = np.zeros(len(d)); ix = pd.DatetimeIndex(d.open_date)
        for i0, i1 in zip(e.i_in, e.i_out):
            r[i0:i1] = o[i0 + 1:i1 + 1] / o[i0:i1] - 1; r[i0] -= FEE; r[i1 - 1] -= FEE
        cols[s] = pd.Series(r, index=ix)
    P = pd.DataFrame(cols).sort_index(); P = P[P.index >= "2020-02-01"]
    mask = pd.DataFrame({s: [bool(el.loc[p, s]) if p in el.index else False for p in P.index.to_period("M")] for s in el.columns}, index=P.index)
    allc = pd.DataFrame({s: pd.Series(0.0, index=pd.DatetimeIndex(D[s].open_date)) for s in el.columns}).sort_index(); allc = allc[allc.index >= "2020-02-01"]
    num = P.reindex(allc.index).fillna(0.0).where(mask.reindex(allc.index, fill_value=False)).sum(axis=1); den = mask.reindex(allc.index, fill_value=False).sum(axis=1)
    return (num / den.where(den > 0)).dropna()


def line(name, e):
    b = boot_mean(e) if len(e) > 30 else [np.nan] * 3
    return dict(group=name, n=len(e), coins=e.asset.nunique(), mean_pct=100 * e.ret.mean(), win=(e.ret > 0).mean(), boot5=100 * b[0], boot95=100 * b[2])


def main():
    pd.set_option("display.width", 250); pd.set_option("display.max_columns", 30)
    ev, el = events(); g = btc_gate(ev); ev["btc50"] = g; ev = ev.dropna(subset=["btc50"]).reset_index(drop=True)
    print(f"{len(syms)} coins, {sum(s=='DEAD' for s in status.values())} dead, data to {END}; {len(ev)} trades from {ev.t_in.min().date()}, {ev.asset.nunique()} coins ever eligible")
    res = [line("ALL", ev), line("ALIVE", ev[ev.grp == "ALIVE"]), line("DEAD", ev[ev.grp == "DEAD"]), line("NEW coins", ev[ev.new]), line("NEW alive", ev[ev.new & (ev.grp == "ALIVE")]), line("NEW dead", ev[ev.new & (ev.grp == "DEAD")]),
           line("OLD coins", ev[~ev.new]), line("ALL 2022+", ev[ev.t_in >= "2022-01-01"]), line("NEW 2022+", ev[ev.new & (ev.t_in >= "2022-01-01")])]
    R = pd.DataFrame(res); print(R.round(3).to_string(index=False))
    # C3 survivorship bias
    a, d = ev[ev.grp == "ALIVE"], ev[ev.grp == "DEAD"]; (lo, md, hi), _ = boot_diff(a, d); bias = 100 * (a.ret.mean() - d.ret.mean())
    print(f"\nC3 bias alive - dead: {bias:.2f} pts per trade, 90% [{100*lo:.2f}, {100*hi:.2f}]")
    # share of eligible coin-months that are dead
    dead_share = el.apply(lambda c: np.nan, axis=0)
    ch = pd.DataFrame({"alive_share_top50": el.apply(lambda r: np.mean([status[s] == "ALIVE" for s in r.index[r]]) if r.any() else np.nan, axis=1)})
    print("share of the point-in-time top-50 still alive today, by year:\n", ch.groupby(ch.index.year).alive_share_top50.mean().round(2).to_string())
    # C4 gate
    k, v = ev[ev.btc50 == 1], ev[ev.btc50 == 0]; (glo, gmd, ghi), pg = boot_diff(k, v)
    print(f"\nC4 gate: kept {100*k.ret.mean():.2f}% (n {len(k)}) vs blocked {100*v.ret.mean():.2f}% (n {len(v)}); diff 5th pct {100*glo:.2f}, 95th {100*ghi:.2f}, p {pg:.3f}")
    # by year
    Y = ev.assign(y=ev.t_in.dt.year).groupby("y").apply(lambda x: pd.Series(dict(n=len(x), mean_pct=100 * x.ret.mean(), alive=100 * x[x.grp == "ALIVE"].ret.mean(), dead=100 * x[x.grp == "DEAD"].ret.mean(), n_dead=int((x.grp == "DEAD").sum()))), include_groups=False)
    print("\nby year\n", Y.round(2).to_string())
    # portfolio
    pr = portfolio(ev.drop(columns=["btc50"]), el); sh = pr.mean() / pr.std() * np.sqrt(BPY); eq = (1 + pr).cumprod()
    pr22 = pr[pr.index >= "2022-01-01"]; sh22 = pr22.mean() / pr22.std() * np.sqrt(BPY)
    print(f"\nportfolio equal weight over eligible coins: Sharpe {sh:.2f} (2022+ {sh22:.2f}), ann {eq.iloc[-1]**(BPY/len(pr))-1:.3f}, maxdd {(eq/eq.cummax()-1).min():.2f}")
    # variants
    var = []
    for name, kw in (("top10", dict(topn=10)), ("top100", dict(topn=100)), ("fee0.2%/side", dict(fee_extra=0.002 * 1 - 0.0)),):
        e2, _ = events(**kw); var.append(dict(variant=name, n=len(e2), mean_pct=100 * e2.ret.mean(), boot5=100 * boot_mean(e2)[0], new_mean_pct=100 * e2[e2.new].ret.mean(), dead_mean_pct=100 * e2[e2.grp == "DEAD"].ret.mean()))
    V = pd.DataFrame(var); print("\nvariants\n", V.round(3).to_string(index=False))
    C1 = R.loc[0, "mean_pct"] > 0 and R.loc[0, "boot5"] > 0 and R.loc[0, "n"] >= 1500; C2 = R.loc[3, "mean_pct"] > 0 and R.loc[3, "boot5"] > 0
    verdict = "confirmed" if C1 and C2 else "weakened" if C1 else "not confirmed"
    print(f"\nC1 {C1}, C2 {C2}, C3 material {100*lo > 0.5}, C4 {glo > 0}  -> verdict: {verdict}")
    import json
    json.dump(dict(coins=len(syms), dead=int(sum(s == "DEAD" for s in status.values())), data_end=str(END), groups=R.to_dict("records"), bias=dict(pts=bias, lo=100 * lo, hi=100 * hi), gate=dict(kept=100 * k.ret.mean(), blocked=100 * v.ret.mean(), n_kept=len(k), n_blocked=len(v), diff5=100 * glo, diff95=100 * ghi, p=pg),
                   portfolio=dict(sharpe=sh, sharpe22=sh22), by_year=Y.reset_index().to_dict("records"), variants=V.to_dict("records"), C1=bool(C1), C2=bool(C2), verdict=verdict), open(f"{OUT}/pit_universe.json", "w"), indent=1, default=float)
    ev.to_csv(f"{OUT}/pit_universe_trades.csv", index=False)


if __name__ == "__main__": main()
