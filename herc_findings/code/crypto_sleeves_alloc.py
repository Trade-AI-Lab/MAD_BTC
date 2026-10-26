"""Risk-based allocators over three crypto strategy sleeves: ghost Donchian, crypto hold, MAD_BTC breakout. PREREG [2026-10-26] #2 (+ AMENDMENT).

    S1 ghost sleeve (BTC/ETH, hourly, 30 bps per side)  S2 hold of the monthly top-10 perps (funding paid, membership changes 20 bps)
    S3 frozen breakout of PREREG #1 at 20 bps  ->  daily net returns  ->  each month: Ledoit-Wolf covariance of the previous 180 days
    -> six long-only weightings (equal weight, inverse volatility, ERC, minimum variance, HRP, HERC)  ->  monthly returns, 5 bps on the amount moved
    gate: the better of HRP / HERC against equal weight and inverse volatility, Sharpe of monthly returns, month-block bootstrap

    uv run python research/crypto_sleeves_alloc.py
"""

from __future__ import annotations

import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from herc_llm.core.covariance import ledoit_wolf_cov                              # noqa: E402
from herc_llm.core.herc import _erc_weights, effective_number_of_bets, herc       # noqa: E402
from herc_llm.core.hrp import hrp                                                 # noqa: E402
from herc_llm.core.nco import _cvo                                                # noqa: E402
from research import crypto_hourly_search as hs                                   # noqa: E402
from research.ghost_sleeve import hourly_grid, sleeve                             # noqa: E402
from research.gold_ghost_sleeve import BLOCK, DRAWS, boot_diff                    # noqa: E402
from research.zbreakout_perps import build_positions, data                        # noqa: E402

OUT = os.path.join(hs.OUTS, "crypto_sleeves_alloc.csv")
STREAMS = os.path.join(hs.OUTS, "crypto_sleeves_streams.csv")
LOOK, REB_BPS, SEED = 180, 5.0, 0
ARMS = ("equal", "invvol", "erc", "minvar", "hrp", "herc")
GHOST_CACHE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "ghost", "cache")


def weights(name: str, cov: np.ndarray, ret: np.ndarray) -> np.ndarray:
    """Long-only weights summing to 1 from a covariance (and the log returns it came from, for the tree methods' distance)."""
    n = len(cov)
    if name == "equal":
        return np.full(n, 1 / n)
    if name == "invvol":
        w = 1 / np.sqrt(np.maximum(np.diag(cov), 1e-18))
        return w / w.sum()
    if name == "erc":
        return _erc_weights(cov)
    if name == "minvar":
        return _cvo(cov)
    if name == "hrp":
        return np.asarray(hrp(cov)["weights"])
    if name == "herc":
        return np.asarray(herc(cov)["weights"])
    raise ValueError(name)


def run_arm(daily: pd.DataFrame, name: str, look: int = LOOK, bps: float = REB_BPS) -> dict:
    """Monthly net returns of one weighting. Decision on the first day of a month uses only the `look` days before it; weights drift inside the month."""
    months = daily.index.to_period("M")
    rets, turn, ws, idx, prev = [], [], [], [], None
    for m in months.unique():
        d0 = daily.index[months == m][0]
        past = daily.loc[daily.index < d0].tail(look)
        if len(past) < look:
            continue
        lr = np.log1p(past.to_numpy())
        w = weights(name, ledoit_wolf_cov(lr), lr)
        grow = (1 + daily[months == m]).prod().to_numpy()                       # buy and hold inside the month
        moved = float(np.abs(w - prev).sum()) if prev is not None else 0.0
        rets.append(float(w @ (grow - 1)) - moved * bps / 1e4)
        turn.append(moved)
        ws.append(w)
        idx.append(m)
        prev = w * grow / (w @ grow)
    return dict(r=pd.Series(rets, index=pd.PeriodIndex(idx, freq="M")), turn=np.array(turn), w=np.array(ws))


def sharpe(r: np.ndarray) -> float:
    return float(r.mean() / r.std(ddof=1) * np.sqrt(12))


def maxdd(r: np.ndarray) -> float:
    eq = np.cumprod(1 + r)
    return float((eq / np.maximum.accumulate(eq) - 1).min())


