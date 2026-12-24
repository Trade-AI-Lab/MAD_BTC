"""Survivorship-free universe of Binance USDT perpetuals: every symbol ever listed (delisted included) from data.binance.vision.
Stages (run in order, each resumable):
  python fetch_universe.py list       list symbols and their monthly 4h files (S3 listing, ~600 small requests) -> data/perp_pit/manifest.csv, + 1 exchangeInfo request
  python fetch_universe.py download   download the monthly 4h zips (3 threads, 0.15 s pause, stops on HTTP 403/418/429) -> data/perp_pit/zips/
  python fetch_universe.py build      zips -> data/perp_pit/perp-<SYM>-4h.pkl (open_date, timestamp_open, open, high, low, close, volume, qvol)
Politeness: no more than 3 simultaneous connections, a pause between requests, automatic stop on rate-limit codes, files already on disk are never asked again."""
import os, sys, re, io, time, json, zipfile, threading, urllib.request, urllib.error, urllib.parse
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
ROOT = os.path.abspath(__file__)[: os.path.abspath(__file__).find("MAD_BTC") + len("MAD_BTC")]; D = f"{ROOT}/data/perp_pit"; Z = f"{D}/zips"
S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"; CDN = "https://data.binance.vision"; PFX = "data/futures/um/monthly/klines/"
PAUSE, THREADS, STOP = 0.25, 3, threading.Event()
NS = {"s": "http://s3.amazonaws.com/doc/2006-03-01/"}


def http(url, binary=False):
    if STOP.is_set(): raise RuntimeError("stopped")
    time.sleep(PAUSE)
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-client"}), timeout=60) as r: b = r.read()
    except urllib.error.HTTPError as e:
        if e.code in (403, 418, 429): STOP.set(); print("STOP: HTTP", e.code, url)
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


def stage_list():
    os.makedirs(D, exist_ok=True)
    syms = sorted(p[len(PFX):-1] for p in s3list(PFX)); syms = [s for s in syms if s.endswith("USDT") and "_" not in s]; print(len(syms), "USDT perpetual symbols (dated futures excluded)")
    rows = []
    def one(s):
        return s, [(k, n) for k, n in s3list(f"{PFX}{s}/4h/", delim=False) if k.endswith(".zip")]
    with ThreadPoolExecutor(THREADS) as ex:
        for s, fl in ex.map(one, syms):
            for k, n in fl: rows.append({"symbol": s, "month": re.search(r"(\d{4}-\d{2})\.zip", k).group(1), "key": k, "size": n})
    pd.DataFrame(rows).to_csv(f"{D}/manifest.csv", index=False); print(len(rows), "monthly files")
    info = json.loads(http("https://fapi.binance.com/fapi/v1/exchangeInfo"))
    pd.DataFrame([{"symbol": x["symbol"], "status": x["status"], "contractType": x["contractType"], "onboard": x["onboardDate"], "delivery": x["deliveryDate"]} for x in info["symbols"]]).to_csv(f"{D}/exchange_info.csv", index=False)


NOT_CRYPTO = {"XAU", "XAG", "PAXG", "XPT", "XPD", "USDC", "BUSD", "TUSD", "FDUSD", "USDP", "EUR", "GBP"}


def crypto_symbols():
    """symbols kept in the universe: no tokenised stocks / commodities (contractType TRADIFI_PERPETUAL), no stablecoin or metal underlying"""
    e = pd.read_csv(f"{D}/exchange_info.csv"); bad = set(e[e.contractType == "TRADIFI_PERPETUAL"].symbol)
    return lambda s: s not in bad and s[:-4] not in NOT_CRYPTO


def stage_download():
    m = pd.read_csv(f"{D}/manifest.csv"); m = m[m.symbol.map(crypto_symbols())]; os.makedirs(Z, exist_ok=True); todo = [r for r in m.itertuples() if not os.path.exists(f"{Z}/{os.path.basename(r.key)}")]; print(len(todo), "files to download of", len(m)); done = [0]
    def one(r):
        if STOP.is_set(): return
        try: b = http(f"{CDN}/{urllib.parse.quote(r.key)}", True)
        except urllib.error.HTTPError as e:
            if e.code == 404: return
            return
        except RuntimeError: return
        open(f"{Z}/{os.path.basename(r.key)}.part", "wb").write(b); os.replace(f"{Z}/{os.path.basename(r.key)}.part", f"{Z}/{os.path.basename(r.key)}"); done[0] += 1
        if done[0] % 500 == 0: print(done[0], "done", flush=True)
    with ThreadPoolExecutor(THREADS) as ex: list(ex.map(one, todo))
    print("downloaded", done[0], "stopped" if STOP.is_set() else "complete")


def stage_build():
    m = pd.read_csv(f"{D}/manifest.csv"); m = m[m.symbol.map(crypto_symbols())]; cols = ["t", "open", "high", "low", "close", "volume", "ct", "qvol", "n", "tbv", "tbq", "x"]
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
        o.to_pickle(f"{D}/perp-{s}-4h.pkl")
    print("built", len(glob.glob(f"{D}/perp-*-4h.pkl")) if (glob := __import__("glob")) else 0, "coins")


if __name__ == "__main__": {"list": stage_list, "download": stage_download, "build": stage_build}[sys.argv[1]]()
