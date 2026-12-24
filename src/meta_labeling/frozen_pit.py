"""
Sixth frozen forward test: the FROZEN breakout rule on the point-in-time top 50 of Binance USDT perpetuals (survivorship-free universe of run_pit_universe.py).
Why: the 8-coin test (frozen_breakout.py) gets about 5 trades a month, so 100 forward trades need about 18-20 months; this universe gave 2 502 trades
over 2020-02 to 2026-11 (about 30 a month), and it is the universe that matters after the survivorship study (verdict 'weakened').
Nothing is fitted: no parameter is chosen here, all come from earlier freezes and from run_pit_universe.py.

RULE (unchanged): run_breakout.breakout_events(k=12, H=24, zb > 2.0 first cross, volume[t-1]/mean50 > 1.5), long, entry at the open, exit at the open H bars later,
0.1 %/side, one position per coin. Funding not charged (study D04: mean drag -0.007 pt per trade, not material).
UNIVERSE (as run_pit_universe.py): at the first bar of each month a coin is eligible if it has >= 174 non-missing 4h bars among the 180 before that bar and ranks in the
top 50 by mean quote volume of those bars. Excluded: TRADIFI_PERPETUAL contracts, stablecoin and metal underlyings. A trade counts if its entry bar is in a month
where its coin is eligible. Data: data/perp_pit_live (fetch_pit_live.py: archive history + public klines), delisted coins included.
DELISTING (written before the freeze): Binance has two cases. (a) The coin stays in exchangeInfo as SETTLING: the archive and the endpoint go on with flat, zero-volume
bars at the last traded price, so a trade open at the delisting exits at that price, as in the study. (b) The coin leaves exchangeInfo: its bars stop
(fetch_pit_live.py takes its last days from the daily archive). A coin has ended if it is not TRADING in the latest exchangeInfo and its last bar is more than 2 days
before the last bar of the universe; its trade still open at the end is scored at the last close (close[-1] / open[entry] with the two fees), so a delisting cannot
hide a loss. A TRADING coin whose download failed is not ended: its open trade stays pending. Open trades of coins still trading are pending, not scored.
Refrozen 2026-12-24 (same freeze_ts 16:00 UTC, 0 forward trades, no forward bar seen): first freeze marked a coin as ended from stale data only, and the fetch lost
the last days of coins that leave exchangeInfo between two runs.
SCORING: entries at or after freeze_ts only.
  mean_net, win rate, coins; week-block bootstrap (2 000 draws) 5th percentile of the mean;
  p_random: same number of random entries per coin, drawn among that coin's bars of the same window in eligible months whose exit exists (1 000 draws);
  p = share of random means >= the observed mean. Random entries from the same window compare timing, not the market direction.
  Reported, not criteria: BTC > SMA(300 bars) gate kept / vetoed means; trades of ended coins; pending trades.
PRE-REGISTERED VERDICT: at n >= 200 forward trades, ACCEPT if mean_net > 0 AND bootstrap 5th pct > 0 AND p_random < 0.05; REJECT if mean_net <= 0; otherwise inconclusive.
Below 200: inconclusive, keep collecting.
`python frozen_pit.py --freeze`   writes results/frozen_pit.json once (rule, code hashes, baselines, eligible coins of the freeze month).
`python frozen_pit.py`            scores forward entries, appends to results/frozen_pit_history.csv, prints the verdict. Update data first: python fetch_pit_live.py
"""
import sys, os, glob, json, hashlib, subprocess, datetime
from core import *
import core
from run_breakout import breakout_events, ZB, VOLSPIKE
D0 = f"{ROOT}/src/meta_labeling"; LIVE = f"{ROOT}/data/perp_pit_live"
J = f"{D0}/results/frozen_pit.json"; H_CSV = f"{D0}/results/frozen_pit_history.csv"
K, H, TOPN, NB, MISS, MIN_TRADES, ENDED_DAYS = 12, 24, 50, 180, 6, 200, 2
rng = np.random.default_rng(20261224)
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()[:16]
CODE = {f: sha(f"{D0}/{f}") for f in ("run_breakout.py", "core.py", "run_meta.py", "fetch_pit_live.py", "frozen_pit.py")}

