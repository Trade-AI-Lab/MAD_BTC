"""Execution study, step 2: how much do spread, latency and market impact change the frozen breakout on the 50 perpetuals?
Data: frozen-rule trades of run_newdata.py (k=12, H=24, volume spike, fee 0.1 %/side already charged) and the 1-minute bars of fetch_exec_1m.py around each entry and exit.
Measured from the 1-minute bars (per trade side): (a) latency cost: price of a market order filled at the close of the 1st minute, or at the VWAP of the first 5 minutes, against the 4h open used by
all studies (positive = worse than the study); (b) spread: Corwin-Schultz (2012) estimate on the first 30 one-minute bars, negative estimates set to 0, half of it charged per side;
(c) liquidity: quote volume of the first 5 and 30 minutes.
Modelled (not measured, no order book is available): square-root impact = Y * sigma_day * sqrt(Q / ADV), Y = 1 (conservative) and 0.5, sigma_day from the 100 previous 4h bars, ADV = quote volume of the 6 previous 4h bars,
Q = notional of the trade in USD (equal-weight portfolio of 50 coins: Q = capital / 50). Extra costs are charged on the entry bar and on the last bar of each trade, on top of the 0.1 %/side of the earlier studies.
Outputs: results/exec_cost_trades.csv (per trade), results/exec_cost.json (summary tables).
Usage: python run_exec_cost.py
"""
import sys, os, json
D0 = os.path.dirname(os.path.abspath(__file__)); ROOT0 = D0[: D0.find("MAD_BTC") + len("MAD_BTC")]
sys.argv = [sys.argv[0], f"{ROOT0}/data/perp4h"]
import run_newdata as nd
from core import *

R = f"{ROOT}/src/meta_labeling/results"; Q_GRID = [1e4, 1e5, 1e6, 1e7]; Y = 1.0  # Y of the by-tercile table; the scenarios use Y = 1 (conservative) and 0.5
rng = np.random.default_rng(0)


def cs_spread(h, l):
    """Corwin-Schultz spread from consecutive bars (fraction of price), negative -> 0."""
    h = np.asarray(h); l = np.asarray(l)
    if len(h) < 3 or (l <= 0).any(): return np.nan
    b = (np.log(h[:-1] / l[:-1]) ** 2 + np.log(h[1:] / l[1:]) ** 2)
    g = np.log(np.maximum(h[:-1], h[1:]) / np.minimum(l[:-1], l[1:])) ** 2
    k = 3 - 2 * np.sqrt(2)
    a = (np.sqrt(2 * b) - np.sqrt(b)) / k - np.sqrt(g / k)
    s = 2 * (np.exp(a) - 1) / (1 + np.exp(a)); return float(np.nanmean(np.maximum(s, 0)))


def side_stats(g, sign):
    """g: 1-minute bars of one side sorted by minute. sign +1 for a buy (entry), -1 for a sell (exit). Returns costs vs the 4h open (fractions)."""
    g = g.sort_values("m"); o = g.open.iloc[0]
    close1 = g.close.iloc[0]; vw5 = g.qvol.iloc[:5].sum() / max(g.vol.iloc[:5].sum(), 1e-12)
    return dict(lat1=sign * (close1 / o - 1), lat5=sign * (vw5 / o - 1), spread=cs_spread(g.high, g.low), q5=g.qvol.iloc[:5].sum(), q30=g.qvol.sum(), n=len(g))


