"""Download the taker-buy base volume of every 4h bar of the perpetuals of data/perp4h (Binance USDT-perpetual klines, public endpoint, field 9) into data/perp4h_taker/taker-<SYM>-4h.pkl
(columns timestamp_open, volume, taker_buy). Closed candles only. Usage: python fetch_taker.py   (cached: only missing bars are downloaded)"""
import os, sys, time, glob, json, urllib.request
import pandas as pd
ROOT = os.path.abspath(__file__)[: os.path.abspath(__file__).find("MAD_BTC") + len("MAD_BTC")]; DIR = f"{ROOT}/data/perp4h"; OUT = f"{ROOT}/data/perp4h_taker"; os.makedirs(OUT, exist_ok=True)
URL = "https://fapi.binance.com/fapi/v1/klines?symbol={s}&interval=4h&startTime={t}&limit=1500"; H4 = 4 * 3600 * 1000; now_ms = int(time.time() * 1000)


def get(sym, t):
    with urllib.request.urlopen(URL.format(s=sym, t=t), timeout=30) as r: return json.load(r)


for f in sorted(glob.glob(f"{DIR}/perp-*-4h.pkl")):
    sym = os.path.basename(f).split("-")[1]; o = f"{OUT}/taker-{sym}-4h.pkl"; base = pd.read_pickle(f); t = int(base.timestamp_open.min()); old = None
    if os.path.exists(o): old = pd.read_pickle(o); t = int(old.timestamp_open.max()) + H4
    rows = []
    while t < now_ms:
        try: k = get(sym, t)
        except Exception as e: print(sym, "error", e); break
        if not k: break
        rows += [(x[0], float(x[5]), float(x[9])) for x in k if x[6] < now_ms]; t = k[-1][0] + H4; time.sleep(0.1)
    n = pd.DataFrame(rows, columns=["timestamp_open", "volume", "taker_buy"])
    out = pd.concat([old, n]) if old is not None else n; out = out.drop_duplicates("timestamp_open").sort_values("timestamp_open").reset_index(drop=True); out.to_pickle(o)
    m = base.merge(out, on="timestamp_open", suffixes=("", "_k")); print(sym, len(out), "bars; matched", len(m), "of", len(base), "; volume rel diff max", float((m.volume / m.volume_k - 1).abs().max()) if len(m) else None, flush=True)
