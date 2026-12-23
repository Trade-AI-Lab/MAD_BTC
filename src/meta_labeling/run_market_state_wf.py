"""
Walk-forward test of the market-state gate. Each year from 2021: among 12 gate-sides + "none", pick the one with the best mean net
return per trade on events whose exit + 2 days precedes the block (>= 30 kept events needed); apply it to the block's entries.
Also: (a) fixed a-priori gate btc50-on tested only on 2021+ ; (b) Sharpe of random vetoes of the same size (exposure-matched) ;
(c) correlation between the trend gates ; (d) all gates trend-on together.
Trials for DSR: 13 candidates x 2 rules = 26.
"""
from core import *
from run_market_state import build, port, gate_sides
rng = np.random.default_rng(11)
pd.set_option("display.width", 250)
rows = []; choices = []
for rname, vol in (("green", False), ("frozen", True)):
    ev, cols = build(vol); GS = gate_sides(cols)
    print(f"\n== {rname}: gate correlation (events)"); print(ev[["btc200", "btc50", "own200", "breadth"]].corr().round(2).to_string())
    kept_all = []; base_all = []; sel_all = []
    for y in range(2021, 2027):
        t0 = pd.Timestamp(f"{y}-01-01"); t1 = pd.Timestamp(f"{y+1}-01-01")
        tr = ev[ev.t_out + EMBARGO < t0.to_datetime64()]; te = ev[(ev.t_in >= t0) & (ev.t_in < t1)]
        if len(te) == 0: continue
        best, bm = None, tr.ret.mean()
        for c, s in GS:
            k = tr[tr[c] == s]
            if len(k) >= 30 and k.ret.mean() > bm: best, bm = (c, s), k.ret.mean()
        kt = te if best is None else te[te[best[0]] == best[1]]
        choices.append(dict(rule=rname, year=y, choice="none" if best is None else f"{best[0]}-{'on' if best[1] else 'off'}", n_test=len(te), n_kept=len(kt),
                            mean_all=te.ret.mean(), mean_kept=kt.ret.mean() if len(kt) else np.nan))
        kept_all.append(kt); base_all.append(te)
    K = pd.concat(kept_all); B = pd.concat(base_all); t_start = B.t_in.min()
    def pr(ev_):
        r = port(ev_); return r[r.index >= pd.Timestamp("2021-01-01")]
    rb, rk = pr(B), pr(K); sb, sk = stats(rb), stats(rk)
    # random veto of the same size
    sh = []
    for _ in range(300):
        idx = rng.choice(len(B), len(K), replace=False); sh.append(stats(pr(B.iloc[idx]))["sharpe"])
    p_rand = float((np.array(sh) >= sk["sharpe"]).mean())
    rows.append(dict(rule=rname, variant="unfiltered", n=len(B), mean=B.ret.mean(), sharpe=sb["sharpe"], dd=sb["maxdd"], ann=sb["ann"], p_rand=np.nan, dsr=weekly_dsr(rb, 26)))
    rows.append(dict(rule=rname, variant="WF-selected gate", n=len(K), mean=K.ret.mean(), sharpe=sk["sharpe"], dd=sk["maxdd"], ann=sk["ann"], p_rand=p_rand, dsr=weekly_dsr(rk, 26)))
    for g in ("btc50", "btc200", "breadth", "own200"):
        k = B[B[g] == 1.0]; r = pr(k); s = stats(r); shg = [stats(pr(B.iloc[rng.choice(len(B), len(k), replace=False)]))["sharpe"] for _ in range(300)]
        rows.append(dict(rule=rname, variant=f"fixed {g}-on (2021+)", n=len(k), mean=k.ret.mean(), sharpe=s["sharpe"], dd=s["maxdd"], ann=s["ann"], p_rand=float((np.array(shg) >= s["sharpe"]).mean()), dsr=weekly_dsr(r, 26)))
    k = B[(B.btc50 == 1) & (B.breadth == 1) & (B.own200 == 1) & (B.btc200 == 1)]; r = pr(k); s = stats(r)
    rows.append(dict(rule=rname, variant="all 4 trend gates on", n=len(k), mean=k.ret.mean(), sharpe=s["sharpe"], dd=s["maxdd"], ann=s["ann"], p_rand=np.nan, dsr=weekly_dsr(r, 26)))
    # BH exposure matched for the kept sample: buy & hold 8 coins at the exposure of kept trades (info only)
res = pd.DataFrame(rows); ch = pd.DataFrame(choices)
print(res.round(3).to_string(index=False)); print(ch.round(3).to_string(index=False))
res.to_csv("results/market_state_wf.csv", index=False); ch.to_csv("results/market_state_wf_choices.csv", index=False)
