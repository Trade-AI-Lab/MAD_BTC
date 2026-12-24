"""One command for the forward tests: update the data, score the six frozen rules, write one summary line per rule.
  python update_forward.py              all steps
  python update_forward.py --no-fetch   score only (data already updated)
Steps
  1. fetch_pit_live.py: survivorship-free perpetual universe (data/perp_pit_live), about one light request per live USDT perpetual.
  2. data/perp4h (the 50-perp set of the sizing rules): new bars are copied from data/perp_pit_live (same endpoint, same fields; no extra request);
     a coin absent from perp_pit_live but still trading (metal perps) is fetched with the same polite client; delisted coins get nothing.
  3. fetch_klines.py for the 8 spot coins of frozen_breakout.py / frozen_gate.py (8 requests).
  4. frozen_breakout.py, frozen_gate.py, frozen_size.py, frozen_size_vol.py, frozen_size_oi.py, frozen_pit.py (unchanged scripts; each appends to its own history file).
  5. results/forward_summary.csv: date of the run, rule, forward score line, verdict line; plus a 'market' line: BTC return since the first freeze (2026-10-25 20:00)
     and share of the last 30 days with BTC above its 50-day mean, so a long period without trades is explained at once.
Any HTTP 403/418/429 stops everything (exit code 2): do not restart before checking."""
import os, sys, glob, subprocess, datetime, re
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = HERE[: HERE.find("MAD_BTC") + len("MAD_BTC")]
PY = sys.executable; OUT = f"{HERE}/results/forward_summary.csv"
RULES = ["frozen_breakout.py", "frozen_gate.py", "frozen_size.py", "frozen_size_vol.py", "frozen_size_oi.py", "frozen_pit.py"]
SPOT8 = ["BTCUSDT", "ETHUSDT", "BNBUSDT", "ADAUSDT", "DOTUSDT", "SOLUSDT", "XRPUSDT", "LINKUSDT"]


def run(args, fetch=False):
    p = subprocess.run([PY, "-W", "ignore"] + args, cwd=HERE, capture_output=True, text=True); print(p.stdout[-3000:], p.stderr[-2000:] if p.returncode else "", flush=True)
    if p.returncode == 2 or "STOP" in p.stdout or (fetch and p.returncode):                 # fetch_klines.py raises on any HTTP error (403/418/429 included)
        print(f"{args[0]} stopped (exit {p.returncode}): nothing more is run; do not restart before checking"); sys.exit(2)
    return p


def sync_perp4h():
    sys.path.insert(0, HERE); import fetch_pit_live as L
    E = pd.read_csv(f"{ROOT}/data/perp_pit_live/exchange_info.csv").set_index("symbol"); import time; now_ms = int(time.time() * 1000)
    for f in sorted(glob.glob(f"{ROOT}/data/perp4h/perp-*-4h.pkl")):
        s = os.path.basename(f).split("-")[1]; old = pd.read_pickle(f).sort_values("open_date"); cols = list(old.columns); last = int(old.timestamp_open.iloc[-1])
        g = f"{ROOT}/data/perp_pit_live/perp-{s}-4h.pkl"
        if os.path.exists(g): new = pd.read_pickle(g)
        elif s in E.index and E.loc[s, "status"] == "TRADING":
            try: new = L.klines(s, last + L.H4, now_ms)
            except L.Stop as e: print("STOP:", e); sys.exit(2)
        else: continue
        if new is None: continue
        new = new[new.timestamp_open > last]
        if len(new): pd.concat([old, new[cols].astype(old.dtypes.to_dict())]).reset_index(drop=True).to_pickle(f); print(s, "+", len(new), "bars")


def market_line():
    d = pd.read_pickle(f"{ROOT}/data/binance-BTCUSDT-4h.pkl").sort_values("open_date").set_index("open_date").close
    since = d[d.index >= "2026-10-25 20:00"]; m = d.rolling(300).mean(); last30 = (d > m)[d.index >= d.index[-1] - pd.Timedelta(days=30)]
    return f"BTC {since.iloc[-1] / since.iloc[0] - 1:+.1%} since 2026-10-25 20:00; above SMA50d on {last30.mean():.0%} of the last 30 days; last bar {d.index[-1]}"


if __name__ == "__main__":
    if "--no-fetch" not in sys.argv:
        run(["fetch_pit_live.py"], True); sync_perp4h(); run(["fetch_klines.py"] + SPOT8, True)
    stamp = datetime.datetime.now().isoformat(timespec="minutes"); rows = [dict(run=stamp, rule="market", score=market_line(), verdict="")]
    for r in RULES:
        p = run([r]); out = p.stdout
        sc = re.search(r"forward score:.*", out); vd = re.search(r"verdict:.*", out)
        rows.append(dict(run=stamp, rule=r, score=sc.group(0) if sc else f"ERROR (exit {p.returncode})", verdict=vd.group(0) if vd else ""))
    pd.DataFrame(rows).to_csv(OUT, mode="a", header=not os.path.exists(OUT), index=False)
    print("\n".join(f"{x['rule']:22s} {x['score'][:150]} | {x['verdict'][:120]}" for x in rows))
