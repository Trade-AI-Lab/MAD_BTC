"""
Entry by limit order instead of market order (idea 06), frozen breakout on the 50 perpetuals (run_newdata.py events, k=12, H=24, volume spike), 1-minute bars of fetch_exec_1m.py
(first 30 minutes of every entry bar, data/exec1m/exec1m.pkl, no download). Exit unchanged (open of the exit bar, as in every study).

PRE-REGISTERED (written before the first run; nothing below is changed after it):
 Offset known at the entry: s = std of the 100 previous 4h log returns of the coin (bars before the entry bar). The offset of idea 06 (0.5 x Corwin-Schultz half-spread) is NOT used: that spread is
   computed on the same 30 minutes, so it would use data after the order is placed.
 Limit buy at L = open x (1 - c x s), placed at the open of the entry bar, valid 30 minutes. c in {0, 0.1, 0.25}.
 Fill rule (1-minute bars give no queue position): STRICT = some minute low < L (the price traded through the limit); OPTIMISTIC = low <= L. Fill price = L.
 If not filled: variant A = market order at the close of minute 30; variant B = the trade is skipped (net 0 for that signal).
 Baseline: market order filled at the close of the first minute (realistic latency, as run_exec_cost.py 'latency 1 min'). Also reported: the study price (4h open).
 Net per signal = (open[exit] / entry price) x (1 - fee)^2 - 1, entry price = L, close of minute 30 or baseline price.
 Fees: 0.1 % per side everywhere (as the studies; the limit gets no fee advantage) for the verdict. Reported, not criterion: Binance-like fees, taker 0.05 %, maker 0.02 % (limit fill).
 PRIMARY (the only one for the verdict): c = 0.1, variant A, STRICT fill, 0.1 % fees.
 Verdict: difference D = mean net per signal (primary) - mean net per signal (baseline), same signals; week-block bootstrap (2000 resamples of whole weeks of entry):
   'helps' if the 5th pct of D > 0; 'hurts' if the 95th pct of D < 0; otherwise 'no clear difference'.
 Reported: fill rate; mean net of the study trade for filled and for missed signals (adverse selection: missed trades are the strong breakouts?); D for the 6 variants x 2 fill rules x 2 fee sets
   (12 x 2 numbers, not used for the verdict); the equal-weight portfolio Sharpe (4h bars, as run_exec_cost.py) of the baseline and the primary.
 Limits: no order book, no queue; the spread is not charged to the market orders (this favours the baseline); 30 minutes of data only.
Outputs: results/limit_entry.json, results/limit_entry_trades.csv. Usage: python run_limit_entry.py
"""
import sys, os, json
D0 = os.path.dirname(os.path.abspath(__file__)); ROOT0 = D0[: D0.find("MAD_BTC") + len("MAD_BTC")]
sys.argv = [sys.argv[0], f"{ROOT0}/data/perp4h"]
import run_newdata as nd
from core import *

R = f"{ROOT}/src/meta_labeling/results"; rng = np.random.default_rng(20261225)
CS = (0.0, 0.1, 0.25); FEES = {"fee0.1": (0.001, 0.001, 0.001), "maker_taker": (0.0005, 0.0002, 0.0005)}  # (taker entry, maker entry, exit)


