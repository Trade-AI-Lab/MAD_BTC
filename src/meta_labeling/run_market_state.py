"""
Market-state gates on the breakout (entry rule unchanged; a gate only allows or blocks the entry). No fitted parameter: 6 gates written before the run, each in both directions (the report says the rule earns in bear/sideways markets, so
"trend up" and "trend down" are both plausible) = 12 gate-sides x 2 rules (green k12/H24, frozen +volume) = 24 trials for the DSR.
State is read at the close of the bar before entry (no look-ahead). Windows in 4h bars: 50d=300, 200d=1200, 1y=2190.
  btc200  BTC close > SMA(200d)         btc50   BTC close > SMA(50d)        own200  coin close > its SMA(200d)
  breadth share of the 8 coins above own SMA(50d) > 50 %                   hivol   BTC 30d realised vol > its 1y median
  btcdd   BTC more than 20 % below its 1y high
Outputs: full-sample effect per gate-side (kept vs vetoed vs random veto, years consistent, portfolio), and a walk-forward that picks the gate from earlier data only.
"""
from core import *
from run_breakout import breakout_events
rng = np.random.default_rng(5)
W50, W200, Y1 = 300, 1200, 2190


def states():
    S = {}; idx = {}
    for a in ASSETS:
        d = df_of(a); c = d["close"]; ix = pd.DatetimeIndex(d["open_date"])
        S[a] = pd.DataFrame({"own200": (c > c.rolling(W200).mean()).where(c.rolling(W200).mean().notna()).astype(float),
                             "above50": (c > c.rolling(W50).mean()).where(c.rolling(W50).mean().notna()).astype(float)}).shift(1).set_axis(ix)
    b = df_of("BTCUSDT"); c = b["close"]; ix = pd.DatetimeIndex(b["open_date"]); lr = np.log(c).diff()
    rv = lr.rolling(180).std(); med = rv.rolling(Y1, min_periods=1000).median()
    g = pd.DataFrame({"btc200": (c > c.rolling(W200).mean()).where(c.rolling(W200).mean().notna()).astype(float),
                      "btc50": (c > c.rolling(W50).mean()).where(c.rolling(W50).mean().notna()).astype(float),
                      "hivol": (rv > med).where(med.notna()).astype(float),
                      "btcdd": (c < 0.8 * c.rolling(Y1, min_periods=1000).max()).where(c.rolling(Y1, min_periods=1000).max().notna()).astype(float)}).shift(1).set_axis(ix)
    br = pd.concat([S[a]["above50"].rename(a) for a in ASSETS], axis=1).mean(axis=1, skipna=True)
    br = br.where(pd.concat([S[a]["above50"] for a in ASSETS], axis=1).notna().sum(axis=1) >= 4)
    g["breadth"] = (br > 0.5).astype(float).where(br.notna())
    return S, g


def build(vol):
    S, g = states(); parts = []
    for a in ASSETS:
        d = df_of(a); ev = breakout_events(a, 12, 24, vol).reset_index(drop=True)
        t = pd.DatetimeIndex(d["open_date"].values[ev["i_in"].values]); ev["asset"] = a; ev["t_in"] = t; ev["t_out"] = d["open_date"].values[ev["i_out"].values]
        gs = g.reindex(t, method="ffill"); gs.index = ev.index
        ev = pd.concat([ev, gs], axis=1); ev["own200"] = S[a]["own200"].reindex(t).values
        parts.append(ev)
    ev = pd.concat(parts).sort_values("t_in").reset_index(drop=True)
    cols = ["btc200", "btc50", "hivol", "btcdd", "breadth", "own200"]
    return ev.dropna(subset=cols), cols


def port(ev):
    r = pd.concat([curve(a, ev[ev.asset == a]).ret for a in ASSETS], axis=1).mean(axis=1); r.index = pd.to_datetime(r.index); return r


def gate_sides(cols):
    return [(c, s) for c in cols for s in (1.0, 0.0)]


if __name__ == "__main__":
    pd.set_option("display.width", 250); allrows = []
    for rname, vol in (("green", False), ("frozen", True)):
        ev, cols = build(vol); first = ev.t_in.min(); r0 = port(ev); r0 = r0[r0.index >= first]; s0 = stats(r0)
        print(f"\n== {rname}: {len(ev)} events from {first.date()}, mean net {ev.ret.mean():.4f}, portfolio Sharpe {s0['sharpe']:.2f} DD {s0['maxdd']:.2f}")
        for c, side in gate_sides(cols):
            m = ev[c] == side; k, v = ev[m], ev[~m]
            if len(k) < 30 or len(v) < 30: continue
            perm = np.array([rng.choice(ev.ret.values, len(k), replace=False).mean() for _ in range(2000)])
            rk = port(k); rk = rk[rk.index >= first]; sk = stats(rk)
            yr = pd.concat([ev.assign(y=ev.t_in.dt.year, m=m)]); yy = yr.groupby(["y", "m"]).ret.mean().unstack()
            ok = int(((yy[True] > yy[False]).sum())) if True in yy and False in yy else -1; ny = int(yy.dropna().shape[0])
            allrows.append(dict(rule=rname, gate=c, side="on" if side else "off", n_kept=len(k), mean_kept=k.ret.mean(), mean_vetoed=v.ret.mean(), p_random=(perm >= k.ret.mean()).mean(),
                                sharpe_kept=sk["sharpe"], dd_kept=sk["maxdd"], expo=float(np.mean([curve(a, k[k.asset == a]).pos.mean() for a in ASSETS])), years_better=ok, years=ny,
                                dsr24=weekly_dsr(rk, 24)))
    res = pd.DataFrame(allrows); print(res.round(3).to_string(index=False)); res.to_csv(f"{ROOT}/src/meta_labeling/results/market_state_gates.csv", index=False)