E = pd.concat([pd.read_csv(f"{ROOT}/data/perp_pit/exchange_info.csv"), pd.read_csv(f"{LIVE}/exchange_info.csv")])
bad = set(E[E.contractType == "TRADIFI_PERPETUAL"].symbol) | {x + "USDT" for x in "XAU XAG PAXG XPT XPD USDC BUSD TUSD FDUSD USDP EUR GBP".split()}
DATA = {}
for f in sorted(glob.glob(f"{LIVE}/perp-*-4h.pkl")):
    s = os.path.basename(f).split("-")[1]
    if s in bad: continue
    d = pd.read_pickle(f).sort_values("open_date").drop_duplicates("timestamp_open").reset_index(drop=True); DATA[s] = d; core._dfs["P_" + s] = d
END = max(d.open_date.max() for d in DATA.values())
TRADING = set(pd.read_csv(f"{LIVE}/exchange_info.csv").query("status == 'TRADING'").symbol)
ENDED = {s for s, d in DATA.items() if s not in TRADING and d.open_date.max() < END - pd.Timedelta(days=ENDED_DAYS)}
MONTHS = pd.period_range("2020-02", END.to_period("M"), freq="M")


def eligibility():
    q = pd.DataFrame({s: d.set_index("open_date").qvol for s, d in DATA.items()}).sort_index(); rows = {}
    for m in MONTHS:
        hist = q[q.index < m.start_time].tail(NB); ok = hist.notna().sum() >= NB - MISS
        rows[m] = hist.mean().where(ok).rank(ascending=False) <= TOPN
    return pd.DataFrame(rows).T.fillna(False)


def ended_open_trade(s):
    """trade still open on a coin that has ended: same signal as breakout_events, scored at the last close"""
    d = DATA[s]; c = np.log(d["close"].values); n = len(d)
    sig = pd.Series(np.diff(c, prepend=np.nan)).rolling(100).std().values
    zb = np.full(n, np.nan); zb[K:] = (c[K:] - c[:-K]) / (sig[K:] * np.sqrt(K))
    vr = (d["volume"] / d["volume"].rolling(50).mean()).values
    z1 = np.r_[np.nan, zb[:-1]]; z2 = np.r_[np.nan, np.nan, zb[:-2]]; v1 = np.r_[np.nan, vr[:-1]]
    bars = np.flatnonzero((z1 > ZB) & ~(z2 > ZB) & (v1 > VOLSPIKE)); o = d["open"].values; busy = -1
    for t in bars:
        if t <= busy: continue
        if t + H >= n: return dict(i_in=t, i_out=n - 1, ret=(d["close"].values[-1] / o[t]) * (1 - FEE) ** 2 - 1)
        busy = t + H
    return None


def all_trades(el):
    parts, pending = [], 0
    for s, d in DATA.items():
        ev = breakout_events("P_" + s, K, H, True).reset_index(drop=True); ev["ended_open"] = False
        if s in ENDED:
            x = ended_open_trade(s)
            if x is not None: ev = pd.concat([ev, pd.DataFrame([{**x, "ended_open": True}])], ignore_index=True)
        if not len(ev): continue
        t = pd.DatetimeIndex(d.open_date.values[ev.i_in.values.astype(int)])
        ev["asset"] = s; ev["t_in"] = t
        ev["ok"] = [bool(el.loc[p, s]) if p in el.index else False for p in t.to_period("M")]; parts.append(ev[ev.ok])
    return pd.concat(parts).sort_values("t_in").reset_index(drop=True)


