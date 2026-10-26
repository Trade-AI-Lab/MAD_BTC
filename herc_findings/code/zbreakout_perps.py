"""The MAD_BTC volatility-scaled breakout on the point-in-time top-10 Binance perps. PREREG [2026-10-26] #1. One frozen rule, no search.

    hourly perps -> UTC 4-hour bars -> `zbreakout.entry_flags` (a member of the monthly top-10 at the entry bar) -> 24-bar holds without overlap
    -> hourly net return, funding paid, equal weight over the members of the hour, minus the exposure-matched hold
    gates at 20 bps: excess Newey-West t >= 2 and DSR(N = 12) >= 0.95; common-offset null p < 0.05; positive at 30 bps in both halves;
    coins outside MAD_BTC's 8: trade t (month clusters) >= 1.65 with at least 100 trades

    uv run python research/zbreakout_perps.py
"""

from __future__ import annotations

import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from herc_llm.validation.cpcv import deflated_sharpe_ratio                      # noqa: E402
from research import crypto_hourly_search as hs                                 # noqa: E402
from research import indicator_search as ind                                    # noqa: E402
from research.zbreakout import entry_flags, position, trades                    # noqa: E402

OUT = os.path.join(hs.OUTS, "zbreakout_perps.json")
MAD8 = {"BTCUSDT", "ETHUSDT", "BNBUSDT", "ADAUSDT", "DOTUSDT", "SOLUSDT", "XRPUSDT", "LINKUSDT"}
MAD_SHARPES = (0.9447, 1.1226, 1.3286, 1.2426, 1.4164, 0.6320, 0.6887, 0.9743, 0.9873, 1.4668, 1.4060, 0.5243)   # annualised, MAD_BTC breakout.csv, 12 variants
COSTS, NW_LAG, NULL_DRAWS, SEED, HOURS = (0.0010, 0.0020, 0.0030), 72, 1000, 20261126, 24 * 365


def bars4(d: pd.DataFrame) -> pd.DataFrame:
    """UTC 4-hour bars of an hourly frame: open of the first hour, close of the last, volume summed; NaN where the bar has no data."""
    g = d.resample("4h")
    return pd.DataFrame({"open": g["open"].first(), "close": g["close"].last(), "volume": g["volume"].sum(min_count=1)})


def hour_positions(d: pd.DataFrame, member: np.ndarray, k: int, hold: int, spike: float | None = 1.5) -> tuple[np.ndarray, pd.DataFrame]:
    """Held-hour mask on d's hourly index, and the 4-hour trades. An entry needs the coin to be a member at the bar's first hour."""
    b = bars4(d)
    ok = np.isfinite(b["close"].to_numpy()) & np.isfinite(b["volume"].to_numpy())
    close, vol, op = (np.nan_to_num(b[c].to_numpy(), nan=1.0) for c in ("close", "volume", "open"))
    flag = entry_flags(close, vol, k=k, spike=spike) & ok
    flag &= pd.Series(member, index=d.index).reindex(b.index).fillna(False).to_numpy(bool)
    tr = trades(op, flag, hold=hold, fee=0.0)
    return position(len(b), tr)[b.index.get_indexer(d.index.floor("4h"))], tr.assign(t_in=b.index[tr.i_in.to_numpy()], t_out=b.index[tr.i_out.to_numpy()])


def cluster_t(r: np.ndarray, month: np.ndarray) -> float:
    """t of the mean with observations clustered by calendar month."""
    r = np.asarray(r, float)
    if len(r) < 3:
        return float("nan")
    e = r - r.mean()
    s = pd.Series(e).groupby(month).sum().to_numpy()
    return float(r.mean() / max(np.sqrt((s ** 2).sum()) / len(r), 1e-12))


