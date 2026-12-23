"""
Export the real Binance funding rates of the perpetuals (quant_crypto/data/perp_universe/binance-<SYM>-fundingRate-*.arrow) as one pickle per coin:
columns t (settlement time rounded to the nearest minute, UTC) and rate (paid by longs when positive, per funding interval, usually 8 h).
Run with the quant_crypto virtual environment (pyarrow):  <quant_crypto>/.venv/bin/python export_perp_funding.py <perp_universe dir> <out dir>
"""
import sys, glob, os, pandas as pd
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
for f in sorted(glob.glob(f"{src}/binance-*-fundingRate-*.arrow")):
    sym = os.path.basename(f).split("-")[1]
    if not os.path.exists(f"{out}/perp-{sym}-4h.pkl"): continue          # only coins already exported as 4h bars
    d = pd.read_feather(f); t = pd.to_datetime(d.calc_time, unit="ms").dt.round("min")
    o = pd.DataFrame({"t": t, "rate": d.last_funding_rate.astype(float), "hours": d.funding_interval_hours}).drop_duplicates("t").sort_values("t")
    o.to_pickle(f"{out}/fund-{sym}.pkl"); print(sym, len(o), o.t.iloc[0], o.t.iloc[-1], round(o.rate.mean() * 1e4, 2), "bp/interval mean, hours", sorted(o.hours.unique()))