def gate(ev):
    c = DATA["BTCUSDT"].set_index("open_date").close; m = c.rolling(300).mean(); g = (c > m).where(m.notna()).astype(float).shift(1)
    return g.reindex(pd.DatetimeIndex(ev.t_in), method="ffill").values


def random_p(ev, el, since, until, draws=1000):
    pools, counts = [], []
    for s, e in ev.groupby("asset"):
        d = DATA[s]; o = d["open"].values; n = len(d); t = pd.DatetimeIndex(d.open_date)
        idx = np.arange(120, n - H); tt = t[idx]; keep = (tt >= since) & ((tt < until) if until is not None else True)
        keep &= np.array([bool(el.loc[p, s]) if p in el.index else False for p in tt.to_period("M")])
        r = (o[idx[keep] + H] / o[idx[keep]]) * (1 - FEE) ** 2 - 1
        if len(r): pools.append(r); counts.append(len(e))
    if not pools: return np.nan
    sims = np.array([np.concatenate([rng.choice(p, c, replace=len(p) < c) for p, c in zip(pools, counts)]).mean() for _ in range(draws)])
    return float((sims >= ev.ret.mean()).mean())


def score(ev, el, since, until=None):
    m = ev.t_in >= since
    if until is not None: m &= ev.t_in < until
    e = ev[m]; out = dict(n=len(e), mean_net=e.ret.mean() if len(e) else np.nan, win=(e.ret > 0).mean() if len(e) else np.nan,
                          coins=int(e.asset.nunique()), ended_open=int(e.ended_open.sum()))
    if len(e) >= 10:
        g = e.assign(wk=e.t_in.dt.to_period("W")).groupby("wk").ret.agg(["sum", "count"]); idx = np.arange(len(g))
        out["boot5"] = float(np.percentile([g["sum"].values[s].sum() / g["count"].values[s].sum() for s in (rng.choice(idx, len(idx)) for _ in range(2000))], 5))
        out["p_random"] = random_p(e, el, since, until)
    gk = gate(e); k, v = e[gk == 1], e[gk == 0]
    out.update(n_kept=len(k), mean_kept=k.ret.mean() if len(k) else np.nan, mean_vetoed=v.ret.mean() if len(v) else np.nan)
    return out


def pending(since, el):
    """open trades on coins still trading, entry at or after since, coin eligible in the entry month: information only, not scored yet"""
    n = 0
    for s, d in DATA.items():
        if s in ENDED: continue
        ev = breakout_events("P_" + s, K, H, True); last_exit = d.open_date.values[ev.i_out.values].max() if len(ev) else None
        c = np.log(d["close"].values); nn = len(d); sig = pd.Series(np.diff(c, prepend=np.nan)).rolling(100).std().values
        zb = np.full(nn, np.nan); zb[K:] = (c[K:] - c[:-K]) / (sig[K:] * np.sqrt(K)); vr = (d["volume"] / d["volume"].rolling(50).mean()).values
        z1 = np.r_[np.nan, zb[:-1]]; z2 = np.r_[np.nan, np.nan, zb[:-2]]; v1 = np.r_[np.nan, vr[:-1]]
        bars = np.flatnonzero((z1 > ZB) & ~(z2 > ZB) & (v1 > VOLSPIKE))
        busy = ev.i_out.max() if len(ev) else -1
        ok = lambda t: (d.open_date.iloc[t].to_period("M") in el.index) and bool(el.loc[d.open_date.iloc[t].to_period("M"), s])
        n += int(any((t > busy) and (t + H >= nn) and d.open_date.iloc[t] >= since and ok(t) for t in bars))
    return n


def fmt(sc):
    return {k: (round(v, 4) if isinstance(v, float) else v) for k, v in sc.items()}


