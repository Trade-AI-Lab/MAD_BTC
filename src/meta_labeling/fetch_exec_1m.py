"""Execution study, step 1: download 1-minute Binance USDT-perpetual klines (public endpoint, closed candles) around every entry and exit of the frozen
breakout on the 50 perpetuals (run_newdata.py events, k=12 H=24 volume spike). For each trade and each side (in = open of the entry bar, out = open of the exit bar):
the first 30 one-minute bars of that 4h bar. Cache: data/exec1m/exec1m.pkl (not versioned), re-runs fetch only what is missing. Delisted coins may return nothing.
Usage: python fetch_exec_1m.py
"""
import sys, os, json, time, urllib.request, urllib.error
D0 = os.path.dirname(os.path.abspath(__file__)); ROOT0 = D0[: D0.find("MAD_BTC") + len("MAD_BTC")]
sys.argv = [sys.argv[0], f"{ROOT0}/data/perp4h"]
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
import run_newdata as nd
OUT = f"{ROOT0}/data/exec1m"; os.makedirs(OUT, exist_ok=True); P = f"{OUT}/exec1m.pkl"
URL = "https://fapi.binance.com/fapi/v1/klines?symbol={s}&interval=1m&startTime={t}&limit=30"
COLS = ["t", "open", "high", "low", "close", "vol", "ct", "qvol", "ntr", "tbvol", "tbqvol", "x"]


def get(job):
    sym, kind, t = job
    for k in range(5):
        try:
            with urllib.request.urlopen(URL.format(s=sym, t=t), timeout=30) as r: rows = json.load(r)
            time.sleep(0.05); return job, rows
        except urllib.error.HTTPError as e:
            if e.code in (418, 429): time.sleep(30 * (k + 1))
            else: return job, None
        except Exception: time.sleep(2)
    return job, None


if __name__ == "__main__":
    ev, _ = nd.build(True); jobs = []
    for r in ev.itertuples():
        sym = r.asset[2:]
        jobs += [(sym, "in", int(pd.Timestamp(r.t_in).value // 10**6)), (sym, "out", int(pd.Timestamp(r.t_out).value // 10**6))]
    old = pd.read_pickle(P) if os.path.exists(P) else pd.DataFrame(); done = set(zip(old.sym, old.kind, old.t0)) if len(old) else set()
    todo = [j for j in jobs if j not in done]; print(len(jobs), "jobs,", len(todo), "to fetch", flush=True); parts = [old] if len(old) else []; bad = 0
    with ThreadPoolExecutor(4) as ex:
        for n, (job, rows) in enumerate(ex.map(get, todo)):
            if not rows: bad += 1; continue
            d = pd.DataFrame(rows, columns=COLS).drop(columns="x"); d[["open", "high", "low", "close", "vol", "qvol", "tbvol", "tbqvol"]] = d[["open", "high", "low", "close", "vol", "qvol", "tbvol", "tbqvol"]].astype(float)
            d["sym"], d["kind"], d["t0"] = job; d["m"] = range(len(d)); parts.append(d)
            if n % 400 == 399: pd.concat(parts).to_pickle(P); print(n + 1, "done", flush=True)
    pd.concat(parts).to_pickle(P); print("saved", P, "failed jobs", bad)
