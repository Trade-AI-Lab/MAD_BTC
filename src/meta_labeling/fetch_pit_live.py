"""Live copy of the survivorship-free perpetual universe, for the forward test of frozen_pit.py.
data/perp_pit_live/perp-<SYM>-4h.pkl = the monthly-archive history of data/perp_pit (fetch_universe.py, to 2026-11-30, never modified here)
followed by the complete 4h bars of the public USDT-perpetual klines endpoint (same fields: open, high, low, close, volume, quote volume).
  python fetch_pit_live.py            1 exchangeInfo request, then for each USDT perpetual that is TRADING or SETTLING: one klines request per 499 missing bars.
                                      Coins absent from exchangeInfo (delisted) keep their file and get no request. New listings start at their onboard date.
  python fetch_pit_live.py --check    re-downloads the last 5 archive bars of BTCUSDT, ETHUSDT, SOLUSDT and compares them with data/perp_pit (no file written).
Politeness: one connection, 0.25 s pause, limit 499 (weight 2), pause 60 s if the used weight passes 1200 per minute, stop at once on HTTP 403/418/429."""
import os, sys, time, glob, json, shutil, urllib.request, urllib.error, urllib.parse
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
    except Stop as e:
        print("STOP:", e, "- do not restart before checking"); sys.exit(2)
    last = max(pd.read_pickle(f).open_date.max() for f in glob.glob(f"{DIR}/perp-*-4h.pkl"))
    print(f"added {added} bars, {new} new coins, last bar {last}")


if __name__ == "__main__": check() if "--check" in sys.argv else main()
