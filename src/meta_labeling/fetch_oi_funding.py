"""Public Binance data for the open-interest / funding test (run_oi_funding.py).
1. Funding: extends data/perp4h/fund-<SYM>.pkl (made by export_perp_funding.py from quant_crypto, to 2026-09-30) to today with fapi /fundingRate (settlement times, rate paid by the longs).
2. Open interest: the daily 'metrics' archives of data.binance.vision (5-minute sum_open_interest and sum_open_interest_value, from 2021) for every coin and every day within 19 days before an entry of the 1659 frozen-rule trades
   (results/exec_cost_trades.csv); each day is reduced to its 4h bins (last record of each bin) and stored in data/perp4h_oi/oi-<SYM>.pkl (columns t = bar open, oi, oi_value). Missing days (404) are recorded as absent.
Usage: python fetch_oi_funding.py   (cached)"""
import os, io, sys, time, json, zipfile, urllib.request, urllib.error
import pandas as pd
from concurrent.futures import ThreadPoolExecutor
ROOT = os.path.abspath(__file__)[: os.path.abspath(__file__).find("MAD_BTC") + len("MAD_BTC")]; D = f"{ROOT}/data/perp4h"; OUT = f"{ROOT}/data/perp4h_oi"; os.makedirs(OUT, exist_ok=True)
now_ms = int(time.time() * 1000)


def api(url):
    for k in range(4):
        try:
            with urllib.request.urlopen(url, timeout=30) as r: return json.load(r)
        except Exception as e: time.sleep(1 + k)
    return None


def funding():
    for f in sorted(os.listdir(D)):
        if not f.startswith("fund-"): continue
        sym = f[5:-4]; o = pd.read_pickle(f"{D}/{f}"); t = int(o.t.max().value // 10**6) + 1; rows = []
        while t < now_ms:
            k = api(f"https://fapi.binance.com/fapi/v1/fundingRate?symbol={sym}&startTime={t}&limit=1000")
            if not k: break
            rows += k; t = k[-1]["fundingTime"] + 1; time.sleep(0.1)
        if rows:
            n = pd.DataFrame({"t": pd.to_datetime([r["fundingTime"] for r in rows], unit="ms").round("min"), "rate": [float(r["fundingRate"]) for r in rows]}); n["hours"] = 8
            o = pd.concat([o, n]).drop_duplicates("t").sort_values("t").reset_index(drop=True); o.to_pickle(f"{D}/{f}")
        print("funding", sym, len(rows), "new; last", o.t.max(), flush=True)


def day(sym, d):
    url = f"https://data.binance.vision/data/futures/um/daily/metrics/{sym}/{sym}-metrics-{d:%Y-%m-%d}.zip"
    for k in range(3):
        try:
            with urllib.request.urlopen(url, timeout=30) as r: z = zipfile.ZipFile(io.BytesIO(r.read()))
            x = pd.read_csv(z.open(z.namelist()[0]), usecols=["create_time", "sum_open_interest", "sum_open_interest_value"], parse_dates=["create_time"])
            x = x.set_index("create_time").resample("4h", label="left", closed="left").last().dropna().reset_index()
            return d, pd.DataFrame({"t": x.create_time, "oi": x.sum_open_interest.astype(float), "oi_value": x.sum_open_interest_value.astype(float)})
        except urllib.error.HTTPError as e:
            if e.code == 404: return d, None
            time.sleep(1 + k)
        except Exception: time.sleep(1 + k)
    return d, "err"


def oi(tr=None):
    """tr: DataFrame with asset, t_in (default: results/exec_cost_trades.csv; frozen_size_oi.py passes the forward trades)."""
    if tr is None: tr = pd.read_csv(f"{ROOT}/src/meta_labeling/results/exec_cost_trades.csv", parse_dates=["t_in"])
    tr = tr[tr.t_in >= "2021-01-01"]; jobs = []
    for a, g in tr.groupby("asset"):
        sym = a[2:]; f = f"{OUT}/oi-{sym}.pkl"; st = pd.read_pickle(f) if os.path.exists(f) else dict(df=pd.DataFrame(columns=["t", "oi", "oi_value"]), days=set())
        need = set()
        for t in g.t_in: need |= set(pd.date_range((t - pd.Timedelta(days=19)).normalize(), t.normalize()))
        need = {d for d in need if d >= pd.Timestamp("2021-01-01") and d < pd.Timestamp.utcnow().tz_localize(None).normalize()} - st["days"]; jobs.append((sym, f, st, sorted(need)))
    print("days to fetch:", sum(len(j[3]) for j in jobs), flush=True)
    for sym, f, st, need in jobs:
        if not need: continue
        with ThreadPoolExecutor(12) as ex: res = list(ex.map(lambda d: day(sym, d), need))
        parts = [r for d, r in res if isinstance(r, pd.DataFrame)]; ok = {d for d, r in res if not (isinstance(r, str))}
        st["df"] = pd.concat([st["df"]] + parts).drop_duplicates("t").sort_values("t").reset_index(drop=True); st["days"] |= ok; pd.to_pickle(st, f)
        print("oi", sym, "fetched", len(need), "days;", sum(isinstance(r, pd.DataFrame) for d, r in res), "with data;", sum(isinstance(r, str) for d, r in res), "errors; bars", len(st["df"]), flush=True)


if __name__ == "__main__":
    funding(); oi()