def build_positions(P_data, k: int = 12, hold: int = 24, spike: float | None = 1.5):
    """(1, coins, T) held mask on the common hourly index, and the trades of every coin."""
    R, valid, coins, cal, hourly = P_data
    P = np.zeros((1, len(coins), len(cal)), bool)
    allt = []
    for a, c in enumerate(coins):
        d = hourly[c].loc[hourly[c].index.isin(cal)]
        loc = cal.get_indexer(d.index)
        member = valid[a, loc]
        pos, tr = hour_positions(d, member, k, hold, spike)
        P[0, a, loc] = pos
        allt.append(tr.assign(coin=c))
    return P, pd.concat(allt, ignore_index=True)


def trade_returns(tr: pd.DataFrame, R: np.ndarray, valid: np.ndarray, coins: list, cal: pd.DatetimeIndex, cost: float) -> pd.DataFrame:
    """Net return of each trade from the hourly returns (funding inside), one fee at each end; the hours outside the valid span earn 0."""
    ix = {c: i for i, c in enumerate(coins)}
    out = []
    for r in tr.itertuples():
        a, lo, hi = ix[r.coin], cal.get_loc(r.t_in), cal.searchsorted(r.t_out)
        h = np.where(valid[a, lo:hi], R[a, lo:hi], 0.0)
        out.append((r.coin, r.t_in, np.prod(1 + h) * (1 - cost) ** 2 - 1))
    return pd.DataFrame(out, columns=["coin", "t_in", "ret"])


def data():
    P, R, valid, coins, cal = hs.build(until=None, since=None)
    return R, valid, coins, cal, hs.load_hourly()


def stats_for(P, R, valid, cost: float, lag: int = NW_LAG) -> dict:
    ex = hs.accumulate(P, R, valid, cost, True)[0]
    ab = hs.accumulate(P, R, valid, cost, False)[0]
    ok = np.isfinite(ex)
    hold = np.nansum(np.where(valid, R, 0.0), 0) / np.maximum(valid.sum(0), 1)
    eq = lambda x: np.cumsum(np.nan_to_num(x[ok]))                                  # noqa: E731
    dd = lambda x: float((eq(x) - np.maximum.accumulate(eq(x))).min())              # noqa: E731
    return dict(excess_ir=float(hs.hourly_ir(ex)), excess_t=ind.nw_t(ex, lag), abs_ir=float(hs.hourly_ir(ab)), exposure=float((P[0] & valid).sum() / max(valid.sum(), 1)),
                fall_rule=dd(ab), fall_hold=dd(hold), ex=ex, ab=ab, ok=ok)


