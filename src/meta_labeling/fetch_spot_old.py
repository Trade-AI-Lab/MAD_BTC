"""Old Binance SPOT 4h bars (2017-08 to 2019-08) of every USDT pair that existed then, delisted pairs included, from data.binance.vision.
Purpose: a period never used in this project (all earlier tests start in 2019-09 or later, on perpetuals) to test the frozen breakout rule, see run_spot_old.py.
Stages (each resumable):
  python -u fetch_spot_old.py list       list USDT spot symbols (a few S3 requests) then their 4h monthly files (1 request per symbol) -> data/spot_old/manifest.csv
  python -u fetch_spot_old.py download   download only the months <= 2019-08 (3 threads, 0.25 s pause, stops on HTTP 403/418/429) -> data/spot_old/zips/
  python -u fetch_spot_old.py build      zips -> data/spot_old/spot-<SYM>-4h.pkl (open_date, timestamp_open, open, high, low, close, volume, qvol)
Politeness: at most 3 simultaneous connections, a pause between requests, automatic stop on rate-limit codes, files already on disk are never asked again."""
import os, sys, re, io, time, zipfile, threading, urllib.request, urllib.error, urllib.parse, glob
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
ROOT = os.path.abspath(__file__)[: os.path.abspath(__file__).find("MAD_BTC") + len("MAD_BTC")]; D = f"{ROOT}/data/spot_old"; Z = f"{D}/zips"
S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"; CDN = "https://data.binance.vision"; PFX = "data/spot/monthly/klines/"
LAST_MONTH = "2019-08"
PAUSE, THREADS, STOP = 0.25, 3, threading.Event()
NS = {"s": "http://s3.amazonaws.com/doc/2006-03-01/"}
NOT_CRYPTO = {"USDC", "BUSD", "TUSD", "FDUSD", "USDP", "PAX", "USDS", "USDSB", "SUSD", "DAI", "EUR", "GBP", "AUD", "BRL", "TRY", "RUB", "UAH", "NGN", "ZAR", "IDRT", "BIDR", "PAXG", "XAUT", "VAI", "UST", "AEUR", "USD1", "USDE"}


def http(url, binary=False):
    if STOP.is_set(): raise RuntimeError("stopped")
    time.sleep(PAUSE)
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-client"}), timeout=60) as r: b = r.read()
    except urllib.error.HTTPError as e:
        if e.code in (403, 418, 429): STOP.set(); print("STOP: HTTP", e.code, url, flush=True)
        raise
    return b if binary else b.decode()


def s3list(prefix, delim=True):
    keys, marker = [], ""
    while True:
        q = {"prefix": prefix, "max-keys": 1000, "marker": marker}
        if delim: q["delimiter"] = "/"
        root = ET.fromstring(http(S3 + "?" + urllib.parse.urlencode(q)))
        keys += [(e.find("s:Prefix", NS).text) for e in root.findall("s:CommonPrefixes", NS)] if delim else [(e.find("s:Key", NS).text, int(e.find("s:Size", NS).text)) for e in root.findall("s:Contents", NS)]
        if root.find("s:IsTruncated", NS).text != "true": return keys
        nm = root.find("s:NextMarker", NS); marker = nm.text if nm is not None else keys[-1] if delim else keys[-1][0]


def keep(s):
    if not s.endswith("USDT"): return False
    b = s[:-4]
    return b not in NOT_CRYPTO and not re.search(r"(UP|DOWN|BULL|BEAR)$", b)


def stage_list():
    os.makedirs(D, exist_ok=True)
    allsym = sorted(p[len(PFX):-1] for p in s3list(PFX)); syms = [s for s in allsym if keep(s)]; print(len(allsym), "spot symbols,", len(syms), "kept USDT pairs", flush=True)
    rows = []
    def one(s): return s, [(k, n) for k, n in s3list(f"{PFX}{s}/4h/", delim=False) if k.endswith(".zip")]
    with ThreadPoolExecutor(THREADS) as ex:
        for i, (s, fl) in enumerate(ex.map(one, syms)):
            for k, n in fl: rows.append({"symbol": s, "month": re.search(r"(\d{4}-\d{2})\.zip", k).group(1), "key": k, "size": n})
            if i % 100 == 0: print(i, "listed", flush=True)
    m = pd.DataFrame(rows); m.to_csv(f"{D}/manifest.csv", index=False); w = m[m.month <= LAST_MONTH]
    print(len(m), "monthly files in all;", len(w), "files up to", LAST_MONTH, "on", w.symbol.nunique(), "symbols")


def stage_download():
    m = pd.read_csv(f"{D}/manifest.csv"); m = m[m.month <= LAST_MONTH]; os.makedirs(Z, exist_ok=True)
    todo = [r for r in m.itertuples() if not os.path.exists(f"{Z}/{os.path.basename(r.key)}")]; print(len(todo), "files to download of", len(m), flush=True); done = [0]
    def one(r):
        if STOP.is_set(): return
        try: b = http(f"{CDN}/{urllib.parse.quote(r.key)}", True)
        except (urllib.error.HTTPError, RuntimeError): return
        open(f"{Z}/{os.path.basename(r.key)}.part", "wb").write(b); os.replace(f"{Z}/{os.path.basename(r.key)}.part", f"{Z}/{os.path.basename(r.key)}"); done[0] += 1
        if done[0] % 200 == 0: print(done[0], "done", flush=True)
    with ThreadPoolExecutor(THREADS) as ex: list(ex.map(one, todo))
    print("downloaded", done[0], "stopped" if STOP.is_set() else "complete")


def stage_build():
    m = pd.read_csv(f"{D}/manifest.csv"); m = m[m.month <= LAST_MONTH]; cols = ["t", "open", "high", "low", "close", "volume", "ct", "qvol", "n", "tbv", "tbq", "x"]; nb = 0
    for s, g in m.groupby("symbol"):
        parts = []
        for k in g.key:
            f = f"{Z}/{os.path.basename(k)}"
            if not os.path.exists(f): continue
            with zipfile.ZipFile(f) as z: raw = pd.read_csv(io.BytesIO(z.read(z.namelist()[0])), header=None, names=cols)
            raw = raw[pd.to_numeric(raw.t, errors="coerce").notna()].astype({"t": "int64"}); parts.append(raw)
        if not parts: continue
        d = pd.concat(parts).drop_duplicates("t").sort_values("t"); t = d.t.where(d.t < 10**14, d.t // 1000)
        o = pd.DataFrame({"timestamp_open": t.values, **{c: d[c].astype(float).values for c in ["open", "high", "low", "close", "volume", "qvol"]}})
        o["open_date"] = pd.to_datetime(o.timestamp_open, unit="ms"); o = o[["open_date", "timestamp_open", "open", "high", "low", "close", "volume", "qvol"]]
        o.to_pickle(f"{D}/spot-{s}-4h.pkl"); nb += 1
    print("built", nb, "coins")


if __name__ == "__main__": {"list": stage_list, "download": stage_download, "build": stage_build}[sys.argv[1]]()
