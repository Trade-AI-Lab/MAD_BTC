"""
Funding of the perpetuals charged on the survivorship-free trades of run_pit_universe.py (results/pit_universe_trades.csv: same 2 502 trades, nothing refitted).
Data: monthly funding archives of data.binance.vision for the (coin, month) pairs the trades span (fetch_funding_pit.py), merged with data/perp4h/fund-<SYM>.pkl when it exists.
Convention (fixed before the run): a long trade held from the open of its entry bar t_in to the open of its exit bar t_out pays rate x notional at every settlement s with t_in < s <= t_out (rate positive = longs pay).
Notional is taken as constant over the 4 days. Net return after funding = ret - sum of rates. Missing funding (coin without file, or file not covering the trade) is counted as 0 and the number of such trades is reported.

PRE-REGISTERED CRITERIA (written before the first run):
 F1 survives:  ALL mean net per trade after funding > 0 AND week-block bootstrap 5th percentile of the mean > 0.
 F2 drag:      mean funding paid per trade (points of return); material if > 0.5 point (that is, more than a quarter of the earlier mean of 1.94 %).
 Verdict: 'holds' if F1 and F2 not material; 'weakened' if F1 and F2 material; 'fails' if F1 is false. Nothing is frozen by this study, no rule changed.
Added after seeing a heavy tail (a few trades on crashing or squeezed coins with funding of -20 % to -40 %, where a constant notional is wrong because the position value moves with the price): a sensitivity with the notional following
 the price (funding of bar b scaled by open_b / open_entry), and the median and trimmed mean of funding. These are not criteria; the verdict uses the constant-notional mean fixed above.
Reported, not criteria: groups after funding (ALIVE, DEAD, NEW, OLD, 2022+), funding per trade (mean, median, 5th/95th pct), the same 24-bar funding on all eligible bars (is funding higher when a breakout fires?),
 by year, equal-weight portfolio Sharpe with and without funding (same code as run_pit_universe.portfolio).
"""
import json
from run_pit_universe import *
from run_pit_universe import D, status, eligibility, boot_mean, boot_diff, line, FEE, BPY, OUT, PIT, TOPN

ev = pd.read_csv(f"{OUT}/pit_universe_trades.csv", parse_dates=["t_in"])
F = {s: pd.read_pickle(f"{PIT}/fund-{s}.pkl") for s in ev.asset.unique() if os.path.exists(f"{PIT}/fund-{s}.pkl")}


def settle_bars(s):
    """funding paid per bar: rate of the settlements in (open_b, open_{b+1}]"""
    d = D[s]; od = d.open_date.values; fnd = F[s]; out = np.zeros(len(d))
    pos = np.searchsorted(od, fnd.t.values, side="left")          # settlement s falls in bar b where open_b < s <= open_{b+1}  -> b = pos-1
    for p, r in zip(pos, fnd.rate.values):
        if 1 <= p <= len(d) - 1: out[p - 1] += r
    return out


FB = {s: settle_bars(s) for s in F}
cov = {s: (F[s].t.min(), F[s].t.max()) for s in F}
fund, fundp, miss = [], [], 0
for r in ev.itertuples():
    s = r.asset; t_out = D[s].open_date.iloc[min(r.i_out, len(D[s]) - 1)]
    if s not in F or cov[s][0] > r.t_in + pd.Timedelta(days=1) or cov[s][1] < t_out - pd.Timedelta(days=1): fund.append(0.0); fundp.append(0.0); miss += 1; continue
    fund.append(FB[s][r.i_in:r.i_out].sum()); o_ = D[s].open.values; fundp.append((FB[s][r.i_in:r.i_out] * o_[r.i_in:r.i_out] / o_[r.i_in]).sum())
ev["fund"] = fund; ev["fundp"] = fundp; ev["retf"] = ev.ret - ev.fund; ev["miss"] = False
mask_miss = np.array([(s not in F) or cov[s][0] > t + pd.Timedelta(days=1) or cov[s][1] < D[s].open_date.iloc[min(o, len(D[s]) - 1)] - pd.Timedelta(days=1) for s, t, o in zip(ev.asset, ev.t_in, ev.i_out)]); ev["miss"] = mask_miss


def with_ret(e, col): return e.assign(ret=e[col])


def portfolio(ev, el, col):
    cols = {}
    for s, e in ev.groupby("asset"):
        d = D[s]; o = d.open.values; r = np.zeros(len(d)); ix = pd.DatetimeIndex(d.open_date)
        for i0, i1, m in zip(e.i_in, e.i_out, e.miss):
            r[i0:i1] = o[i0 + 1:i1 + 1] / o[i0:i1] - 1; r[i0] -= FEE; r[i1 - 1] -= FEE
            if col == "retf" and not m and s in FB: r[i0:i1] -= FB[s][i0:i1]
        cols[s] = pd.Series(r, index=ix)
    P = pd.DataFrame(cols).sort_index(); P = P[P.index >= "2020-02-01"]
    mask = pd.DataFrame({s: [bool(el.loc[p, s]) if p in el.index else False for p in P.index.to_period("M")] for s in el.columns}, index=P.index)
    allc = pd.DataFrame({s: pd.Series(0.0, index=pd.DatetimeIndex(D[s].open_date)) for s in el.columns}).sort_index(); allc = allc[allc.index >= "2020-02-01"]
    num = P.reindex(allc.index).fillna(0.0).where(mask.reindex(allc.index, fill_value=False)).sum(axis=1); den = mask.reindex(allc.index, fill_value=False).sum(axis=1)
    return (num / den.where(den > 0)).dropna()


