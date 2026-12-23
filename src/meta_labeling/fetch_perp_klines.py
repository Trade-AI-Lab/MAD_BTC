"""Append missing complete 4h bars (Binance USDT-perpetual klines, public endpoint, closed candles only) to data/perp4h/perp-<SYM>-4h.pkl.
The initial files were built by export_perp_4h.py (quant_crypto 1h perpetual klines, to 2026-09-30). Delisted coins get no new bars.
Usage: python fetch_perp_klines.py [--check]   (--check re-downloads the last stored bars of BTCUSDT and compares them, then exits)"""
import os, sys, time, glob, json, urllib.request
import pandas as pd
ROOT = os.path.abspath(__file__)[: os.path.abspath(__file__).find("MAD_BTC") + len("MAD_BTC")]; DIR = f"{ROOT}/data/perp4h"
URL = "https://fapi.binance.com/fapi/v1/klines?symbol={s}&interval=4h&startTime={t}&limit=1000"; H4 = 4 * 3600 * 1000
now_ms = int(time.time() * 1000)


def get(sym, t):
    with urllib.request.urlopen(URL.format(s=sym, t=t), timeout=30) as r: return json.load(r)


if "--check" in sys.argv:
    old = pd.read_pickle(f"{DIR}/perp-BTCUSDT-4h.pkl").sort_values("open_date"); t = int(old.timestamp_open.iloc[-5])
    k = pd.DataFrame(get("BTCUSDT", t)).iloc[:5, :6].astype(float); k.columns = ["t", "open", "high", "low", "close", "volume"]
    o = old.tail(5).reset_index(drop=True); print(pd.DataFrame({"t_ok": (k.t.values == o.timestamp_open.values), "open_rel": (k.open / o.open - 1).values, "close_rel": (k.close / o.close - 1).values, "vol_rel": (k.volume / o.volume - 1).values}))
    sys.exit()
for f in sorted(glob.glob(f"{DIR}/perp-*-4h.pkl")):
    sym = os.path.basename(f).split("-")[1]; old = pd.read_pickle(f).sort_values("open_date"); t = int(old.timestamp_open.iloc[-1]) + H4; rows = []
    while t < now_ms:
        try: k = get(sym, t)
        except Exception as e: print(sym, "error", e); break
        if not k: break
        rows += [x for x in k if x[6] < now_ms]; t = k[-1][0] + H4; time.sleep(0.1)
    if not rows: print(sym, "no new bars"); continue
    n = pd.DataFrame(rows).iloc[:, :6]; n.columns = ["timestamp_open", "open", "high", "low", "close", "volume"]; n = n.astype({"timestamp_open": "int64", "open": float, "high": float, "low": float, "close": float, "volume": float})
    n["open_date"] = pd.to_datetime(n.timestamp_open, unit="ms"); out = pd.concat([old, n[old.columns]]).drop_duplicates("timestamp_open").sort_values("open_date").reset_index(drop=True)
    out.to_pickle(f); print(sym, "+", len(out) - len(old), "bars, last", out.open_date.iloc[-1])
