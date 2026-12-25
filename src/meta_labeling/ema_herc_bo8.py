"""EMA view of bo8, the HERC+PAMR book of quant_crypto and BTC (descriptive, no test, nothing frozen).

Reads results/herc_bo8_curves.csv (written by curves_herc_bo8.py) and joins one daily series per strategy: the backtest block
before the first paper date, then the paper block. On it, with an exponential half-life of HL business days:
  EMA return  = EMA mean of the daily return x 252 (per year, simple returns);
  EMA Sharpe  = EMA mean / EMA standard deviation x sqrt(252).
The first HL days are dropped (warm-up). bo8 is often out of the market, so its EMA standard deviation becomes small and one trade
moves its EMA Sharpe a lot.
Usage: python ema_herc_bo8.py [HL]  -> results/herc_bo8_ema.csv, results/herc_bo8_ema.json
"""
import json, sys
import numpy as np, pandas as pd

OUT = "results"
HL = int(sys.argv[1]) if len(sys.argv) > 1 else 63
K = ("herc", "bo8", "btc")


def main():
    d = pd.read_csv(f"{OUT}/herc_bo8_curves.csv", parse_dates=["date"])
    p0 = d.loc[d.block == "paper", "date"].min()
    r = pd.concat([d[(d.block == "backtest") & (d.date < p0)], d[d.block == "paper"]]).set_index("date")[list(K)]
    m, v = r.ewm(halflife=HL).mean(), r.ewm(halflife=HL).var()
    ret, sh = (m * 252).iloc[HL:], (m / np.sqrt(v) * np.sqrt(252)).iloc[HL:]
    pd.concat({"ret": ret, "sharpe": sh}, axis=1).to_csv(f"{OUT}/herc_bo8_ema.csv")
    out = {"halflife": HL, "join_date": str(p0.date()), "start": str(sh.index[0].date()), "end": str(sh.index[-1].date()), "n": int(len(sh)),
           "share_sharpe_above_btc": {k: float((sh[k] > sh.btc).mean()) for k in ("herc", "bo8")},
           "share_herc_above_bo8": float((sh.herc > sh.bo8).mean()),
           "share_sharpe_negative": {k: float((sh[k] < 0).mean()) for k in K},
           "last_sharpe": {k: float(sh[k].iloc[-1]) for k in K}, "last_ret": {k: float(ret[k].iloc[-1]) for k in K},
           "min_sharpe": {k: float(sh[k].min()) for k in K}, "max_sharpe": {k: float(sh[k].max()) for k in K},
           "by_year_mean_sharpe": {str(y): {k: float(g[k].mean()) for k in K} for y, g in sh.groupby(sh.index.year)}}
    json.dump(out, open(f"{OUT}/herc_bo8_ema.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
