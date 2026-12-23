"""Long/short ratios of the public Binance 'metrics' archive for the 8 original coins (same days as fetch_oi_oos.py: the 19 days before each frozen breakout event from 2021-01-01).
Columns kept, last 5-minute record of each 4h bin: ta = count_toptrader_long_short_ratio (top traders, accounts), tp = sum_toptrader_long_short_ratio (top traders, positions),
ga = count_long_short_ratio (all accounts), tk = sum_taker_long_short_vol_ratio (taker volume). Stored in data/perp4h_ls/ls-<SYM>.pkl (gitignored like the other data).
Gentle: 3 threads, 0.15 s pause, stop at repeated errors or HTTP 403/418/429. Usage: python fetch_toptrader.py (cached)"""
import sys, os, io, time, zipfile, threading, urllib.request, urllib.error
sys.argv = [sys.argv[0]]
from core import *
from run_breakout import breakout_events
OUT = f"{ROOT}/data/perp4h_ls"; os.makedirs(OUT, exist_ok=True); STOP = threading.Event(); ERR = [0, 0]; LOCK = threading.Lock()
MAP = {"count_toptrader_long_short_ratio": "ta", "sum_toptrader_long_short_ratio": "tp", "count_long_short_ratio": "ga", "sum_taker_long_short_vol_ratio": "tk"}


def day(sym, d):
    url = f"https://data.binance.vision/data/futures/um/daily/metrics/{sym}/{sym}-metrics-{d:%Y-%m-%d}.zip"
    for k in range(3):
        if STOP.is_set(): return d, "err"
        try:
            with urllib.request.urlopen(url, timeout=30) as r: z = zipfile.ZipFile(io.BytesIO(r.read()))
            x = pd.read_csv(z.open(z.namelist()[0]), usecols=["create_time"] + list(MAP), parse_dates=["create_time"]).set_index("create_time")
            x = x.resample("4h", label="left", closed="left").last().dropna(how="all").rename(columns=MAP).reset_index().rename(columns={"create_time": "t"}); return d, x
        except urllib.error.HTTPError as e:
            if e.code == 404: return d, None
            if e.code in (403, 418, 429): STOP.set(); return d, "err"
            time.sleep(1 + k)
        except Exception: time.sleep(1 + k)
    return d, "err"


def get(sym, d):
    time.sleep(0.15); r = day(sym, d)
    with LOCK:
        ERR[1] += 1
        if isinstance(r[1], str):
            ERR[0] += 1
            if ERR[1] >= 40 and ERR[0] / ERR[1] > 0.05: STOP.set()
    return r


if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor
    for sym in ASSETS:
        f = f"{OUT}/ls-{sym}.pkl"; st = pd.read_pickle(f) if os.path.exists(f) else dict(df=pd.DataFrame(columns=["t", "ta", "tp", "ga", "tk"]), days=set())
        e = breakout_events(sym, 12, 24, True); t = pd.to_datetime(df_of(sym)["open_date"].values[e.i_in.values]); need = set()
        for x in t[t >= "2021-01-01"]: need |= set(pd.date_range((x - pd.Timedelta(days=19)).normalize(), x.normalize()))
        need = sorted({d for d in need if d >= pd.Timestamp("2021-01-01")} - st["days"])
        with ThreadPoolExecutor(3) as ex: res = list(ex.map(lambda d: get(sym, d), need))
        parts = [r for d, r in res if isinstance(r, pd.DataFrame)]; ok = {d for d, r in res if not isinstance(r, str)}
        st["df"] = pd.concat([st["df"]] + parts).drop_duplicates("t").sort_values("t").reset_index(drop=True); st["days"] |= ok; pd.to_pickle(st, f)
        print("ls", sym, "days", len(need), "with data", len(parts), "errors", sum(isinstance(r, str) for d, r in res), "first bar", st["df"].t.min(), flush=True)
        if STOP.is_set(): print("STOPPED: throttling or errors, restart later"); break
