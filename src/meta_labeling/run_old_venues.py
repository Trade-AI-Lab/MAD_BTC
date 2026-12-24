"""
Idea 03 - PRE-REGISTRATION (written 2026-12-25, before any download or result; committed before fetch_old_venues.py exists).
This header is the pre-registration: the code added below it later must not change it. Any change after the first download is a
new commit labelled "[prereg change]" with its reason, made before the first run of the analysis, and reported.

QUESTION: does the FROZEN breakout rule (k=12, H=24, zb>2.0 first cross, volume spike >1.5x mean50, long, 0.1 %/side, one position per coin;
events from run_breakout.breakout_events, unchanged) earn on 2017-2019 data from exchanges other than Binance, with enough trades to decide?
The Binance spot test of the same period (run_spot_old.py) had 197 trades, below its minimum of 200 -> 'inconclusive'.

DATA (fetch_old_venues.py, files treated as untrusted data; downloaded once, never asked again):
 - Venues: Bitfinex (main source), Coinbase (Pro / GDAX), Bitstamp. Excluded now: Kraken (its public OHLC API returns only the last 720 bars),
   Poloniex and smaller venues (wash trading suspected in 2017-2018). If a venue's history cannot be obtained, it is dropped and this is reported;
   no venue is added after any result is seen.
 - Pairs quoted in USD or USDT (both taken as dollars); BTC- or ETH-quoted pairs excluded (volume units); stablecoins, fiat and gold tokens excluded.
 - Bars: 4h bars aligned at 00:00 UTC, built from 1h candles where a venue has no 4h candle (open of the first hour, max, min, close of the last hour,
   summed volume). Quote volume = base volume x close. A bar with no trade or zero volume is missing. No other cleaning.
 - Period: 2016-07-01 to 2019-08-31 downloaded (warm-up for the 180-bar ranking and the 100-bar volatility); trades from 2017-01-01 to 2019-08-31.
 - Politeness: at most 3 connections in total, pause between requests at least 0.25 s and at least the venue's published limit (read in its
   documentation before the download), stop at once on HTTP 403/418/429, and the user is told; no restart without the user.

UNIVERSE (point-in-time, as run_spot_old.py): at the first bar of each month, for each (coin, venue) series with >= 174 non-missing bars among the
180 bars before that bar, mean quote volume of those 180 bars. A coin is counted once: the venue with the largest of these volumes that month.
The coin is eligible if it ranks in the top TOPN = 20 across all venues (fewer than 20 available -> all of them; the number is reported).
A trade is kept if its entry bar falls in an eligible month of its coin, on the chosen venue of that month.

PRIMARY SET = these three venues only, 2017-01-01 to 2019-08-31. Binance is not pooled into the verdict.

PRE-REGISTERED CRITERIA (identical to run_spot_old.py):
 N  enough trades:  >= 200 trades, else 'inconclusive'. The period, the venues and TOPN are not extended afterwards to reach 200.
 S1 survives:       mean net per trade > 0 AND week-block bootstrap (2000 draws) 5th percentile of the mean > 0.
 S2 beats chance:   random-entry control: per coin, the same number of trades drawn among its eligible bars on its chosen venue (24-bar hold,
                    same fee), 2000 draws pooled; observed mean above the 95th percentile (p < 0.05).
 S3 gate:           frozen BTC > SMA50d gate (300 bars of 4h close, known at the bar before entry), BTC from Bitstamp BTCUSD (longest continuous
                    history); kept minus blocked mean, week-block bootstrap 5th percentile > 0 confirms. Reported whatever happens.
 Verdict: 'confirmed' if S1 and S2; 'weakened' if S1 only or S2 only; 'not confirmed' otherwise; 'inconclusive' if N fails.
 Nothing is frozen by this study; no rule is changed.

REPORTED, NOT CRITERIA: by half-year; 2017 alone (before the Binance spot archive); coins never listed on Binance spot before 2019-09; trades whose
coin and dates overlap the Binance spot test (share, and the mean on each side), since those are not independent of it; per venue; 0.2 %/side
(closer to the taker fees of these venues at the time); number of eligible coins per month; share of trades on the 3 busiest coins;
equal-weight portfolio Sharpe against an equal-weight hold of the eligible coins; Binance spot pooled with these venues (one venue per coin and
month, same rule), for information only.

CAVEAT written now: 2018 is a deep bear market (BTC about -73 %); the Binance spot test lost 2.46 % per trade in 2018 H2. A negative S1 alone
would mostly say "a long-only rule loses in a bear market", which the gate already assumes; S2 and S3 are the informative parts.
"""
# ---------------------------------------------------------------- analysis (written after the header, before the first run)
# Implementation notes (no criterion changed): only USD pairs exist on these venues before 2019-09 for the coins concerned, so USDT pairs add nothing;
# events are computed on the rows of each series (bars without trade are absent, as in the raw data); eligibility counts bars on the full 4h grid.
import json, glob, os
from core import *
import core
from run_breakout import breakout_events
OV, SP = f"{ROOT}/data/old_venues", f"{ROOT}/data/spot_old"; OUT = f"{ROOT}/src/meta_labeling/results"; TOPN, NB = 20, 180
T0, T1 = pd.Timestamp("2017-01-01"), pd.Timestamp("2019-09-01")
rng = np.random.default_rng(20261225)
MONTHS = pd.period_range(T0.to_period("M"), (T1 - pd.Timedelta(days=1)).to_period("M"), freq="M")
GRID = pd.date_range("2016-07-01", T1, freq="4h", inclusive="left")


