"""
Cumulative return of the frozen strategies against BTC buy-and-hold, on all data up to the last complete bar (forward period included).
Nothing is refitted: the trades come from the frozen code (breakout_events, run_market_state.build/port, frozen_pit.all_trades/gate).
  8 coins (spot, data/): BTC buy-and-hold, frozen breakout (equal weight 1/8, cash when flat), same with the BTC > 50-day gate (frozen 2026-12-14).
  Point-in-time top 50 (perpetuals, data/perp_pit_live): equal weight 1/50 per eligible coin (cash when flat), same with the BTC > 300-bar mean gate.
Trades still open at the last bar are not in the curves (breakout_events skips them); a trade of an ended coin is scored at its last close.
Run after update_forward.py (it refreshes both data sets). Writes results/curves_vs_btc.csv (daily net returns) and results/curves_vs_btc.json (stats).
"""
import json
import numpy as np, pandas as pd
from core import ASSETS, curve, buyhold, df_of, FEE, BPY
from run_breakout import breakout_events
import run_market_state as M
import frozen_pit as FP

OUT = "results/curves_vs_btc"
FWD = pd.Timestamp(json.load(open("results/frozen_breakout.json"))["freeze_ts"])  # first forward bar of the oldest freeze


def daily(r):
    r = pd.Series(np.asarray(r.values, float), index=pd.to_datetime(r.index)); return (1 + r).groupby(r.index.floor("D")).prod() - 1


def pit_port(ev, el):
    """equal weight 1/50 per eligible coin of the month, cash for empty slots (as run_pit_volweight EW)"""
    cols = {}
    for s, e in ev.groupby("asset"):
        d = FP.DATA[s]; o = d.open.values; c = d.close.values; r = np.zeros(len(d))
        for i0, i1, eo in zip(e.i_in.astype(int), e.i_out.astype(int), e.ended_open):
            if eo:  # ended coin: exit at the last close
                o2 = np.r_[o, c[-1]]; r[i0:i1 + 1] = o2[i0 + 1:i1 + 2] / o2[i0:i1 + 1] - 1; r[i0] -= FEE; r[i1] -= FEE
            else:
                r[i0:i1] = o[i0 + 1:i1 + 1] / o[i0:i1] - 1; r[i0] -= FEE; r[i1 - 1] -= FEE
        cols[s] = pd.Series(r, index=pd.DatetimeIndex(d.open_date))
    P = pd.DataFrame(cols).sort_index(); P = P[P.index >= "2020-02-01"].fillna(0.0)
    W = el.reindex(P.index.to_period("M")).reindex(columns=P.columns).fillna(False).values.astype(float) / FP.TOPN
    return pd.Series((W * P.values).sum(axis=1), index=P.index)


def stats(r):
    eq = (1 + r).cumprod(); yrs = len(r) / 365
    return dict(start=str(r.index[0].date()), end=str(r.index[-1].date()), total=float(eq.iloc[-1] - 1), cagr=float(eq.iloc[-1] ** (1 / yrs) - 1),
                sharpe=float(r.mean() / r.std() * np.sqrt(365)), maxdd=float((eq / eq.cummax() - 1).min()))


def main():
    S = {"btc": daily(buyhold("BTCUSDT"))}
    ev8 = {a: breakout_events(a, 12, 24, True) for a in ASSETS}
    S["bo8"] = daily(pd.concat([curve(a, e).ret for a, e in ev8.items()], axis=1).mean(axis=1))
    e2, _ = M.build(True); S["bo8_btc50"] = daily(M.port(e2[e2.btc50 == 1.0]))
    el = FP.eligibility(); ev = FP.all_trades(el); g = FP.gate(ev)
    S["pit50"] = daily(pit_port(ev, el)); S["pit50_gate"] = daily(pit_port(ev[g == 1.0], el))
    df = pd.DataFrame(S); df = df[df.index >= "2019-01-01"]; df.to_csv(f"{OUT}.csv")
    last = df.index[-1]; out = {"last_day": str(last.date()), "forward_from": str(FWD.ceil("D").date()) + " (first full day after the breakout freeze " + str(FWD) + ")",
                                "n_open_excluded": "trades open at the last bar are not counted"}
    for k in S:
        r = df[k].dropna(); r = r[r.index >= ("2020-02-01" if k.startswith("pit") else "2019-01-01")]
        out[k] = dict(full=stats(r), since2022=stats(r[r.index >= "2022-01-01"]), forward=stats(r[r.index >= FWD.ceil("D")]))
    # same windows for BTC as the PIT panel
    b = df.btc[df.index >= "2020-02-01"]; out["btc_2020"] = dict(full=stats(b))
    json.dump(out, open(f"{OUT}.json", "w"), indent=1)
    for k in S: print(f"{k:11s}", {w: {m: round(v, 3) for m, v in out[k][w].items() if m in ('total', 'cagr', 'sharpe', 'maxdd')} for w in ("full", "since2022", "forward")})
    print("last day", last.date(), "| btc 2020-02+:", {m: round(v, 3) for m, v in out["btc_2020"]["full"].items() if m in ("total", "cagr", "sharpe", "maxdd")})


if __name__ == "__main__":
    main()