def uncond(el, H=24):
    """mean funding over a 24-bar window starting at every eligible bar, pooled over coins"""
    tot, n = 0.0, 0
    for s in F:
        d = D[s]; t = pd.DatetimeIndex(d.open_date); ok = np.array([bool(el.loc[p, s]) if p in el.index else False for p in t.to_period("M")]) & (t >= "2020-02-01")
        c = np.r_[0, np.cumsum(FB[s])]; idx = np.flatnonzero(ok & (np.arange(len(d)) + H < len(d))); inside = (t[idx] >= cov[s][0] + pd.Timedelta(days=1)) & (t[idx] <= cov[s][1] - pd.Timedelta(days=5)); idx = idx[inside]
        if len(idx): tot += (c[idx + H] - c[idx]).sum(); n += len(idx)
    return tot / n


def main():
    pd.set_option("display.width", 250)
    el = eligibility(TOPN); ok = ev[~ev.miss]
    print(f"{len(ev)} trades, funding missing for {int(ev.miss.sum())} trades ({100*ev.miss.mean():.1f} %); {len(F)} coins with funding files")
    f = ok.fund
    print(f"funding paid per trade: mean {100*f.mean():.3f} pts, median {100*f.median():.3f}, 5th/95th pct {100*f.quantile(.05):.3f}/{100*f.quantile(.95):.3f}; positive in {(f>0).mean():.0%} of trades")
    fp = ok.fundp; ep = ok.ret - fp; print(f"notional follows the price: funding mean {100*fp.mean():.3f} pts, median {100*fp.median():.3f}, 1st/99th pct {100*fp.quantile(.01):.2f}/{100*fp.quantile(.99):.2f}; net mean {100*ep.mean():.3f} % ; trimmed (1 %-99 %) funding mean {100*f[(f>f.quantile(.01))&(f<f.quantile(.99))].mean():.3f} pts")
    bp = boot_mean(ev.assign(ret=ev.ret - ev.fundp)); print(f"  net mean with price-following notional {100*(ev.ret-ev.fundp).mean():.3f} %, week-block 5th pct {100*bp[0]:.3f}")
    u = uncond(el); print(f"same 24-bar funding on all eligible bars: mean {100*u:.3f} pts (breakout trades {100*f.mean():.3f})")
    ev2 = ev.assign(ret_before=ev.ret); ev2["ret"] = ev2.retf
    res = [line("ALL", ev2), line("ALIVE", ev2[ev2.grp == "ALIVE"]), line("DEAD", ev2[ev2.grp == "DEAD"]), line("NEW coins", ev2[ev2.new]), line("OLD coins", ev2[~ev2.new]), line("ALL 2022+", ev2[ev2.t_in >= "2022-01-01"]), line("NEW 2022+", ev2[ev2.new & (ev2.t_in >= "2022-01-01")])]
    R = pd.DataFrame(res); print(R.round(3).to_string(index=False)); print("before funding ALL:", round(100 * ev.ret.mean(), 3), " OLD:", round(100 * ev[~ev.new].ret.mean(), 3), " NEW:", round(100 * ev[ev.new].ret.mean(), 3))
    Y = ev2.assign(y=ev2.t_in.dt.year).groupby("y").apply(lambda x: pd.Series(dict(n=len(x), before=100 * x.ret_before.mean(), after=100 * x.retf.mean(), fund=100 * x.fund.mean())), include_groups=False); print(Y.round(2).to_string())
    pa, pb = portfolio(ev, el, "ret"), portfolio(ev, el, "retf"); sh = lambda r: r.mean() / r.std() * np.sqrt(BPY)
    s_a, s_b = sh(pa), sh(pb); s22a, s22b = sh(pa[pa.index >= "2022-01-01"]), sh(pb[pb.index >= "2022-01-01"]); eq = (1 + pb).cumprod()
    print(f"portfolio Sharpe without funding {s_a:.2f} (2022+ {s22a:.2f}), with funding {s_b:.2f} (2022+ {s22b:.2f}); with funding ann {eq.iloc[-1]**(BPY/len(pb))-1:.3f}, maxdd {(eq/eq.cummax()-1).min():.2f}")
    F1 = R.loc[0, "mean_pct"] > 0 and R.loc[0, "boot5"] > 0; drag = 100 * f.mean(); F2 = drag > 0.5
    verdict = "holds" if F1 and not F2 else "weakened" if F1 else "fails"
    print(f"F1 {F1}, F2 material {F2} (drag {drag:.3f} pts) -> verdict: {verdict}")
    json.dump(dict(n=len(ev), missing=int(ev.miss.sum()), coins=len(F), fund=dict(pf_mean=100 * fp.mean(), pf_median=100 * fp.median(), pf_net=100 * (ev.ret - ev.fundp).mean(), pf_boot5=100 * bp[0], trim=100 * f[(f > f.quantile(.01)) & (f < f.quantile(.99))].mean(), mean=100 * f.mean(), median=100 * f.median(), p5=100 * f.quantile(.05), p95=100 * f.quantile(.95), pos=float((f > 0).mean()), uncond=100 * u),
                   groups=R.to_dict("records"), before=dict(all=100 * ev.ret.mean(), old=100 * ev[~ev.new].ret.mean(), new=100 * ev[ev.new].ret.mean()), by_year=Y.reset_index().to_dict("records"),
                   portfolio=dict(sharpe_before=s_a, sharpe_after=s_b, sharpe22_before=s22a, sharpe22_after=s22b, ann_after=float(eq.iloc[-1] ** (BPY / len(pb)) - 1), maxdd_after=float((eq / eq.cummax() - 1).min())),
                   F1=bool(F1), F2=bool(F2), verdict=verdict), open(f"{OUT}/pit_funding.json", "w"), indent=1, default=float)
    ev.to_csv(f"{OUT}/pit_funding_trades.csv", index=False)


if __name__ == "__main__": main()