def trades():
    ev, _ = nd.build(True); ev = ev.reset_index(drop=True); x = pd.read_pickle(f"{ROOT0}/data/exec1m/exec1m.pkl"); x = x[x.kind == "in"]
    x["t0"] = x.t0.astype("int64"); grp = {k: g.sort_values("m") for k, g in x.groupby(["sym", "t0"])}; rows = []
    for r in ev.itertuples():
        g = grp.get((r.asset[2:], int(pd.Timestamp(r.t_in).value // 10**6)))
        if g is None or len(g) < 30: continue
        d = df_of(r.asset); o = d["open"].values; c = d["close"].values; i = r.i_in
        lr = np.diff(np.log(c[max(0, i - 101):i]))
        if len(lr) < 50: continue
        rows.append(dict(asset=r.asset, t_in=pd.Timestamp(r.t_in), i_in=i, i_out=r.i_out, ret=r.ret, o_in=o[i], o_out=o[r.i_out], s=lr.std(),
                         c1=g.close.iloc[0], c30=g.close.iloc[29], lows=g.low.values[:30].min(), o1m=g.open.iloc[0]))
    return pd.DataFrame(rows)


def variant(t, c, fb, rule, fee):
    """net per signal, filled flag"""
    tk, mk, ex = FEES[fee]; L = t.o_in * (1 - c * t.s)
    filled = (t.lows < L) if rule == "strict" else (t.lows <= L)
    net_fill = t.o_out / L * (1 - mk) * (1 - ex) - 1
    net_miss = t.o_out / t.c30 * (1 - tk) * (1 - ex) - 1 if fb == "A" else pd.Series(0.0, index=t.index)
    return np.where(filled, net_fill, net_miss), filled.values


def baseline(t, fee, at="c1"):
    tk, _, ex = FEES[fee]; p = t.c1 if at == "c1" else t.o_in
    return (t.o_out / p * (1 - tk) * (1 - ex) - 1).values


def boot_diff(t, a, b, B=2000):
    w = t.t_in.dt.to_period("W").values; df = pd.DataFrame({"w": w, "d": a - b, "n": 1.0}).groupby("w").sum(); M = df[["d", "n"]].values; idx = np.arange(len(M))
    bs = [(lambda s: s[0] / s[1])(M[rng.choice(idx, len(idx))].sum(axis=0)) for _ in range(B)]
    return float(np.mean(a - b)), float(np.percentile(bs, 5)), float(np.percentile(bs, 95))


def port_sharpe(t, entry_cost):
    """equal-weight portfolio of the 50 perps on 4h bars, extra cost (fraction, can be negative) on the entry bar vs the study open; skipped signals removed"""
    rs = []
    for a in nd.A:
        d = df_of(a); o = d["open"].values; r = np.zeros(len(d)); m = (t.asset == a).values
        for i, j, ec, keep in zip(t.i_in[m], t.i_out[m], entry_cost[m], t.keep[m]):
            if not keep: continue
            r[i:j] = o[i + 1:j + 1] / o[i:j] - 1; r[i] -= FEE + ec; r[j - 1] -= FEE
        rs.append(pd.Series(r, index=pd.to_datetime(d["open_date"].values)))
    p = pd.concat(rs, axis=1).mean(axis=1); p = p[p.index >= t.t_in.min()]; return float(stats(p.values)["sharpe"])


if __name__ == "__main__":
    t = trades(); print("signals with 1-minute data:", len(t), "from", t.t_in.min().date(), "to", t.t_in.max().date(), "| median s", round(t.s.median() * 100, 2), "%")
    # check: study net per trade = baseline at the 4h open with 0.1 % fees
    assert np.allclose(baseline(t, "fee0.1", "open"), t.ret.values, atol=1e-9)
    out = dict(n=len(t), start=str(t.t_in.min().date()), end=str(t.t_in.max().date()), s_median=float(t.s.median()), variants={})
    for fee in FEES:
        b1 = baseline(t, fee); out[f"baseline_{fee}"] = dict(mean_c1=float(b1.mean()), mean_open=float(baseline(t, fee, "open").mean()))
        for c in CS:
            for fb in ("A", "B"):
                for rule in ("strict", "optimistic"):
                    v, f = variant(t, c, fb, rule, fee); D, lo, hi = boot_diff(t, v, b1)
                    out["variants"][f"c{c}_{fb}_{rule}_{fee}"] = dict(fill=float(f.mean()), mean=float(v.mean()), D=D, D5=lo, D95=hi,
                                                                     ret_filled=float(t.ret[f].mean()) if f.any() else None, ret_missed=float(t.ret[~f].mean()) if (~f).any() else None)
    k = "c0.1_A_strict_fee0.1"; p = out["variants"][k]
    out["primary"] = k; out["verdict"] = "helps" if p["D5"] > 0 else ("hurts" if p["D95"] < 0 else "no clear difference")
    # portfolio Sharpe: baseline (minute-1 close) and primary, entry cost relative to the study open
    t["keep"] = True; out["sharpe_study_open"] = port_sharpe(t, np.zeros(len(t)))
    out["sharpe_baseline_c1"] = port_sharpe(t, (t.c1 / t.o_in - 1).values)
    v, f = variant(t, 0.1, "A", "strict", "fee0.1"); L = t.o_in * (1 - 0.1 * t.s); ep = np.where(f, L, t.c30)
    out["sharpe_primary"] = port_sharpe(t, (ep / t.o_in - 1))
    t["filled_primary"] = f; t.to_csv(f"{R}/limit_entry_trades.csv", index=False)
    json.dump(out, open(f"{R}/limit_entry.json", "w"), indent=1)
    for fee in FEES: print(fee, {kk: round(vv * 100, 3) for kk, vv in out[f"baseline_{fee}"].items()}, "(% per signal)")
    print(f"{'variant':34s} fill   mean%    D%     D5%    D95%  ret filled% missed%")
    for kk, vv in out["variants"].items():
        print(f"{kk:34s} {vv['fill']:.2f} {vv['mean']*100:+7.3f} {vv['D']*100:+6.3f} {vv['D5']*100:+6.3f} {vv['D95']*100:+6.3f}  {(vv['ret_filled'] or 0)*100:+6.2f} {(vv['ret_missed'] or 0)*100:+6.2f}")
    print("Sharpe 4h portfolio: study open %.2f, baseline minute 1 %.2f, primary %.2f" % (out["sharpe_study_open"], out["sharpe_baseline_c1"], out["sharpe_primary"]))
    print("PRIMARY", k, "verdict:", out["verdict"])
