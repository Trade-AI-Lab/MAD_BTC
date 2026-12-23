"""
Convert the 1h perpetual klines of quant_crypto (data/perp_universe_1h, 63 Binance USDT perps, 2020-2026, includes delisted LUNA, EOS, MATIC)
to complete 4h bars (4 hourly bars each, aligned on 00/04/08/12/16/20 UTC) saved as one pickle per coin in OUT.
Needs pyarrow: run with the quant_crypto virtual environment, e.g.  <quant_crypto>/.venv/bin/python export_perp_4h.py <src_dir> <out_dir>
"""
import sys, glob, os, pandas as pd
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
for f in sorted(glob.glob(f"{src}/binance-*-klines-*.arrow")):
    sym = os.path.basename(f).split("-")[1]
    d = pd.read_feather(f)
    d["t"] = pd.to_datetime(d.open_time, unit="ms"); d = d.drop_duplicates("t").set_index("t").sort_index()
    g = d.resample("4h", closed="left", label="left")
    o = pd.DataFrame({"open": g.open.first(), "high": g.high.max(), "low": g.low.min(), "close": g.close.last(), "volume": g.volume.sum().astype(float), "n": g.open.count()})
    o = o[o.n == 4].drop(columns="n").dropna().reset_index().rename(columns={"t": "open_date"})
    o["timestamp_open"] = o.open_date.astype("int64") // 10**6
    o.to_pickle(f"{out}/perp-{sym}-4h.pkl"); print(sym, len(o), o.open_date.iloc[0], o.open_date.iloc[-1])
