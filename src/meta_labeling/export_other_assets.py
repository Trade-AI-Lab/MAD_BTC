"""
Convert the daily arrow files of quant_crypto (data/trad_etf: 36 US ETFs; data/futures_cont: 40 continuous futures) to pickles
<out>/etf-<TICKER>-1d.pkl and <out>/fut-<ROOT>-1d.pkl with columns open_date, open, high, low, close, volume.
Needs pyarrow: <quant_crypto>/.venv/bin/python export_other_assets.py <quant_crypto/data> <out_dir>
"""
import sys, glob, os, pandas as pd
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
for kind, pat, pre in (("trad_etf", "trad_etf-*-1d.arrow", "etf"), ("futures_cont", "fut-*_F-1d.arrow", "fut")):
    for f in sorted(glob.glob(f"{src}/{kind}/{pat}")):
        t = os.path.basename(f).split("-")[1].replace("_F", "")
        d = pd.read_feather(f)[["open_date", "open", "high", "low", "close", "volume"]]
        d["open_date"] = pd.to_datetime(d.open_date); d = d.dropna(subset=["open", "close"]).sort_values("open_date").drop_duplicates("open_date").reset_index(drop=True)
        d.to_pickle(f"{out}/{pre}-{t}-1d.pkl"); print(pre, t, len(d), d.open_date.iloc[0].date(), d.open_date.iloc[-1].date())
