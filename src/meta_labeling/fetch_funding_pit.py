"""Funding settlements for the coins and months of the survivorship-free trades (results/pit_universe_trades.csv), from the monthly funding archives of data.binance.vision.
Only the (coin, month) pairs spanned by a trade (entry month to exit month) that are not already covered by data/perp4h/fund-<SYM>.pkl are downloaded (404 = no file, recorded as absent).
Stages:  python -u fetch_funding_pit.py download   (3 threads, 0.25 s pause, stops on HTTP 403/418/429, resumable) -> data/perp_pit/fzips/
         python -u fetch_funding_pit.py build      -> data/perp_pit/fund-<SYM>.pkl (columns t, rate, hours), merged with the existing perp4h file when there is one."""
import os, sys, io, time, zipfile, threading, urllib.request, urllib.error
import pandas as pd
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.abspath(__file__)[: os.path.abspath(__file__).find("MAD_BTC") + len("MAD_BTC")]; PIT = f"{ROOT}/data/perp_pit"; FZ = f"{PIT}/fzips"; OLDF = f"{ROOT}/data/perp4h"
CDN = "https://data.binance.vision/data/futures/um/monthly/fundingRate"; PAUSE, THREADS, STOP = 0.25, 3, threading.Event()


def needed():
    t = pd.read_csv(f"{ROOT}/src/meta_labeling/results/pit_universe_trades.csv", parse_dates=["t_in"]); rows = set(); first = {}
    for s, g in t.groupby("asset"):
        d = pd.read_pickle(f"{PIT}/perp-{s}-4h.pkl"); od = pd.DatetimeIndex(d.open_date); first[s] = od[0]
        old = pd.read_pickle(f"{OLDF}/fund-{s}.pkl").t.min() if os.path.exists(f"{OLDF}/fund-{s}.pkl") else None
        for i0, i1 in zip(g.i_in, g.i_out):
            for m in pd.period_range(od[i0].to_period("M"), od[min(i1, len(od) - 1)].to_period("M"), freq="M"):
                if old is not None and old <= max(m.start_time, od[0]) + pd.Timedelta(days=1): continue
                rows.add((s, str(m)))
    return sorted(rows)


def stage_download():
    pairs = [(s, m) for s, m in needed() if m <= "2026-11"]; os.makedirs(FZ, exist_ok=True); todo = [(s, m) for s, m in pairs if not os.path.exists(f"{FZ}/{s}-{m}.zip") and not os.path.exists(f"{FZ}/{s}-{m}.404")]
    print(len(todo), "files to ask of", len(pairs), flush=True); done = [0, 0]
    def one(p):
        s, m = p
        if STOP.is_set(): return
        time.sleep(PAUSE)
        try:
            with urllib.request.urlopen(urllib.request.Request(f"{CDN}/{s}/{s}-fundingRate-{m}.zip", headers={"User-Agent": "research-client"}), timeout=60) as r: b = r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404: open(f"{FZ}/{s}-{m}.404", "w").close(); done[1] += 1
            elif e.code in (403, 418, 429): STOP.set(); print("STOP: HTTP", e.code, s, m, flush=True)
            return
        except Exception: return
        open(f"{FZ}/{s}-{m}.zip", "wb").write(b); done[0] += 1
        if (done[0] + done[1]) % 200 == 0: print(done, flush=True)
    with ThreadPoolExecutor(THREADS) as ex: list(ex.map(one, todo))
    print("downloaded", done[0], "absent (404)", done[1], "stopped" if STOP.is_set() else "complete")


def stage_build():
    pairs = needed(); syms = sorted({s for s, _ in pairs}); n = 0
    for s in {x for x, _ in pairs} | {f[5:-4] for f in os.listdir(OLDF) if f.startswith("fund-")} & set(pd.read_csv(f"{ROOT}/src/meta_labeling/results/pit_universe_trades.csv").asset):
        parts = []
        if os.path.exists(f"{OLDF}/fund-{s}.pkl"): parts.append(pd.read_pickle(f"{OLDF}/fund-{s}.pkl")[["t", "rate", "hours"]])
        for m in sorted({m for x, m in pairs if x == s}):
            f = f"{FZ}/{s}-{m}.zip"
            if not os.path.exists(f): continue
            with zipfile.ZipFile(f) as z: x = pd.read_csv(z.open(z.namelist()[0]))
            parts.append(pd.DataFrame({"t": pd.to_datetime(x.calc_time, unit="ms").dt.round("min"), "rate": x.last_funding_rate.astype(float), "hours": x.funding_interval_hours}))
        if parts: pd.concat(parts).drop_duplicates("t").sort_values("t").reset_index(drop=True).to_pickle(f"{PIT}/fund-{s}.pkl"); n += 1
    print("built", n, "funding files")


if __name__ == "__main__": {"download": stage_download, "build": stage_build}[sys.argv[1]]()