def main() -> int:
    R, valid, coins, cal, hourly = data()
    pack = (R, valid, coins, cal, hourly)
    P, tr = build_positions(pack)
    print(f"coins {len(coins)}  hours {len(cal)}  {cal[0]:%Y-%m-%d} .. {cal[-1]:%Y-%m-%d}  trades {len(tr)}  exposure {(P[0] & valid).sum() / valid.sum():.3f}")
    res = {c: stats_for(P, R, valid, c) for c in COSTS}
    for c in COSTS:
        s = res[c]
        print(f"  {int(c * 1e4):>2} bps  excess IR {s['excess_ir']:.2f}  NW t {s['excess_t']:.2f} (lag 168: {ind.nw_t(s['ex'], 168):.2f})  absolute IR {s['abs_ir']:.2f}  fall rule {s['fall_rule']:.2f} vs hold {s['fall_hold']:.2f}")

    # G1: t at 20 bps and DSR with N = 12 (cross-trial Sharpe variance from the MAD_BTC grid, per hour)
    s20 = res[0.0020]
    x = s20["ex"][s20["ok"]]
    sr, T = x.mean() / x.std(ddof=1), len(x)
    g1_dsr = deflated_sharpe_ratio(sr, T, float(pd.Series(x).skew()), float(pd.Series(x).kurt() + 3), n_trials=12, sr_variance=float(np.var(MAD_SHARPES, ddof=1) / HOURS))
    g1 = s20["excess_t"] >= 2.0 and g1_dsr >= 0.95

    # G2: common-offset null on the absolute net IR (one offset for all coins)
    rng = np.random.default_rng(SEED)
    null = np.array([hs.hourly_ir(hs.accumulate(P, R, valid, 0.0020, False, np.full(len(coins), int(rng.integers(24 * 21, 10 ** 5)))))[0] for _ in range(NULL_DRAWS)])
    p_null = float((null >= s20["abs_ir"]).mean())
    g2 = p_null < 0.05

    # G3: positive excess at 30 bps, whole window and both calendar halves
    s30 = res[0.0030]
    idx = np.flatnonzero(s30["ok"])
    mid = idx[len(idx) // 2]
    halves = (float(np.nanmean(s30["ex"][: mid])), float(np.nanmean(s30["ex"][mid:])))
    halves20 = (float(np.nanmean(s20["ex"][: mid])), float(np.nanmean(s20["ex"][mid:])))
    g3 = np.nanmean(s30["ex"]) > 0 and min(halves) > 0

    # G4: coins outside MAD_BTC's 8
    tr20 = trade_returns(tr, R, valid, coins, cal, 0.0020)
    new = tr20[~tr20.coin.isin(MAD8)]
    t4 = cluster_t(new.ret.to_numpy(), new.t_in.dt.to_period("M").astype(str).to_numpy()) if len(new) else float("nan")
    g4 = "unresolved (n < 100)" if len(new) < 100 else bool(new.ret.mean() > 0 and t4 >= 1.65)

    # report-only neighbours
    nb = {}
    for k in (6, 12):
        for h in (12, 24):
            Pn, tn = build_positions(pack, k=k, hold=h)
            sn = stats_for(Pn, R, valid, 0.0020)
            nb[f"k{k}_h{h}"] = dict(trades=len(tn), excess_ir=sn["excess_ir"], excess_t=sn["excess_t"], abs_ir=sn["abs_ir"])
    print(f"\nG1 t {s20['excess_t']:.2f} (need 2.0)  DSR(N=12) {g1_dsr:.3f} (need 0.95)  -> {g1}")
    print(f"G2 common-offset null p {p_null:.3f} (null median IR {np.median(null):.2f}, 95th {np.percentile(null, 95):.2f}, rule {s20['abs_ir']:.2f})  -> {g2}")
    print(f"G3 excess mean at 30 bps {np.nanmean(s30['ex']) * HOURS:.3f}/yr, halves {halves[0] * HOURS:.3f} / {halves[1] * HOURS:.3f} per year (at 20 bps {halves20[0] * HOURS:.3f} / {halves20[1] * HOURS:.3f})  -> {g3}")
    print(f"G4 non-MAD_BTC trades {len(new)}  mean {new.ret.mean():.4f}  clustered t {t4:.2f} (need 1.65)  -> {g4}   [all trades mean {tr20.ret.mean():.4f}, MAD8 only {tr20[tr20.coin.isin(MAD8)].ret.mean():.4f}]")
    print("neighbours (report-only, 20 bps):", {k: {a: round(b, 2) for a, b in v.items()} for k, v in nb.items()})
    passed = bool(g1 and g2 and g3)
    print("\nVERDICT:", "PASS G1-G3 (opens a sleeve-gate /prereg only)" if passed else "KILL as registered (G1-G3 not all met)")
    json.dump(dict(trades=len(tr), g1_t=s20["excess_t"], g1_dsr=g1_dsr, p_null=p_null, halves30=halves, halves20=halves20, g4_n=len(new), g4_mean=float(new.ret.mean()), g4_t=t4,
                   g=[bool(g1), bool(g2), bool(g3), str(g4)], res={f"{int(c * 1e4)}": {k: v for k, v in s.items() if k not in ("ex", "ab", "ok")} for c, s in res.items()}, neighbours=nb,
                   passed=passed), open(OUT, "w"), indent=1, default=float)
    return 0


if __name__ == "__main__":
    sys.exit(main())