def load_venues(with_binance=False):
    S = {}
    for f in sorted(glob.glob(f"{OV}/*-4h.pkl")):
        v, c = os.path.basename(f)[:-7].split("-", 1); S[(v, c)] = pd.read_pickle(f).sort_values("open_date").reset_index(drop=True)
    if with_binance:
        for f in sorted(glob.glob(f"{SP}/spot-*-4h.pkl")):
            c = os.path.basename(f).split("-")[1][:-4]; d = pd.read_pickle(f).sort_values("open_date").reset_index(drop=True)
            d = d[(d.open_date < T1) & (d.volume > 0)].reset_index(drop=True)
            if len(d) > 300: S[("binance", c)] = d
    for (v, c), d in S.items(): core._dfs[f"OV_{v}_{c}"] = d
    return S


def choice(S):
    """month x coin -> chosen venue (or None), point-in-time top TOPN"""
    q = pd.DataFrame({k: d.set_index("open_date").qvol for k, d in S.items()}).reindex(GRID); rows, nel = {}, {}
    for m in MONTHS:
        h = q[q.index < m.start_time].tail(NB); ok = h.notna().sum() >= NB - 6; v = h.mean().where(ok).dropna()
        best = {}
        for (ven, c), x in v.items():
            if c not in best or x > best[c][1]: best[c] = (ven, x)
        r = pd.Series({c: x for c, (_, x) in best.items()}).rank(ascending=False) if best else pd.Series(dtype=float)
        rows[m] = {c: best[c][0] for c in r.index if r[c] <= TOPN}; nel[m] = len(rows[m])
    return rows, pd.Series(nel)


def chosen(ch, ven, c, times):
    return np.array([ch.get(p, {}).get(c) == ven for p in pd.DatetimeIndex(times).to_period("M")])


def events(S, ch):
    parts = []
    for (v, c), d in S.items():
        ev = breakout_events(f"OV_{v}_{c}", 12, 24, True).reset_index(drop=True)
        if not len(ev): continue
        ev["t_in"] = pd.DatetimeIndex(d.open_date.values[ev.i_in.values]); ev["venue"] = v; ev["coin"] = c; ev["asset"] = f"{c}@{v}"
        ok = chosen(ch, v, c, ev.t_in) & (ev.t_in >= T0) & (ev.t_in < T1); parts.append(ev[ok])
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


