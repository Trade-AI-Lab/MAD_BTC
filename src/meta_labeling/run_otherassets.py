"""
MAD (vol-normalised, one lookback L) on OTHER asset classes: 36 US ETFs (data/trad_etf) and 40 continuous futures (data/futures_cont) of quant_crypto, DAILY bars
(export with export_other_assets.py). Same signal as the crypto study (z = (EMA_L/EMA_4L - 1)/sigma on the open, long while z > 0, entry/exit at the open) but L is in days.
Nothing is fitted: L in {5,10,20,40} and the ensemble 5/10/20 are all reported, so every table row counts as a trial.
Controls: (1) circular-shift permutation of each asset's position vector (keeps exposure, trade count and durations, destroys the timing) = exposure-matched buy and hold, with a p-value on the mean return (p_perm) and on the Sharpe ratio (p_sharpe; a trend filter can raise the Sharpe just by being out during turbulent periods);
(2) weekly DSR; (3) first half vs second half of each class's history; (4) cost sensitivity; (5) per-asset breadth (how many assets beat their shifted null at 5 %).
Long-only is the comparable case with crypto; long/short (short while z < 0) is shown too because futures and FX can be shorted.
Futures are unadjusted continuous front-month series: roll gaps are inside the returns (noise, not a gain a trader would get); crude oil bars with a non-positive price (April 2020) are removed.
Usage: python run_otherassets.py <dir with etf-*-1d.pkl, fut-*-1d.pkl>
"""
import sys, glob, os
import numpy as np, pandas as pd
from scipy.stats import skew, kurtosis
ROOT = os.path.abspath(__file__)[: os.path.abspath(__file__).find("MAD_BTC") + len("MAD_BTC")]
sys.path.extend([ROOT, ROOT + "/src"])
from src.strategy.momentum import indicator_momentum
from src.multi_optimiser_momentum_strategy import deflated_sharpe_ratio

SRC = sys.argv[1]; BPY = 252; FEE = 0.0005; LS = [5, 10, 20, 40]; NPERM = 1000
rng = np.random.default_rng(5)
G = {
    "ETF equity": "SPY QQQ IWM EFA EEM XLB XLE XLF XLI XLK XLP XLU XLV IYR VNQ",
    "ETF bonds": "TLT IEF SHY LQD HYG EMB TIP",
    "ETF commodities": "GLD SLV USO UNG DBC DBA DBB CPER",
    "ETF currencies": "FXA FXB FXE FXY UUP",
    "FUT equity index": "ES NQ YM", "FUT rates": "ZB ZN ZF ZT", "FUT currencies": "6A 6B 6C 6E 6J 6M 6N 6S",
    "FUT energy": "CL BZ HO RB NG", "FUT metals": "GC SI HG PA PL", "FUT grains": "ZC ZS ZW ZM ZL ZO KE", "FUT softs": "CC CT KC OJ SB", "FUT livestock": "LE GF HE",
}
G = {k: [("etf-" if k.startswith("ETF") else "fut-") + t for t in v.split()] for k, v in G.items()}
G["ETF all"] = sum([v for k, v in G.items() if k.startswith("ETF")], []); G["FUT all"] = sum([v for k, v in G.items() if k.startswith("FUT") and k != "FUT all"], [])
SPECS = [f"L{l}" for l in LS] + ["ens"]; NTR = 2 * len(SPECS)  # long-only and long/short, per class


def load(key):
    d = pd.read_pickle(f"{SRC}/{key}-1d.pkl").sort_values("open_date").reset_index(drop=True)
    if key == "fut-CL": d = d[~d.open_date.between("2020-04-15", "2020-04-30")].reset_index(drop=True)
    return d[(d.open > 0) & (d.close > 0)].reset_index(drop=True)


def pos_of(d, L):
    """+1 while z>0, -1 while z<0, 0 before the first crossing (same entry/exit rule as the trades of the crypto study)."""
    z = indicator_momentum.vol_normalized_mad(d, L).values; s = np.where(z > 0, 1.0, np.where(z < 0, -1.0, np.nan)); s[np.isnan(z)] = np.nan
    ok = np.flatnonzero(~np.isnan(s)); p = np.zeros(len(s))
    if len(ok) < 2: return p
    sv = s[ok]; ch = np.flatnonzero(sv[1:] != sv[:-1])
    if len(ch) == 0: return p
    st = ok[ch[0] + 1]; p[st:] = np.nan_to_num(s[st:])
    return p


class Asset:
    def __init__(self, key):
        d = load(key); self.key = key; self.idx = pd.DatetimeIndex(d.open_date); o = d.open.values
        self.r = np.append(o[1:] / o[:-1] - 1, 0.0)
        self.P = {f"L{l}": pos_of(d, l) for l in LS}; self.P["ens"] = (self.P["L5"] + self.P["L10"] + self.P["L20"]) / 3


def side(p, ls): return p if ls else np.maximum(p, 0)


def net(a, p, fee=FEE):
    dp = np.abs(np.diff(p, prepend=0.0)); return p * a.r - fee * dp


def wk(r):
    r = pd.Series(r.values, index=pd.to_datetime(r.index)); return (1 + r).groupby(r.index.to_period("W")).prod() - 1


def dsr(r, n):
    w = wk(r)
    if len(w) < 50 or w.std() == 0: return np.nan
    return float(deflated_sharpe_ratio(w.mean() / w.std(ddof=1), n, len(w), skew(w), kurtosis(w, fisher=False)))


