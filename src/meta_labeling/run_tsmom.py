"""
Long-horizon trend with volatility targeting on the 35 ETFs and 40 futures of run_otherassets.py (daily bars), after the literature review
(Moskowitz-Ooi-Pedersen 2012, Hurst-Ooi-Pedersen 2017: 12-month signal, positions scaled to a constant volatility, rebalanced slowly).
Specified before running (4 signals x long-only / long-short = 8 rows per class, all counted in the DSR):
  ts252  sign of the 252-day return; ts126  sign of the 126-day return; mad63  sign of the vol-normalised MAD with L=63 days (slow window 252);
  ens    mean of the three signs (position in [-1, 1]).
Sizing: weight = 10 % annual volatility target / (60-day std of daily open-to-open returns, known at the open), capped at 3; signal and weight are
updated every 5 bars (weekly); cost 0.05 %/side on the change of position (sensitivity: 0.1 %). Class = equal-capital portfolio of its assets.
Benchmark: the same sizing with the signal fixed at +1 (volatility-targeted buy and hold).
Control: the signal matrix of the class is shifted circularly by ONE common random offset (1000 draws; weights and returns stay in place), which keeps each
asset's exposure and the cross-asset alignment of the signals and destroys only the link between signal and subsequent returns. p_mean / p_sharpe as in run_otherassets.py.
Usage: python run_tsmom.py <dir with etf-*-1d.pkl, fut-*-1d.pkl>
"""
import sys, os
import numpy as np, pandas as pd
import run_otherassets as O
from run_otherassets import load, G, wk, dsr, st, mat, BPY, indicator_momentum

TARGET, CAP, REB, FEE, B = 0.10, 3.0, 5, 0.0005, 1000
W12, W6, LM = 252, 126, 63  # signal windows in bars (run_tsmom_crypto.py patches them, with BPY, REB, FEE and load)
rng = np.random.default_rng(11)
SIGS = ["ts252", "ts126", "mad63", "ens"]


class A2:
    def __init__(self, key):
        d = load(key); o = d.open.values; self.idx = pd.DatetimeIndex(d.open_date); n = len(o)
        self.r = np.append(o[1:] / o[:-1] - 1, 0.0)
        sg = lambda x: np.where(np.isnan(x), 0.0, np.sign(x))
        s = {}
        for nm, N in (("ts252", W12), ("ts126", W6)):
            x = np.full(n, np.nan); x[N:] = o[N:] / o[:-N] - 1; s[nm] = sg(x)
        z = indicator_momentum.vol_normalized_mad(d, LM).values; s["mad63"] = sg(z)
        s["ens"] = (s["ts252"] + s["ts126"] + s["mad63"]) / 3
        vol = pd.Series(self.r).shift(1).rolling(60).std().values * np.sqrt(BPY)   # r[t-1] = open[t]/open[t-1]-1 is known at open t
        w = np.where(np.isnan(vol) | (vol <= 0), 0.0, np.minimum(CAP, TARGET / np.where(vol > 0, vol, 1)))
        keep = np.arange(n) % REB == 0
        hold = lambda x: pd.Series(np.where(keep, x, np.nan)).ffill().fillna(0).values
        self.w = hold(w); self.S = {k: hold(v) for k, v in s.items()}; self.S["long"] = hold(np.ones(n))
        self.start = int(np.argmax(w > 0)) if (w > 0).any() else n
        for k in self.S:
            self.S[k][: max(self.start, W12)] = 0.0  # no position before the signals exist


def sd(sig, ls): return sig if ls else np.maximum(sig, 0)


def netr(a, sig, ls, fee=None):
    fee = FEE if fee is None else fee; p = sd(sig, ls) * a.w; return p * a.r - fee * np.abs(np.diff(p, prepend=0.0))


def evaluate(name, keys, AS, fee_alt=0.001):
    assets = [AS[k] for k in keys]
    U = assets[0].idx
    for a in assets[1:]: U = U.union(a.idx)
    ix = [U.get_indexer(a.idx) for a in assets]; T, N = len(U), len(assets)
    WR = np.zeros((T, N)); cnt = np.zeros(T)
    for j, (a, i) in enumerate(zip(assets, ix)): WR[i, j] = a.w * a.r; cnt[i] += 1
    live = cnt > 0
    bench = mat([pd.Series(netr(a, a.S["long"], False), index=a.idx) for a in assets]).mean(axis=1); bs = st(bench)
    rows = []
    for sig in SIGS:
        for ls in (False, True):
            SG = np.zeros((T, N))
            for j, (a, i) in enumerate(zip(assets, ix)): SG[i, j] = sd(a.S[sig], ls)
            def stat(M):
                x = ((M * WR).sum(1) / np.maximum(cnt, 1))[live]; return x.mean(), x.mean() / x.std() if x.std() > 0 else 0.0
            act = stat(SG); null = np.array([stat(np.roll(SG, rng.integers(T), axis=0)) for _ in range(B)])
            r = mat([pd.Series(netr(a, a.S[sig], ls), index=a.idx) for a in assets]).mean(axis=1)
            r2 = mat([pd.Series(netr(a, a.S[sig], ls, fee_alt), index=a.idx) for a in assets]).mean(axis=1)
            first = r.index[(cnt[live] > 0).argmax()]; mid = r.index[len(r) // 2]; s = st(r); h1, h2 = st(r[r.index < mid]), st(r[r.index >= mid])
            turn = np.mean([np.abs(np.diff(sd(a.S[sig], ls) * a.w, prepend=0.0)).mean() * BPY for a in assets])
            rows.append(dict(group=name, sig=sig, side="long/short" if ls else "long", n_assets=N, ret=s["ret"], vol=r.std() * np.sqrt(BPY), sharpe=s["sharpe"], dd=s["dd"],
                             sharpe_fee10=st(r2)["sharpe"], bench_ret=bs["ret"], bench_sharpe=bs["sharpe"], bench_dd=bs["dd"], sh_h1=h1["sharpe"], sh_h2=h2["sharpe"], dsr=dsr(r, 8),
                             p_mean=float((null[:, 0] >= act[0]).mean()), p_sharpe=float((null[:, 1] >= act[1]).mean()), turnover=turn))
    return rows


def main():
    AS = {}
    for k in sorted(set(sum(G.values(), []))):
        if os.path.exists(f"{O.SRC}/{k}-1d.pkl"): AS[k] = A2(k)
    G["ALL 75"] = G["ETF all"] + G["FUT all"]
    rows = []
    for g, keys in G.items(): rows += evaluate(g, [k for k in keys if k in AS], AS)
    R = pd.DataFrame(rows); R.to_csv("results/tsmom_summary.csv", index=False); pd.set_option("display.width", 250)
    print(R[R.group.isin(["ETF all", "FUT all", "ALL 75"])].round(3).to_string(index=False))
    for sd_ in ("long", "long/short"):
        L = R[R.side == sd_]; print(sd_, len(L), "p_mean<.05:", (L.p_mean < .05).sum(), "p_sharpe<.05:", (L.p_sharpe < .05).sum(), ">.95:", (L.p_sharpe > .95).sum())
    print(R[(R.p_sharpe < .1)][["group", "sig", "side", "sharpe", "bench_sharpe", "p_mean", "p_sharpe", "dsr"]].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
