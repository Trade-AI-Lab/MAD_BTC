"""
Same breakout and BTC-trend gate study on OTHER coins: 52 Binance USDT perpetuals from quant_crypto/data/perp_universe_1h
(2020-2026-09-30, 4h bars rebuilt by export_perp_4h.py; includes delisted LUNA, EOS, MATIC), without the 8 coins of the main study and
without PAXG/XAU/XAG. Rules and gates are those of the main study, nothing refitted. Costs 0.1 %/side as before; perpetual funding is NOT modelled.
Parts: (1) the breakout itself, (2) each gate-side as in run_market_state.py, (3) the frozen gate BTC > SMA50d, (4) walk-forward choice of the gate (yearly from 2021),
(5) week-block bootstrap of kept - vetoed (trades of one week and many coins are correlated, so the permutation p is optimistic).
Usage: python run_newdata.py <dir with perp-<SYM>-4h.pkl>
"""
import sys, glob
from core import *
import core
from run_breakout import breakout_events
rng = np.random.default_rng(21)
SRC = sys.argv[1]; W50, W200, Y1 = 300, 1200, 2190
OLD = set(ASSETS) | {"PAXGUSDT", "XAUUSDT", "XAGUSDT"}
syms = sorted(os.path.basename(f).split("-")[1] for f in glob.glob(f"{SRC}/perp-*-4h.pkl")); NEW = [s for s in syms if s not in OLD]
for s in syms:
    core._dfs["P_" + s] = pd.read_pickle(f"{SRC}/perp-{s}-4h.pkl").sort_values("open_date").reset_index(drop=True)
A = ["P_" + s for s in NEW]; BTC = "P_BTCUSDT"
TRADE = {"btc200", "btc50", "own200", "breadth"}


def sma_flag(c, w):
    m = c.rolling(w).mean(); return (c > m).where(m.notna()).astype(float)


def states():
    S = {}
    for a in A:
        d = df_of(a); c = d["close"]; ix = pd.DatetimeIndex(d["open_date"])
        S[a] = pd.DataFrame({"own200": sma_flag(c, W200), "above50": sma_flag(c, W50)}).shift(1).set_axis(ix)
    b = df_of(BTC); c = b["close"]; ix = pd.DatetimeIndex(b["open_date"]); rv = np.log(c).diff().rolling(180).std(); med = rv.rolling(Y1, min_periods=1000).median()
    hi = c.rolling(Y1, min_periods=1000).max()
    g = pd.DataFrame({"btc200": sma_flag(c, W200), "btc50": sma_flag(c, W50), "hivol": (rv > med).where(med.notna()).astype(float), "btcdd": (c < 0.8 * hi).where(hi.notna()).astype(float)}).shift(1).set_axis(ix)
    ab = pd.concat([S[a]["above50"].rename(a) for a in A], axis=1); br = ab.mean(axis=1, skipna=True).where(ab.notna().sum(axis=1) >= 4)
    g["breadth"] = (br > 0.5).astype(float).where(br.notna())
    return S, g


def build(vol):
    S, g = states(); parts = []
    for a in A:
        d = df_of(a); ev = breakout_events(a, 12, 24, vol).reset_index(drop=True)
        if not len(ev): continue
        t = pd.DatetimeIndex(d["open_date"].values[ev["i_in"].values]); ev["asset"] = a; ev["t_in"] = t; ev["t_out"] = d["open_date"].values[ev["i_out"].values]
        gs = g.reindex(t, method="ffill"); gs.index = ev.index; ev = pd.concat([ev, gs], axis=1); ev["own200"] = S[a]["own200"].reindex(t).values; parts.append(ev)
    ev = pd.concat(parts).sort_values("t_in").reset_index(drop=True); cols = ["btc200", "btc50", "hivol", "btcdd", "breadth", "own200"]
    return ev.dropna(subset=cols), cols


def port(ev, since=None):
    r = pd.concat([curve(a, ev[ev.asset == a]).ret for a in A], axis=1).mean(axis=1); r.index = pd.to_datetime(r.index)
    return r if since is None else r[r.index >= since]


def bh(since):
    r = pd.concat([buyhold(a).rename(a) for a in A], axis=1); r.index = pd.to_datetime(r.index); r = r[r.index >= since].mean(axis=1); return r


def wk_diff(k, v, B=2000):
    """week-block bootstrap of mean(kept) - mean(vetoed): returns 5th percentile and share of draws <= 0."""
    wk = lambda e: e.assign(w=e.t_in.dt.to_period("W")).groupby("w").ret.agg(["sum", "count"])
    a, b = wk(k), wk(v); w = a.index.union(b.index); a = a.reindex(w, fill_value=0); b = b.reindex(w, fill_value=0); idx = np.arange(len(w)); out = []
    for _ in range(B):
        s = rng.choice(idx, len(idx))
        if a["count"].values[s].sum() and b["count"].values[s].sum(): out.append(a["sum"].values[s].sum() / a["count"].values[s].sum() - b["sum"].values[s].sum() / b["count"].values[s].sum())
    out = np.array(out); return float(np.percentile(out, 5)), float((out <= 0).mean())


def line(rule, name, ev_all, ev_k, since):
    r = port(ev_k, since); s = stats(r); n = len(ev_k)
    return dict(rule=rule, variant=name, n=n, mean=ev_k.ret.mean(), win=(ev_k.ret > 0).mean(), ann=s["ann"], sharpe=s["sharpe"], dd=s["maxdd"], dsr=weekly_dsr(r, 26))