def main():
    ev, _ = nd.build(True); ev = ev.reset_index(drop=True); x = pd.read_pickle(f"{ROOT0}/data/exec1m/exec1m.pkl")
    x["t0"] = x.t0.astype("int64"); grp = {k: g for k, g in x.groupby(["sym", "kind", "t0"])}; rows = []
    for r in ev.itertuples():
        sym = r.asset[2:]; d = df_of(r.asset); i = r.i_in
        ti = int(pd.Timestamp(r.t_in).value // 10**6); to = int(pd.Timestamp(r.t_out).value // 10**6)
        gi, go = grp.get((sym, "in", ti)), grp.get((sym, "out", to))
        row = dict(asset=r.asset, t_in=r.t_in, t_out=r.t_out, i_in=r.i_in, i_out=r.i_out, ret=r.ret)
        c = d["close"].values; lr = np.diff(np.log(c[max(0, i - 101):i]))  # known before entry
        row["sigma_day"] = lr.std() * np.sqrt(6) if len(lr) > 20 else np.nan
        row["adv"] = float((d["volume"].values[i - 6:i] * c[i - 6:i]).sum()) if i >= 6 else np.nan
        if gi is not None and len(gi) >= 5:
            for k, v in side_stats(gi, +1).items(): row["in_" + k] = v
        if go is not None and len(go) >= 5:
            for k, v in side_stats(go, -1).items(): row["out_" + k] = v
        rows.append(row)
    t = pd.DataFrame(rows); t.to_csv(f"{R}/exec_cost_trades.csv", index=False); return ev, t


def curve_cost(a, sel, cin, cout):
    """Same as core.curve with an extra cost (fraction) charged on the entry bar and on the last bar of each trade."""
    d = df_of(a); o = d["open"].values; r = np.zeros(len(d))
    for i, j, ci, co in zip(sel["i_in"].values, sel["i_out"].values, cin, cout):
        r[i:j] = o[i + 1:j + 1] / o[i:j] - 1; r[i] -= FEE + ci; r[j - 1] -= FEE + co
    return pd.Series(r, index=pd.to_datetime(d["open_date"].values))


def sharpe_with(t, cin, cout, since):
    cin = pd.Series(cin, index=t.index); cout = pd.Series(cout, index=t.index); rs = []
    for a in nd.A:
        m = (t.asset == a).values; rs.append(curve_cost(a, t[m], cin[m].values, cout[m].values))
    p = pd.concat(rs, axis=1).mean(axis=1); p = p[p.index >= since]; s = stats(p.values)
    m = t[t.t_in >= since]; ci = cin[m.index]; co = cout[m.index]
    mean_net = (m.ret - ci - co).mean()
    return dict(sharpe=s["sharpe"], ann=s["ann"], maxdd=s["maxdd"], mean_trade=float(mean_net))


if __name__ == "__main__":
    ev, t = main(); SINCE = pd.Timestamp("2022-01-01"); out = {}
    have = t.in_lat1.notna() & t.out_lat1.notna(); print("trades", len(t), "with 1m data", int(have.sum()), "| missing assets:", sorted(set(t.asset[~have])))
    print("trades per year with data:", t[have].groupby(pd.to_datetime(t.t_in).dt.year).size().to_dict())
    z = np.zeros(len(t)); base = sharpe_with(t, z, z, SINCE); out["base_since2022"] = base; out["base_all"] = sharpe_with(t, z, z, pd.Timestamp("2000-01-01")); print("base", base)
    # (a) measured latency cost and spread
    meas = {}
    for k in ("lat1", "lat5", "spread"):
        for s in ("in", "out"):
            v = t[f"{s}_{k}"].dropna(); meas[f"{s}_{k}"] = dict(n=len(v), mean=float(v.mean()), median=float(v.median()), p90=float(v.quantile(0.9)), se=float(v.std() / np.sqrt(len(v))))
    out["measured"] = meas
    for k, v in meas.items(): print(f"{k:12s} n {v['n']:5d} mean {v['mean']*100:+.3f} % median {v['median']*100:+.3f} % p90 {v['p90']*100:+.3f} %  se {v['se']*100:.3f}")
    # scenarios: extra cost per side (fractions); missing 1m data -> measured mean of that column
    fill = lambda c: t[c].fillna(t[c].median()).values
    sc = {}
    sc["latency 1 min"] = (np.maximum(fill("in_lat1"), -0.01), np.maximum(fill("out_lat1"), -0.01))
    sc["latency 5 min VWAP"] = (np.maximum(fill("in_lat5"), -0.01), np.maximum(fill("out_lat5"), -0.01))
    sc["half-spread (CS)"] = (fill("in_spread") / 2, fill("out_spread") / 2)
    sc["spread + latency 5 min"] = (sc["half-spread (CS)"][0] + sc["latency 5 min VWAP"][0], sc["half-spread (CS)"][1] + sc["latency 5 min VWAP"][1])
    sq = t.sigma_day.fillna(t.sigma_day.median()).values; adv = t.adv.fillna(t.adv.median()).values
    for y in (1.0, 0.5):
        for Q in Q_GRID:
            imp = y * sq * np.sqrt(Q / adv); sc[f"impact Y={y} Q=${Q:,.0f}"] = (imp, imp)
            sc[f"all: spread+lat5+impact Y={y} Q=${Q:,.0f}"] = (sc["spread + latency 5 min"][0] + imp, sc["spread + latency 5 min"][1] + imp)
    for c in (0.0005, 0.001, 0.002, 0.003, 0.005, 0.0075, 0.01): sc[f"flat +{c*100:.2f} % / side"] = (np.full(len(t), c), np.full(len(t), c))
    res = {}
    for k, (ci, co) in sc.items():
        r = sharpe_with(t, ci, co, SINCE); r["mean_cost_side"] = float((np.mean(ci) + np.mean(co)) / 2); res[k] = r
        print(f"{k:40s} cost/side {r['mean_cost_side']*100:.3f} %  Sharpe {r['sharpe']:.2f}  CAGR {r['ann']*100:5.1f} %  mean/trade {r['mean_trade']*100:+.2f} %")
    out["scenarios_since2022"] = res
    # liquidity terciles of ADV: where does the edge live?
    t["adv_q"] = pd.qcut(t.adv, 3, labels=["low", "mid", "high"]); m = t[t.t_in >= SINCE]
    lq = {}
    for q, g in m.groupby("adv_q", observed=True):
        lq[str(q)] = dict(n=len(g), adv_median_usd=float(g.adv.median()), mean_ret=float(g.ret.mean()), in_lat5=float(g.in_lat5.mean()), out_lat5=float(g.out_lat5.mean()), spread=float(g.in_spread.mean()),
                          impact_1m=float((Y * g.sigma_day * np.sqrt(1e6 / g.adv)).mean()), q5_in_median=float(g.in_q5.median()))
    out["by_adv_tercile_since2022"] = lq; print(json.dumps(lq, indent=1, default=float))
    # worst coins
    bc = m.groupby("asset").agg(n=("ret", "size"), mean_ret=("ret", "mean"), adv=("adv", "median"), lat5=("in_lat5", "mean"), spread=("in_spread", "mean")).sort_values("adv")
    bc.to_csv(f"{R}/exec_cost_by_coin.csv"); print(bc.head(10).round(4).to_string())
    json.dump(out, open(f"{R}/exec_cost.json", "w"), indent=1, default=float)
