"""Open interest of the 8 original coins (BTC, ETH, BNB, ADA, DOT, SOL, XRP, LINK) for the out-of-sample test of the open-interest tilt (run_oi_oos.py).
Same public archive and same storage as fetch_oi_funding.py (data/perp4h_oi/oi-<SYM>.pkl, existing files are kept), but gentle on the server: 3 threads, a pause between requests,
and a stop at the first sign of throttling (HTTP 403/418/429 or more than 5 % of errors). Days = the 19 days before each entry of the frozen breakout events of the 8 coins, from 2021-01-01.
Usage: python fetch_oi_oos.py  (cached, can be stopped and restarted)"""
import sys, os, time, threading
sys.argv = [sys.argv[0]]
from core import *
from run_breakout import breakout_events
import fetch_oi_funding as fo
STOP = threading.Event(); ERR = [0, 0]


def get(sym, d):
    if STOP.is_set(): return d, "err"
    time.sleep(0.15); r = fo.day(sym, d); ERR[1] += 1
    if isinstance(r[1], str):
        ERR[0] += 1
        if ERR[1] >= 40 and ERR[0] / ERR[1] > 0.05: STOP.set()
    return r


if __name__ == "__main__":
    from concurrent.futures import ThreadPoolExecutor
    for a in ASSETS:
        sym = a; f = f"{fo.OUT}/oi-{sym}.pkl"; st = pd.read_pickle(f) if os.path.exists(f) else dict(df=pd.DataFrame(columns=["t", "oi", "oi_value"]), days=set())
        e = breakout_events(a, 12, 24, True); t = pd.to_datetime(df_of(a)["open_date"].values[e.i_in.values]); need = set()
        for x in t[t >= "2021-01-01"]: need |= set(pd.date_range((x - pd.Timedelta(days=19)).normalize(), x.normalize()))
        need = sorted({d for d in need if d >= pd.Timestamp("2021-01-01")} - st["days"])
        with ThreadPoolExecutor(3) as ex: res = list(ex.map(lambda d: get(sym, d), need))
        parts = [r for d, r in res if isinstance(r, pd.DataFrame)]; ok = {d for d, r in res if not isinstance(r, str)}
        st["df"] = pd.concat([st["df"]] + parts).drop_duplicates("t").sort_values("t").reset_index(drop=True); st["days"] |= ok; pd.to_pickle(st, f)
        print("oi", sym, "days", len(need), "with data", len(parts), "errors", sum(isinstance(r, str) for d, r in res), "first bar", st["df"].t.min(), flush=True)
        if STOP.is_set(): print("STOPPED: throttling or errors, restart later"); break
