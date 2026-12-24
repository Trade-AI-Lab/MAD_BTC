"""Live copy of the survivorship-free perpetual universe, for the forward test of frozen_pit.py.
data/perp_pit_live/perp-<SYM>-4h.pkl = the monthly-archive history of data/perp_pit (fetch_universe.py, to 2026-11-30, never modified here)
followed by the complete 4h bars of the public USDT-perpetual klines endpoint (same fields: open, high, low, close, volume, quote volume).
  python fetch_pit_live.py            1 exchangeInfo request, then for each USDT perpetual that is TRADING or SETTLING: one klines request per 499 missing bars.
                                      New listings start at their onboard date. A delisted coin leaves exchangeInfo (it does not stay as SETTLING), so a coin whose
                                      file is not in the live list gets its last bars from the public daily archive (data.binance.vision, one file per day, from its
                                      last bar until a missing day at least 3 days old; then it is written to ended_done.csv and never asked again). This also fills
                                      the last partial month that the monthly archive lacks for some coins delisted mid-month (e.g. BTCST, traded on 2026-07-01).
  python fetch_pit_live.py --check    re-downloads the last 5 archive bars of BTCUSDT, ETHUSDT, SOLUSDT and compares them with data/perp_pit (no file written).
Politeness: one connection, 0.25 s pause, limit 499 (weight 2), pause 60 s if the used weight passes 1200 per minute, stop at once on HTTP 403/418/429."""
import os, io, sys, time, glob, json, shutil, zipfile, urllib.request, urllib.error, urllib.parse
import pandas as pd
ROOT = os.path.abspath(__file__)[: os.path.abspath(__file__).find("MAD_BTC") + len("MAD_BTC")]
SRC, DIR = f"{ROOT}/data/perp_pit", f"{ROOT}/data/perp_pit_live"
API = "https://fapi.binance.com"; H4 = 4 * 3600 * 1000; LIMIT, PAUSE = 499, 0.25
NOT_CRYPTO = {"XAU", "XAG", "PAXG", "XPT", "XPD", "USDC", "BUSD", "TUSD", "FDUSD", "USDP", "EUR", "GBP"}
COLS = ["open_date", "timestamp_open", "open", "high", "low", "close", "volume", "qvol"]


class Stop(Exception): pass


def http(path):
    time.sleep(PAUSE)
    try:
        with urllib.request.urlopen(urllib.request.Request(API + path, headers={"User-Agent": "research-client"}), timeout=30) as r:
            w = int(r.headers.get("X-MBX-USED-WEIGHT-1M", "0") or 0); b = json.load(r)
    except urllib.error.HTTPError as e:
        if e.code in (403, 418, 429): raise Stop(f"HTTP {e.code} on {path}")
        raise
    if w > 1200: print("used weight", w, "-> pause 60 s", flush=True); time.sleep(60)
    return b


def klines(sym, t0, now_ms):
    rows, t = [], t0
    for _ in range(40):
        if t + H4 > now_ms: break                                              # no complete bar can exist yet: no request
        k = http(f"/fapi/v1/klines?symbol={urllib.parse.quote(sym)}&interval=4h&startTime={t}&limit={LIMIT}")
        if not k: break
        rows += [x for x in k if x[6] < now_ms]; t = k[-1][0] + H4
        if len(k) < LIMIT: break
    if not rows: return None
    n = pd.DataFrame([x[:8] for x in rows], columns=["timestamp_open", "open", "high", "low", "close", "volume", "ct", "qvol"]).drop(columns="ct")
    n = n.astype({"timestamp_open": "int64", **{c: float for c in ["open", "high", "low", "close", "volume", "qvol"]}})
    n["open_date"] = pd.to_datetime(n.timestamp_open, unit="ms"); return n[COLS]


def daily_archive(sym, day):
    """4h klines of one UTC day from the public daily archive; None if the file does not exist (404)."""
    time.sleep(PAUSE); url = f"https://data.binance.vision/data/futures/um/daily/klines/{sym}/4h/{sym}-4h-{day:%Y-%m-%d}.zip"
    try:
        with urllib.request.urlopen(urllib.request.Request(urllib.parse.quote(url, safe=":/"), headers={"User-Agent": "research-client"}), timeout=30) as r:
            z = zipfile.ZipFile(io.BytesIO(r.read()))
    except urllib.error.HTTPError as e:
        if e.code in (403, 418, 429): raise Stop(f"HTTP {e.code} on {url}")
        if e.code == 404: return None
        raise
    x = pd.read_csv(z.open(z.namelist()[0]), header=None)
    x = x[pd.to_numeric(x[0], errors="coerce").notna()]                          # newer files have a header line
    n = pd.DataFrame({"timestamp_open": x[0].astype("int64"), **{c: x[i].astype(float) for c, i in
                      (("open", 1), ("high", 2), ("low", 3), ("close", 4), ("volume", 5), ("qvol", 7))}})
    n["open_date"] = pd.to_datetime(n.timestamp_open, unit="ms"); return n[COLS]


