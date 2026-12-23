"""
Daily net-return series of every strategy of the report, rebuilt with the code of the studies (nothing refitted), for the synthesis table and curves.
Two runs (the study modules read sys.argv[1] at import):
  python synthesis_series.py crypto <dir with perp-<SYM>-4h.pkl>   -> results/synthesis_series_crypto.csv  (8 coins and 50 perps, 4h results summed to calendar days)
  python synthesis_series.py trad   <dir with etf-*/fut-*-1d.pkl>   -> results/synthesis_series_trad.csv    (ETF / futures, trading days)
Leading zero-return bars (before a strategy has a position or a signal) are trimmed so that each series starts at its first live day.
"""
import sys
import numpy as np, pandas as pd

PART = sys.argv.pop(1)  # leaves <dir> in sys.argv[1] for the study modules
OUT = f"results/synthesis_series_{PART}.csv"


def daily(r):
    r = pd.Series(np.asarray(r.values, float), index=pd.to_datetime(r.index)); return (1 + r).groupby(r.index.floor("D")).prod() - 1


def trim(r):
    nz = np.flatnonzero(r.values != 0); return r.iloc[nz[0]:] if len(nz) else r


def crypto():
    import run_tsmom_crypto as TC
    import run_tsmom as T
    import run_newdata as N
    import run_market_state as M
    from core import ASSETS, all_events, curve, buyhold, df_of
    from run_breakout import breakout_events
    S = {}
    # ---- 8 coins, 4h
    S["bh_btc"] = daily(buyhold("BTCUSDT"))
    S["bh_8"] = daily(pd.concat([buyhold(a) for a in ASSETS], axis=1).mean(axis=1))
    sl = []
    for lb in (5, 10, 20):
        ev = all_events(lb); sl.append(pd.concat([curve(a, ev[ev.asset == a]).ret for a in ASSETS], axis=1).mean(axis=1))
    S["mad_all_ens"] = daily(sum(sl) / 3)  # all MAD trades, lookbacks 5/10/20 as equal sleeves
    for nm, vol in (("green", False), ("frozen", True)):
        ev = {a: breakout_events(a, 12, 24, vol) for a in ASSETS}
        S[f"bo_{nm}"] = daily(pd.concat([curve(a, e).ret for a, e in ev.items()], axis=1).mean(axis=1))
        e2, _ = M.build(vol); S[f"bo_{nm}_btc50"] = daily(M.port(e2[e2.btc50 == 1.0]))
    # ---- 50 perps, 4h (as in run_newdata: events since 2021)
    for nm, vol in (("green", False), ("frozen", True)):
        e2, _ = N.build(vol); e2 = e2[e2.t_in >= pd.Timestamp("2021-01-01")]
        S[f"p_bo_{nm}"] = daily(N.port(e2, pd.Timestamp("2021-01-01"))); S[f"p_bo_{nm}_btc50"] = daily(N.port(e2[e2.btc50 == 1.0], pd.Timestamp("2021-01-01")))
    S["p_bh"] = daily(N.bh(pd.Timestamp("2021-01-01")))
    # ---- 12-month trend with volatility targeting (daily bars)
    AS = {k: T.A2(k) for k in TC.SEC}
    groups = {"btc": ["c-BTCUSDT"], "8": ["c-" + a for a in ASSETS], "50": ["p-" + s for s in TC.NEW]}
    for g, keys in groups.items():
        for sig, ls, nm in (("ts252", False, "tr"), ("long", False, "trbench")):
            r = pd.concat([pd.Series(T.netr(AS[k], AS[k].S[sig], ls), index=AS[k].idx) for k in keys], axis=1).mean(axis=1)
            S[f"{nm}_{g}"] = trim(r)
    return S


def trad():
    import run_otherassets as O
    import run_tsmom as T
    A = {k: O.Asset(k) for k in sorted(set(sum(O.G.values(), []))) if __import__("os").path.exists(f"{O.SRC}/{k}-1d.pkl")}
    S = {}
    for g in ("ETF all", "FUT all"):
        keys = [k for k in O.G[g] if k in A]; tag = "etf" if g.startswith("ETF") else "fut"
        S[f"bh_{tag}"] = trim(O.mat([pd.Series(A[k].r, index=A[k].idx) for k in keys]).mean(axis=1))
        for spec in ("L20", "ens"):
            for ls in (False, True):
                if spec == "ens" and ls: continue
                S[f"mad_{spec}_{'ls' if ls else 'long'}_{tag}"] = trim(O.mat([pd.Series(O.net(A[k], O.side(A[k].P[spec], ls)), index=A[k].idx) for k in keys]).mean(axis=1))
    A2 = {k: T.A2(k) for k in A}; keys = list(A2)
    S["bh_75"] = trim(O.mat([pd.Series(A[k].r, index=A[k].idx) for k in keys]).mean(axis=1))
    for sig, ls, nm in (("long", False, "trbench"), ("ts252", False, "tr_ts252"), ("ts252", True, "tr_ts252_ls"), ("ens", False, "tr_ens"), ("mad63", False, "tr_mad63")):
        S[f"{nm}_75"] = trim(O.mat([pd.Series(T.netr(A2[k], A2[k].S[sig], ls), index=A2[k].idx) for k in keys]).mean(axis=1))
    return {k: v for k, v in S.items()}


if __name__ == "__main__":
    S = crypto() if PART == "crypto" else trad()
    if PART == "trad": S = {k: pd.Series(v.values, index=pd.to_datetime(v.index).floor("D")) for k, v in S.items()}
    pd.DataFrame(S).to_csv(OUT)
    for k, v in S.items(): print(k, v.index[0].date(), v.index[-1].date(), len(v))