def st(r):
    r = r.dropna(); eq = (1 + r).cumprod()
    return dict(ret=r.mean() * BPY, sharpe=r.mean() / r.std() * np.sqrt(BPY) if r.std() > 0 else np.nan, dd=(eq / eq.cummax() - 1).min())


def mat(series):
    return pd.concat(series, axis=1)


def perm_p(assets, spec, ls, B=NPERM):
    """share of circular-shift draws whose gross mean daily portfolio return >= the actual one."""
    U = assets[0].idx
    for a in assets[1:]: U = U.union(a.idx)
    ix = [U.get_indexer(a.idx) for a in assets]; cnt = np.zeros(len(U))
    for i in ix: cnt[i] += 1
    base = [side(a.P[spec], ls) for a in assets]

    def stat(ps):
        S = np.zeros(len(U))
        for a, i, p in zip(assets, ix, ps): S[i] += p * a.r
        x = (S / np.maximum(cnt, 1))[cnt > 0]; return x.mean(), (x.mean() / x.std() if x.std() > 0 else 0.0)
    act = stat(base); null = np.empty((B, 2))
    for b in range(B): null[b] = stat([np.roll(p, rng.integers(len(p))) for p in base])
    return act[0] * BPY, null[:, 0].mean() * BPY, float((null[:, 0] >= act[0]).mean()), float((null[:, 1] >= act[1]).mean())


def evaluate(name, keys, A, fee=FEE):
    assets = [A[k] for k in keys]; rows = []
    bh = mat([pd.Series(a.r, index=a.idx) for a in assets]).mean(axis=1)
    for spec in SPECS:
        for ls in (False, True):
            r = mat([pd.Series(net(a, side(a.P[spec], ls), fee), index=a.idx) for a in assets]).mean(axis=1)
            expo = np.mean(np.concatenate([np.abs(side(a.P[spec], ls)) for a in assets])); s = st(r); mid = r.index[len(r) // 2]
            h1, h2 = st(r[r.index < mid]), st(r[r.index >= mid])
            row = dict(group=name, spec=spec, side="long/short" if ls else "long", n_assets=len(assets), start=r.index[0].year, expo=expo, ret=s["ret"], sharpe=s["sharpe"], dd=s["dd"],
                       bh_ret=bh.mean() * BPY, bh_sharpe=st(bh)["sharpe"], bh_dd=st(bh)["dd"], sh_h1=h1["sharpe"], sh_h2=h2["sharpe"], dsr=dsr(r, NTR))
            if fee == FEE:
                a_, n_, p_, ps_ = perm_p(assets, spec, ls); row.update(gross=a_, null=n_, p_perm=p_, p_sharpe=ps_)
            rows.append(row)
    return rows


def main():
    pd.set_option("display.width", 250)
    A = {}
    for k in sorted(set(sum(G.values(), []))):
        if os.path.exists(f"{SRC}/{k}-1d.pkl"): A[k] = Asset(k)
    print(len(A), "assets loaded")
    rows = []
    for g, keys in G.items(): rows += evaluate(g, [k for k in keys if k in A], A)
    R = pd.DataFrame(rows); R.to_csv("results/otherassets_summary.csv", index=False)
    print(R[R.side == "long"].round(3).drop(columns=["side"]).to_string(index=False)); print(R[R.side == "long/short"].round(3).drop(columns=["side"]).to_string(index=False))
    # cost sensitivity on the ensemble
    cs = []
    for g in ("ETF all", "FUT all", "ETF equity", "ETF bonds", "ETF commodities", "FUT energy", "FUT metals", "FUT currencies"):
        for fee in (0.0, 0.0002, 0.0005, 0.001):
            r = [x for x in evaluate_fast(g, G[g], A, fee)]; cs += r
    pd.DataFrame(cs).to_csv("results/otherassets_costs.csv", index=False); print(pd.DataFrame(cs).round(3).to_string(index=False))
    # breadth: each asset against its own shifted null (ensemble and L20, long only)
    br = []
    for k, a in A.items():
        for spec in ("L20", "ens"):
            act, nul, p, _ = perm_p([a], spec, False, 500); r = pd.Series(net(a, side(a.P[spec], False)), index=a.idx); b = pd.Series(a.r, index=a.idx)
            br.append(dict(asset=k, spec=spec, expo=float(np.mean(a.P[spec] > 0)), ret=r.mean() * BPY, null=nul, bh=b.mean() * BPY, sharpe=st(r)["sharpe"], bh_sharpe=st(b)["sharpe"], p_perm=p))
    B = pd.DataFrame(br); B.to_csv("results/otherassets_peras.csv", index=False)
    for spec in ("L20", "ens"):
        b = B[B.spec == spec]; print(f"\nbreadth {spec}: {len(b)} assets, p<0.05 for {(b.p_perm < .05).sum()} (expected by chance {0.05*len(b):.1f}); gross ret above null for {(b.ret > b.null).sum()}; Sharpe above B&H for {(b.sharpe > b.bh_sharpe).sum()}")


def evaluate_fast(name, keys, A, fee):
    assets = [A[k] for k in keys if k in A]
    for ls in (False, True):
        r = mat([pd.Series(net(a, side(a.P["ens"], ls), fee), index=a.idx) for a in assets]).mean(axis=1); s = st(r)
        yield dict(group=name, side="long/short" if ls else "long", fee=fee, ret=s["ret"], sharpe=s["sharpe"], dd=s["dd"])


if __name__ == "__main__":
    main()
