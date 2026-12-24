"""Old 4h bars (2016-07-01 to 2019-08-31) of USD pairs on Bitfinex, Coinbase and Bitstamp, for idea 03 (pre-registration in run_old_venues.py).
  python -u fetch_old_venues.py download    raw JSON per series -> data/old_venues/raw/<venue>-<SYM>.json (resumable, a file on disk is never asked again)
  python -u fetch_old_venues.py build       raw -> data/old_venues/<venue>-<COIN>-4h.pkl (open_date, open, high, low, close, volume, qvol)

Pair lists (survivorship): Coinbase /products lists delisted products too; every USD product is probed once on 2019-08-20..31 and fetched in full
only if it has bars then or (probe 2) on 2018-06. Bitfinex lists only its current pairs but still serves candles of removed pairs: the candidates
are the current USD pairs plus the list BFX_OLD below (tickers used by Bitfinex in 2017-2019, written from memory before any download; a ticker
that returns no candle is simply absent). Bitstamp: /trading-pairs-info (USD pairs).
Units: volume is in the base coin on the three venues, quote volume = volume x close. Bitfinex row = [mts, open, close, high, low, volume];
Coinbase row = [time s, low, high, open, close, volume], newest first, 1h candles aggregated to 4h bars aligned at 00:00 UTC; Bitstamp 4h directly.
Politeness: one thread per venue (3 in total), pauses 3.0 s Bitfinex (its candle limit is about 30 per minute), 0.35 s Coinbase, 0.5 s Bitstamp;
any HTTP 403/418/429 stops every venue at once (file data/old_venues/STOPPED written; delete it by hand to retry).
Downloaded content is untrusted data: parsed as JSON numbers only, never executed."""
import os, sys, json, time, threading, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd
ROOT = os.path.abspath(__file__)[: os.path.abspath(__file__).find("MAD_BTC") + len("MAD_BTC")]
D = f"{ROOT}/data/old_venues"; RAW = f"{D}/raw"; STOPF = f"{D}/STOPPED"
T_START, T_END = pd.Timestamp("2016-07-01"), pd.Timestamp("2019-09-01")
STOP = threading.Event(); UA = {"User-Agent": "research-client"}
NOT_CRYPTO = {"UST", "UDC", "TSD", "PAX", "DAI", "GSD", "USDC", "GUSD", "XAUT", "EUT", "EUR", "GBP", "JPY", "PAXG", "BUSD", "USDT", "USD", "EURC", "MUSD", "CBETH", "WBT", "XCH", "USDS"}
# Bitfinex code -> common coin name (only where it differs and matters for counting a coin once across venues)
BFX_MAP = {"DSH": "DASH", "IOT": "IOTA", "QTM": "QTUM", "BAB": "BCH", "BCHABC": "BCH", "BCHN": "BCH", "MNA": "MANA", "YYW": "YOYOW", "DAT": "DATA",
           "QSH": "QASH", "SNG": "SNGLS", "AIO": "AION", "IOS": "IOST", "SPK": "SPANK", "ALG": "ALGO", "ATO": "ATOM", "STJ": "STORJ", "MIT": "MITH",
           "AID": "AIDOC", "SEN": "SENT", "ORS": "ORS", "POY": "POLY", "MAN": "MAN", "WTC": "WTC", "CSX": "CS", "DTH": "DTH", "GNT": "GNT", "DGB": "DGB"}
BFX_OLD = """BTC LTC ETH ETC RRT ZEC XMR DSH BCC BCU XRP IOT EOS SAN OMG BCH BAB NEO ETP QTM AVT EDO BTG DAT QSH YYW GNT SNT BAT MNA FUN ZRX TNB SPK TRX
RCN RLC AID SNG REP ELF IOS AIO REQ RDN LRC WAX DAI AGI BFT MTN ODE ANT DTH MIT STJ XLM XVG BCI MKR KNC POA EVT LYM UTK VEE DAD ORS AUC POY FSN CBT
ZCN SEN NCA CND CTX PAI SEE ESS ATM HOT DTA IQX WPR ZIL BNT ABS XRA MAN BBN NIO DGX VET UTN TKN GOT XTZ CNN BOX MGO RTE YGG MLN WTC CSX OMN INT DRN
PNK DGB BSV WLO VLD ENJ ONL RBT RIF PAS VSY BTT LEO ALG ATO CLO GNO OKB AMP XCH""".split()


def http(url):
    if STOP.is_set() or os.path.exists(STOPF): STOP.set(); raise RuntimeError("stopped")
    for attempt in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r: return json.loads(r.read().decode())
        except urllib.error.HTTPError as e:
            if e.code in (403, 418, 429):
                STOP.set(); open(STOPF, "w").write(f"{time.ctime()} HTTP {e.code} on {url}\n"); print(f"STOP: HTTP {e.code} on {url}", flush=True); raise RuntimeError("stopped")
            if e.code in (400, 404): return None
            time.sleep(10 * (attempt + 1))
        except (urllib.error.URLError, TimeoutError):
            time.sleep(10 * (attempt + 1))
    return None


def ms(t): return int(pd.Timestamp(t).timestamp() * 1000)


def save(venue, sym, rows):
    json.dump(rows, open(f"{RAW}/{venue}-{sym}.json", "w"))


def done(venue, sym): return os.path.exists(f"{RAW}/{venue}-{sym}.json")


