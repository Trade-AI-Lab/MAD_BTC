"""
Long-horizon trend with volatility targeting (run_tsmom.py) applied to CRYPTO, same specification with the windows in calendar days:
12-month = 365 bars, 6-month = 182, MAD L = 91 (slow window 364); 365 bars a year; 10 % volatility target per coin (60-day volatility); signal and size updated every 7 bars;
cost 0.1 %/side as in the other crypto studies (0.05 % shown as sensitivity). Daily bars are built from complete 4h bars (open of the 00:00 UTC bar).
Groups: BTC alone, the 8 coins of the main study (spot), the 50 other perpetuals of run_newdata.py (funding NOT modelled; for shorts it would be received or paid with the opposite sign).
Control and benchmark exactly as in run_tsmom.py (common circular shift of the class's signals; benchmark = same sizing, always long).
Usage: python run_tsmom_crypto.py <dir with perp-<SYM>-4h.pkl>
"""
import sys, glob, os
import numpy as np, pandas as pd
import run_tsmom as T
import run_otherassets as O
from core import ASSETS, ROOT

SRC = sys.argv[1]
T.BPY = O.BPY = 365; T.REB = 7; T.FEE = 0.001; T.W12, T.W6, T.LM = 365, 182, 91
OLD = set(ASSETS) | {"PAXGUSDT", "XAUUSDT", "XAGUSDT"}
SEC = {}


def daily(df):
    d = df.sort_values("open_date").copy(); d["day"] = d.open_date.dt.floor("D"); g = d.groupby("day")
    o = pd.DataFrame({"open_date": g.open_date.first(), "open": g.open.first(), "close": g.close.last(), "n": g.open.count()})
    return o[o.n == 6].drop(columns="n").reset_index(drop=True)


for a in ASSETS: SEC["c-" + a] = daily(pd.read_pickle(f"{ROOT}/data/binance-{a}-4h.pkl"))
syms = sorted(os.path.basename(f).split("-")[1] for f in glob.glob(f"{SRC}/perp-*-4h.pkl")); NEW = [s for s in syms if s not in OLD]
for s in NEW: SEC["p-" + s] = daily(pd.read_pickle(f"{SRC}/perp-{s}-4h.pkl"))
O.load = T.load = lambda key: SEC[key].assign(volume=0.0, high=lambda d: d.open, low=lambda d: d.open)  # only open and close are used


def main():
    AS = {k: T.A2(k) for k in SEC}
    groups = {"BTC": ["c-BTCUSDT"], "8 coins": ["c-" + a for a in ASSETS], "50 perps": ["p-" + s for s in NEW]}
    rows = []
    for g, keys in groups.items(): rows += T.evaluate(g, keys, AS, fee_alt=0.0005)
    R = pd.DataFrame(rows).rename(columns={"sharpe_fee10": "sharpe_fee05"}); R.to_csv("results/tsmom_crypto_summary.csv", index=False); pd.set_option("display.width", 250)
    for k in groups: print(k, "from", min(AS[x].idx[AS[x].start] for x in groups[k]).date(), "to", max(AS[x].idx[-1] for x in groups[k]).date(), len(groups[k]), "coins")
    print(R.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