if __name__ == "__main__":
    el = eligibility(); ev = all_trades(el)
    print(f"{len(DATA)} coins in data/perp_pit_live, {len(ENDED)} ended, last bar {END}; {len(ev)} eligible trades since 2020-02 ({int(ev.ended_open.sum())} on ended coins scored at last close)")
    if "--freeze" in sys.argv:
        assert not os.path.exists(J), "already frozen; delete deliberately to refreeze"
        fz = pd.Timestamp(END) + pd.Timedelta(hours=4)
        cur = el.loc[fz.to_period("M")] if fz.to_period("M") in el.index else el.iloc[-1]
        spec = dict(rule=dict(k=K, H=H, zb=ZB, vol_spike=VOLSPIKE, vol_window=50, sigma_window=100, fee_per_side=FEE, side="long", overlap="none per coin", funding="not charged"),
                    universe=dict(topn=TOPN, window_bars=NB, max_missing=MISS, rank="mean quote volume", rebalance="first bar of each month",
                                  excluded="TRADIFI_PERPETUAL, stablecoin and metal underlyings", data="data/perp_pit_live (fetch_pit_live.py)",
                                  delisting=f"coin ended if not TRADING in the latest exchangeInfo and last bar < universe last bar - {ENDED_DAYS} days; its open trade is scored at the last close; SETTLING coins keep flat bars at the last traded price"),
                    scoring=dict(window="entries at or after freeze_ts", bootstrap="week blocks, 2000 draws, 5th percentile",
                                 p_random="same count of random entries per coin, same window, eligible months, 1000 draws"),
                    freeze_ts=str(fz), frozen_at=datetime.datetime.now().isoformat(timespec="seconds"),
                    git_commit=subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=ROOT).stdout.strip(), code_sha=CODE,
                    baselines={"pit_study_2020-02_to_2026-11": score(ev, el, pd.Timestamp("2020-02-01"), pd.Timestamp("2026-12-01")),
                               "since_2022": score(ev, el, pd.Timestamp("2022-01-01"), pd.Timestamp("2026-12-01")),
                               "seen_2026-12-01_to_freeze": score(ev, el, pd.Timestamp("2026-12-01"), fz)},
                    eligible_at_freeze=sorted(cur.index[cur]),
                    preregistered_verdict={"min_forward_trades": MIN_TRADES, "accept_if": "mean_net > 0 AND week-block bootstrap 5th pct > 0 AND p_random < 0.05",
                                           "reject_if": f"n >= {MIN_TRADES} AND mean_net <= 0", "otherwise": "inconclusive, keep collecting"})
        json.dump(spec, open(J, "w"), indent=1, default=float)
        print("FROZEN at", fz); print(json.dumps({k: fmt(v) for k, v in spec["baselines"].items()}, indent=1, default=float)); sys.exit()
    fr = json.load(open(J)); fz = pd.Timestamp(fr["freeze_ts"])
    if fr["code_sha"] != CODE:
        print("WARNING: code changed since freeze:", {k: (fr["code_sha"].get(k), CODE[k]) for k in CODE if fr["code_sha"].get(k) != CODE[k]})
    sc = score(ev, el, fz); sc.update(pending=pending(fz, el), asof=str(END), freeze=str(fz))
    print("forward score:", fmt(sc))
    pd.DataFrame([sc]).to_csv(H_CSV, mode="a", header=not os.path.exists(H_CSV), index=False)
    if sc["n"] < MIN_TRADES:
        b = fr["baselines"]["pit_study_2020-02_to_2026-11"]
        print(f"verdict: inconclusive ({sc['n']}/{MIN_TRADES} forward trades). Baseline 2020-02 to 2026-11: n={b['n']}, mean {b['mean_net']:.4f}, boot5 {b['boot5']:.4f}.")
    else:
        ok = sc["mean_net"] > 0 and sc.get("boot5", -1) > 0 and sc.get("p_random", 1) < 0.05
        print("verdict:", "ACCEPT (evidence holds)" if ok else ("REJECT" if sc["mean_net"] <= 0 else "inconclusive"))