def fill_ended(live_syms, now_ms):
    """last bars of coins that left the live list, from the daily archive; returns bars added"""
    done_f = f"{DIR}/ended_done.csv"; done = set(pd.read_csv(done_f).symbol) if os.path.exists(done_f) else set(); added = 0
    today = pd.Timestamp(now_ms, unit="ms").normalize()
    for f in sorted(glob.glob(f"{DIR}/perp-*-4h.pkl")):
        s = os.path.basename(f).split("-")[1]
        if s in live_syms or s in done: continue
        old = pd.read_pickle(f).sort_values("open_date"); day = old.open_date.iloc[-1].normalize(); parts = []
        while day < today:
            n = daily_archive(s, day)
            if n is None:
                if day <= today - pd.Timedelta(days=3): done.add(s)
                break
            parts.append(n); day += pd.Timedelta(days=1)
        if parts:
            out = pd.concat([old[COLS]] + parts).drop_duplicates("timestamp_open").sort_values("open_date").reset_index(drop=True)
            k = len(out) - len(old)
            if k: out.to_pickle(f); added += k; print(s, "+", k, "bars from the daily archive, last", out.open_date.max(), flush=True)
    pd.DataFrame({"symbol": sorted(done)}).to_csv(done_f, index=False); return added


def check():
    for s in ("BTCUSDT", "ETHUSDT", "SOLUSDT"):
        a = pd.read_pickle(f"{SRC}/perp-{s}-4h.pkl").sort_values("open_date").tail(5).reset_index(drop=True)
        b = klines(s, int(a.timestamp_open.iloc[0]), int(a.timestamp_open.iloc[-1]) + 2 * H4).head(5).reset_index(drop=True)
        print(s, "same times:", bool((a.timestamp_open.values == b.timestamp_open.values).all()),
              "max rel diff close/vol/qvol:", *[f"{(b[c] / a[c] - 1).abs().max():.2e}" for c in ("close", "volume", "qvol")])


def main():
    os.makedirs(DIR, exist_ok=True); now_ms = int(time.time() * 1000)
    info = http("/fapi/v1/exchangeInfo")["symbols"]
    E = pd.DataFrame([{"symbol": x["symbol"], "status": x["status"], "contractType": x["contractType"], "onboard": x["onboardDate"], "delivery": x["deliveryDate"],
                       "quote": x.get("quoteAsset", "")} for x in info])
    E.to_csv(f"{DIR}/exchange_info.csv", index=False)
    bad = set(E[E.contractType == "TRADIFI_PERPETUAL"].symbol)
    ok = lambda s: s.endswith("USDT") and "_" not in s and s not in bad and s[:-4] not in NOT_CRYPTO
    for f in glob.glob(f"{SRC}/perp-*-4h.pkl"):                               # first run: copy the archive history once
        g = f"{DIR}/{os.path.basename(f)}"
        if not os.path.exists(g) and ok(os.path.basename(f).split("-")[1]): shutil.copy(f, g)
    live = E[(E.status.isin(["TRADING", "SETTLING"])) & (E.contractType == "PERPETUAL") & E.symbol.map(ok)]
    print(len(live), "live USDT perpetuals to update", flush=True); added = new = 0
    try:
        for r in live.itertuples():
            f = f"{DIR}/perp-{r.symbol}-4h.pkl"
            old = pd.read_pickle(f).sort_values("open_date") if os.path.exists(f) else None
            t0 = int(old.timestamp_open.iloc[-1]) + H4 if old is not None else int(r.onboard) // H4 * H4
            try: n = klines(r.symbol, t0, now_ms)
            except urllib.error.HTTPError as e: print(r.symbol, "HTTP", e.code); continue
            if n is None: continue
            out = n if old is None else pd.concat([old[COLS], n]).drop_duplicates("timestamp_open").sort_values("open_date").reset_index(drop=True)
            out.to_pickle(f); added += len(out) - (0 if old is None else len(old)); new += old is None
        added += fill_ended(set(live.symbol), now_ms)
    except Stop as e:
        print("STOP:", e, "- do not restart before checking"); sys.exit(2)
    last = max(pd.read_pickle(f).open_date.max() for f in glob.glob(f"{DIR}/perp-*-4h.pkl"))
    print(f"added {added} bars, {new} new coins, last bar {last}")


if __name__ == "__main__": check() if "--check" in sys.argv else main()