def random_control(S, ch, ev, H=24, draws=2000):
    pools = {}
    for a, e in ev.groupby("asset"):
        v, c = e.venue.iloc[0], e.coin.iloc[0]; d = S[(v, c)]; o = d.open.values; n = len(d); t = pd.DatetimeIndex(d.open_date)
        idx = np.flatnonzero((t >= T0) & (t < T1) & chosen(ch, v, c, t) & (np.arange(n) + H < n))
        if len(idx) < len(e): continue
        pools[a] = ((o[idx + H] / o[idx]) * (1 - FEE) ** 2 - 1, len(e))
    tot = sum(k for _, k in pools.values()); out = np.array([sum(rng.choice(r, k, replace=False).sum() for r, k in pools.values()) / tot for _ in range(draws)])
    return out, tot


def btc_gate(S, ev):
    c = S[("bitstamp", "BTC")].set_index("open_date").close; m = c.rolling(300).mean(); g = (c > m).where(m.notna()).astype(float).shift(1)
    return g.reindex(pd.DatetimeIndex(ev.t_in), method="ffill").values


def sharpe(r): return r.mean() / r.std() * np.sqrt(BPY)


def portfolios(S, ch, ev):
    ret, hold, mask = {}, {}, {}
    for (v, c), d in S.items():
        o = d.open.values; ix = pd.DatetimeIndex(d.open_date); h = np.r_[o[1:] / o[:-1] - 1, 0.0]; r = np.zeros(len(d)); e = ev[ev.asset == f"{c}@{v}"]
        for i0, i1 in zip(e.i_in, e.i_out): r[i0:i1] = o[i0 + 1:i1 + 1] / o[i0:i1] - 1; r[i0] -= FEE; r[i1 - 1] -= FEE
        k = f"{c}@{v}"; ret[k] = pd.Series(r, index=ix).reindex(GRID); hold[k] = pd.Series(h, index=ix).reindex(GRID); mask[k] = pd.Series(chosen(ch, v, c, GRID), index=GRID)
    R, Hh, M = pd.DataFrame(ret), pd.DataFrame(hold), pd.DataFrame(mask); keep = (GRID >= T0) & (GRID < T1); R, Hh, M = R[keep], Hh[keep], M[keep]
    den = M.sum(axis=1).replace(0, np.nan)
    return (R.where(M & R.notna(), 0.0).sum(axis=1) / den).dropna(), (Hh.where(M & Hh.notna(), 0.0).sum(axis=1) / den).dropna()


def line(name, e):
    b = boot_mean(e) if len(e) > 30 else [np.nan] * 3
    return dict(group=name, n=len(e), coins=e.coin.nunique() if len(e) else 0, mean_pct=100 * e.ret.mean() if len(e) else np.nan, win=(e.ret > 0).mean() if len(e) else np.nan, boot5=100 * b[0], boot95=100 * b[2])