def main(sfx=""):
    pd.set_option("display.width", 250); rows, gate_rows, ch_rows, yr_rows = [], [], [], []
    print(len(A), "coins:", " ".join(NEW))
    for rname, vol in (("green", False), ("frozen", True)):
        ev, cols = build(vol); first = ev.t_in.min(); since = pd.Timestamp("2021-01-01"); evs = ev[ev.t_in >= since]
        # (1) the breakout itself
        b = bh(since); sb = stats(b)
        rows.append(line(rname, "breakout, no gate", ev, evs, since)); rows[-1].update(note=f"B&H equal weight: ann {sb['ann']:.2f} sharpe {sb['sharpe']:.2f} dd {sb['maxdd']:.2f}")
        print(f"\n== {rname}: {len(evs)} trades since 2021 on {evs.asset.nunique()} coins; B&H same coins: ann {sb['ann']:.2f}, Sharpe {sb['sharpe']:.2f}, DD {sb['maxdd']:.2f}")
        # (2) every gate side (full sample of the new data)
        for c in cols:
            for side in (1.0, 0.0):
                m = evs[c] == side; k, v = evs[m], evs[~m]
                if len(k) < 30 or len(v) < 30: continue
                perm = np.array([rng.choice(evs.ret.values, len(k), replace=False).mean() for _ in range(2000)]); b5, pb = wk_diff(k, v)
                sk = stats(port(k, since))
                gate_rows.append(dict(rule=rname, gate=c, side="on" if side else "off", n_kept=len(k), mean_kept=k.ret.mean(), mean_vetoed=v.ret.mean(), p_random=(perm >= k.ret.mean()).mean(),
                                      diff_boot5=b5, p_boot=pb, sharpe_kept=sk["sharpe"], dd_kept=sk["maxdd"]))
        # (3) frozen gate and the three other trend gates, fixed
        for g in ("btc50", "btc200", "breadth", "own200"):
            k = evs[evs[g] == 1.0]; v = evs[evs[g] == 0.0]; b5, pb = wk_diff(k, v)
            rows.append(line(rname, f"fixed {g}-on", ev, k, since)); rows[-1].update(note=f"week-bootstrap kept-vetoed 5th pct {b5:.4f}, p {pb:.3f}")
        # year by year and by half for the frozen gate
        e2 = evs.assign(y=evs.t_in.dt.year)
        for y, gy in e2.groupby("y"):
            yr_rows.append(dict(rule=rname, period=str(y), n_kept=int((gy.btc50 == 1).sum()), n_vetoed=int((gy.btc50 == 0).sum()), mean_kept=gy[gy.btc50 == 1].ret.mean(), mean_vetoed=gy[gy.btc50 == 0].ret.mean()))
        for lab, sub in (("2021-2023", evs[evs.t_in < "2024-01-01"]), ("2024-2026", evs[evs.t_in >= "2024-01-01"])):
            kk, vv = sub[sub.btc50 == 1], sub[sub.btc50 == 0]; b5, pb = wk_diff(kk, vv)
            yr_rows.append(dict(rule=rname, period=lab, n_kept=len(kk), n_vetoed=len(vv), mean_kept=kk.ret.mean(), mean_vetoed=vv.ret.mean(), diff_boot5=b5, p_boot=pb))
        # (4) walk-forward choice of the gate
        K, Bk = [], []
        for y in range(2021, 2027):
            t0 = pd.Timestamp(f"{y}-01-01"); t1 = pd.Timestamp(f"{y+1}-01-01"); tr = ev[ev.t_out + EMBARGO < t0.to_datetime64()]; te = ev[(ev.t_in >= t0) & (ev.t_in < t1)]
            if not len(te): continue
            best, bm = None, tr.ret.mean() if len(tr) else -9
            for c in cols:
                for s in (1.0, 0.0):
                    kk = tr[tr[c] == s]
                    if len(kk) >= 30 and kk.ret.mean() > bm: best, bm = (c, s), kk.ret.mean()
            kt = te if best is None else te[te[best[0]] == best[1]]
            ch_rows.append(dict(rule=rname, year=y, choice="none" if best is None else f"{best[0]}-{'on' if best[1] else 'off'}", n_kept=len(kt), n_test=len(te), mean_all=te.ret.mean(), mean_kept=kt.ret.mean() if len(kt) else np.nan,
                                mean_btc50on=te[te.btc50 == 1].ret.mean(), mean_btc50off=te[te.btc50 == 0].ret.mean()))
            K.append(kt); Bk.append(te)
        rows.append(line(rname, "gate chosen each year from earlier data", ev, pd.concat(K), since))
    res = pd.DataFrame(rows); gr = pd.DataFrame(gate_rows); cr = pd.DataFrame(ch_rows)
    print(res.round(3).to_string(index=False)); print(gr.round(3).to_string(index=False)); print(cr.round(3).to_string(index=False))
    pd.DataFrame(yr_rows).to_csv("results/newdata_years" + sfx + ".csv", index=False); res.to_csv("results/newdata_summary" + sfx + ".csv", index=False); gr.to_csv("results/newdata_gates" + sfx + ".csv", index=False); cr.to_csv("results/newdata_wf_choices" + sfx + ".csv", index=False)


if __name__ == "__main__":
    main()