def bitfinex():
    cur = http("https://api-pub.bitfinex.com/v2/conf/pub:list:pair:exchange") or [[]]; time.sleep(3.0)
    cands = sorted({p[:-3].rstrip(":") for p in cur[0] if p.endswith("USD") and not p.startswith("TEST")} | set(BFX_OLD))
    n = 0
    for c in cands:
        if c in NOT_CRYPTO or done("bitfinex", c): continue
        sym = f"t{c}USD" if len(c) == 3 else f"t{c}:USD"
        rows = http(f"https://api-pub.bitfinex.com/v2/candles/trade:4h:{sym}/hist?start={ms(T_START)}&end={ms(T_END) - 1}&limit=10000&sort=1"); time.sleep(3.0)
        if rows is None: continue
        save("bitfinex", c, rows); n += 1 if rows else 0
    print(f"bitfinex: {len(cands)} candidates, {n} with bars in this run", flush=True)


def coinbase():
    prods = http("https://api.exchange.coinbase.com/products") or []; time.sleep(0.35)
    ids = sorted(p["id"] for p in prods if p.get("quote_currency") == "USD" and p.get("base_currency") not in NOT_CRYPTO)
    kept = 0
    for pid in ids:
        base = pid.split("-")[0]
        if done("coinbase", base): continue
        has = False
        for a, b in (("2019-08-20", "2019-08-31T12:00"), ("2018-06-01", "2018-06-13T12:00")):
            r = http(f"https://api.exchange.coinbase.com/products/{pid}/candles?granularity=3600&start={a}T00:00:00Z&end={b}:00Z"); time.sleep(0.35)
            if r: has = True; break
        if not has: continue
        rows, t = [], T_START
        while t < T_END and not STOP.is_set():
            u = min(t + pd.Timedelta(hours=299), T_END - pd.Timedelta(hours=1))
            r = http(f"https://api.exchange.coinbase.com/products/{pid}/candles?granularity=3600&start={t.isoformat()}Z&end={u.isoformat()}Z"); time.sleep(0.35)
            rows += r or []; t = u + pd.Timedelta(hours=1)
        if STOP.is_set(): return
        save("coinbase", base, rows); kept += 1
    print(f"coinbase: {len(ids)} USD products probed, {kept} fetched in this run", flush=True)


def bitstamp():
    info = http("https://www.bitstamp.net/api/v2/trading-pairs-info/") or []; time.sleep(0.5)
    pairs = sorted(p["url_symbol"] for p in info if p.get("url_symbol", "").endswith("usd"))
    for p in pairs:
        base = p[:-3].upper()
        if base in NOT_CRYPTO or done("bitstamp", base): continue
        rows, t = [], int(T_START.timestamp())
        while t < int(T_END.timestamp()) and not STOP.is_set():
            r = http(f"https://www.bitstamp.net/api/v2/ohlc/{p}/?step=14400&limit=1000&start={t}"); time.sleep(0.5)
            o = (r or {}).get("data", {}).get("ohlc", [])
            if not o: t += 1000 * 14400; continue
            rows += [x for x in o if int(x["timestamp"]) < int(T_END.timestamp())]; t = int(o[-1]["timestamp"]) + 14400
        if STOP.is_set(): return
        save("bitstamp", base, rows)
    print(f"bitstamp: {len(pairs)} USD pairs", flush=True)


def build():
    out = {}
    for f in sorted(os.listdir(RAW)):
        venue, sym = f[:-5].split("-", 1); rows = json.load(open(f"{RAW}/{f}"))
        if not rows: continue
        if venue == "bitfinex":
            a = np.array(rows, float); d = pd.DataFrame({"open_date": pd.to_datetime(a[:, 0], unit="ms"), "open": a[:, 1], "close": a[:, 2], "high": a[:, 3], "low": a[:, 4], "volume": a[:, 5]})
            coin = BFX_MAP.get(sym, sym)
        elif venue == "coinbase":
            a = np.array(rows, float); h = pd.DataFrame({"t": pd.to_datetime(a[:, 0], unit="s"), "low": a[:, 1], "high": a[:, 2], "open": a[:, 3], "close": a[:, 4], "volume": a[:, 5]})
            h = h.drop_duplicates("t").sort_values("t"); g = h.groupby(h.t.dt.floor("4h"))
            d = pd.DataFrame({"open": g.open.first(), "high": g.high.max(), "low": g.low.min(), "close": g.close.last(), "volume": g.volume.sum()}).rename_axis("open_date").reset_index(); coin = sym
        else:
            d = pd.DataFrame({"open_date": pd.to_datetime([int(x["timestamp"]) for x in rows], unit="s"), **{k: [float(x[k]) for x in rows] for k in ("open", "high", "low", "close", "volume")}}); coin = sym
        d = d.drop_duplicates("open_date").sort_values("open_date"); d = d[(d.open_date >= T_START) & (d.open_date < T_END) & (d.volume > 0)].reset_index(drop=True)
        if len(d) < 300: continue
        d["qvol"] = d.volume * d.close; key = f"{venue}-{coin}"
        if key in out: d = pd.concat([out[key], d]).drop_duplicates("open_date").sort_values("open_date").reset_index(drop=True)   # e.g. BCH then BAB on Bitfinex
        out[key] = d
    for key, d in out.items(): d.to_pickle(f"{D}/{key}-4h.pkl")
    print(f"built {len(out)} series:", ", ".join(f"{k} {len(d)}" for k, d in sorted(out.items())))


if __name__ == "__main__":
    os.makedirs(RAW, exist_ok=True)
    if sys.argv[1:] == ["download"]:
        if os.path.exists(STOPF): sys.exit(f"stopped earlier: {open(STOPF).read()}")
        with ThreadPoolExecutor(3) as ex:
            fs = [ex.submit(f) for f in (bitfinex, coinbase, bitstamp)]
            for f in fs:
                try: f.result()
                except RuntimeError as e: print("venue ended:", e, flush=True)
    elif sys.argv[1:] == ["build"]: build()
    else: sys.exit(__doc__)