def main():
    pd.set_option("display.width", 250)
    S = load_venues(); ch, ne = choice(S); ev = events(S, ch); ev["btc50"] = btc_gate(S, ev); ev = ev.dropna(subset=["btc50"]).reset_index(drop=True)
    print(f"{len(S)} series ({', '.join(f'{v} {sum(1 for k in S if k[0] == v)}' for v in ('bitfinex', 'coinbase', 'bitstamp'))}); eligible per month min {ne.min()} median {int(ne.median())} max {ne.max()}; "
          f"{len(ev)} trades on {ev.coin.nunique()} coins, {ev.t_in.min().date()} to {ev.t_in.max().date()}")
    per = lambda a, b: ev[(ev.t_in >= a) & (ev.t_in < b)]
    bin_coins = {os.path.basename(f).split("-")[1][:-4] for f in glob.glob(f"{SP}/spot-*-4h.pkl")}
    ovl = ev.coin.isin(bin_coins) & (ev.t_in >= "2018-01-01")
    R = pd.DataFrame([line("ALL", ev), line("2017 H1", per("2017-01-01", "2017-07-01")), line("2017 H2", per("2017-07-01", "2018-01-01")),
                      line("2018 H1", per("2018-01-01", "2018-07-01")), line("2018 H2", per("2018-07-01", "2019-01-01")), line("2019 Jan-Aug", per("2019-01-01", "2019-09-01")),
                      line("2017 alone", per("2017-01-01", "2018-01-01")), line("coins without a Binance USDT pair", ev[~ev.coin.isin(bin_coins)]),
                      line("overlap with Binance test", ev[ovl]), line("no overlap", ev[~ovl])]
                     + [line(f"venue {v}", ev[ev.venue == v]) for v in ("bitfinex", "coinbase", "bitstamp")]
                     + [line("ALL at 0.2 %/side", ev.assign(ret=ev.ret - 2 * 0.001))])
    print(R.round(3).to_string(index=False))
    rnd, tot = random_control(S, ch, ev); obs = ev.ret.mean(); p_rnd = float((rnd >= obs).mean())
    print(f"S2 random entries ({tot} trades per draw): mean {100*rnd.mean():.2f} %, 95th pct {100*np.percentile(rnd, 95):.2f} %, observed {100*obs:.2f} %, p {p_rnd:.3f}")
    k, v = ev[ev.btc50 == 1], ev[ev.btc50 == 0]; (glo, gmd, ghi), pg = boot_diff(k, v)
    print(f"S3 gate: kept {100*k.ret.mean():.2f} % (n {len(k)}) vs blocked {100*v.ret.mean():.2f} % (n {len(v)}); diff 5th pct {100*glo:.2f}, 95th {100*ghi:.2f}, p {pg:.3f}")
    ps, ph = portfolios(S, ch, ev); sh, shh = sharpe(ps), sharpe(ph); eq = (1 + ps).cumprod(); eh = (1 + ph).cumprod()
    print(f"portfolio equal weight: strategy Sharpe {sh:.2f}, maxdd {(eq/eq.cummax()-1).min():.2f}, total {eq.iloc[-1]-1:+.2f}; hold Sharpe {shh:.2f}, maxdd {(eh/eh.cummax()-1).min():.2f}, total {eh.iloc[-1]-1:+.2f}")
    top3 = ev.coin.value_counts().head(3); print("busiest coins:", dict(top3), f"= {top3.sum()/len(ev):.2f} of trades")
    N = len(ev) >= 200; S1 = R.loc[0, "mean_pct"] > 0 and R.loc[0, "boot5"] > 0; S2 = p_rnd < 0.05
    verdict = "inconclusive" if not N else "confirmed" if (S1 and S2) else "weakened" if (S1 or S2) else "not confirmed"
    print(f"N {N}, S1 {S1}, S2 {S2}, S3 {glo > 0} -> verdict: {verdict}")
    # information only: Binance spot pooled (one venue per coin and month)
    SB = load_venues(with_binance=True); chb, neb = choice(SB); evb = events(SB, chb); pooled = line("pooled with Binance (information)", evb)
    print("pooled with Binance:", {k_: (round(x, 3) if isinstance(x, float) else x) for k_, x in pooled.items()}, "| by venue:", dict(evb.venue.value_counts()))
    json.dump(dict(series=len(S), elig=dict(min=int(ne.min()), median=int(ne.median()), max=int(ne.max())), groups=R.to_dict("records"),
                   random=dict(mean=100 * rnd.mean(), p95=100 * np.percentile(rnd, 95), obs=100 * obs, p=p_rnd),
                   gate=dict(kept=100 * k.ret.mean(), blocked=100 * v.ret.mean(), n_kept=len(k), n_blocked=len(v), diff5=100 * glo, diff95=100 * ghi, p=pg),
                   portfolio=dict(sharpe=sh, maxdd=float((eq / eq.cummax() - 1).min()), total=float(eq.iloc[-1] - 1), hold_sharpe=shh, hold_maxdd=float((eh / eh.cummax() - 1).min()), hold_total=float(eh.iloc[-1] - 1)),
                   top3=dict(top3), top3_share=float(top3.sum() / len(ev)), overlap_share=float(ovl.mean()), pooled_binance=pooled,
                   N=bool(N), S1=bool(S1), S2=bool(S2), S3=bool(glo > 0), verdict=verdict), open(f"{OUT}/old_venues.json", "w"), indent=1, default=float)
    ev.to_csv(f"{OUT}/old_venues_trades.csv", index=False)


if __name__ == "__main__": main()