def boot_low(a: np.ndarray, b: np.ndarray, rng: np.random.Generator, q: float) -> float:
    """The q-quantile of the month-block bootstrap difference of annualised Sharpe (same draws as `boot_diff`); q = 0.025 charges the choice between two tree arms."""
    n = len(a)
    idx = ((rng.integers(0, n, size=(DRAWS, -(-n // BLOCK)))[:, :, None] + np.arange(BLOCK)[None, None, :]) % n).reshape(DRAWS, -1)[:, :n]
    ea, eb = a[idx], b[idx]
    return float(np.quantile((ea.mean(1) / ea.std(1, ddof=1) - eb.mean(1) / eb.std(1, ddof=1)) * np.sqrt(12), q))


def gate(res: dict, rng: np.random.Generator) -> dict:
    """G1-G3 of the registration on a dict of monthly return Series."""
    r = {k: v["r"].to_numpy() for k, v in res.items()}
    best = max(("hrp", "herc"), key=lambda k: sharpe(r[k]))
    zero = np.zeros(len(r[best]))
    d_eq, d_iv = boot_diff(r[best], r["equal"], zero, rng), boot_diff(r[best], r["invvol"], zero, rng)
    half = len(zero) // 2
    halves = [(sharpe(r[best][s]), sharpe(r["equal"][s]), sharpe(r["invvol"][s])) for s in (slice(0, half), slice(half, None))]
    seed = int(rng.integers(0, 2 ** 31))
    low_eq, low_iv = boot_low(r[best], r["equal"], np.random.default_rng(seed), 0.025), boot_low(r[best], r["invvol"], np.random.default_rng(seed), 0.025)
    g1 = d_eq[1] > 0 and d_iv[1] > 0
    g1_charged = low_eq > 0 and low_iv > 0
    g2 = maxdd(r[best]) >= maxdd(r["invvol"]) - 0.01
    g3 = all(h[0] > h[1] and h[0] > h[2] for h in halves)
    return dict(best=best, vs_equal=d_eq, vs_invvol=d_iv, g1=bool(g1), g1_charged=bool(g1_charged), low_charged=(low_eq, low_iv), g2=bool(g2), g3=bool(g3), halves=halves, passed=bool(g1 and g2 and g3))


def streams() -> pd.DataFrame:
    """Daily net returns of the three sleeves on the common hourly window of PREREG #1."""
    R, valid, coins, cal, hourly = pack = data()
    P, _ = build_positions(pack)
    n = valid.sum(0)
    brk = np.nan_to_num(hs.accumulate(P, R, valid, 0.0020, False)[0])
    hold = np.nan_to_num(hs.accumulate(np.ones_like(P), R, valid, 0.0020, False)[0])
    close = hourly_grid(pd.DataFrame({k: pd.read_csv(f"{GHOST_CACHE}/{k}USDT_1h.csv", index_col=0, parse_dates=True).iloc[:, 0] for k in ("BTC", "ETH")}).dropna())
    ghost = sleeve(close)["sleeve"].reindex(cal).fillna(0.0).to_numpy()
    h = pd.DataFrame({"ghost": ghost, "hold": hold, "breakout": brk}, index=cal)[n > 0]
    return (1 + h).groupby(h.index.floor("D")).prod() - 1


def main() -> int:
    daily = pd.read_csv(STREAMS, index_col=0, parse_dates=True) if os.path.exists(STREAMS) else streams()
    daily.to_csv(STREAMS)
    print(f"daily streams {daily.index[0]:%Y-%m-%d} .. {daily.index[-1]:%Y-%m-%d}  ({len(daily)} days)  correlation:\n{daily.corr().round(2).to_string()}")
    res = {a: run_arm(daily, a) for a in ARMS}
    n = len(res["equal"]["r"])
    rows = []
    for a in ARMS:
        r = res[a]["r"].to_numpy()
        w = res[a]["w"]
        rows.append(dict(arm=a, months=n, sharpe=sharpe(r), wealth=float(np.prod(1 + r)), vol=float(r.std(ddof=1) * np.sqrt(12)), maxdd=maxdd(r),
                         turnover_year=float(res[a]["turn"].mean() * 12), w_ghost=w[:, 0].mean(), w_hold=w[:, 1].mean(), w_breakout=w[:, 2].mean()))
    for c in daily.columns:
        m = (1 + daily[c]).groupby(daily.index.to_period("M")).prod() - 1
        m = m.loc[res["equal"]["r"].index].to_numpy()
        rows.append(dict(arm=f"only {c}", months=n, sharpe=sharpe(m), wealth=float(np.prod(1 + m)), vol=float(m.std(ddof=1) * np.sqrt(12)), maxdd=maxdd(m)))
    df = pd.DataFrame(rows)
    df.to_csv(OUT, index=False)
    print("\n", df.round(3).to_string(index=False))
    g = gate(res, np.random.default_rng(SEED))
    print(f"\nbest tree arm: {g['best']}  Sharpe diff vs equal {g['vs_equal'][0]:+.2f} [{g['vs_equal'][1]:+.2f}, {g['vs_equal'][2]:+.2f}]   vs inverse vol {g['vs_invvol'][0]:+.2f} [{g['vs_invvol'][1]:+.2f}, {g['vs_invvol'][2]:+.2f}]")
    print(f"halves (best / equal / invvol Sharpe): {[tuple(round(x, 2) for x in h) for h in g['halves']]}")
    print(f"G1 charged for two tree arms (2.5 % bound): vs equal {g['low_charged'][0]:+.2f}, vs inverse vol {g['low_charged'][1]:+.2f} -> {g['g1_charged']}")
    print(f"G1 {g['g1']}  G2 {g['g2']}  G3 {g['g3']}  ->", "PASS" if g["passed"] else "KILL as registered")
    two = daily[["ghost", "hold"]]
    r2 = {a: run_arm(two, a) for a in ARMS}
    print("\nreport-only 2-sleeve (ghost + hold) Sharpe:", {a: round(sharpe(r2[a]["r"].to_numpy()), 2) for a in ARMS})
    cov = ledoit_wolf_cov(np.log1p(daily.tail(LOOK).to_numpy()))
    print("effective number of bets (last window), herc weights", np.round(res["herc"]["w"][-1], 2), round(effective_number_of_bets(cov, res["herc"]["w"][-1]), 2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
