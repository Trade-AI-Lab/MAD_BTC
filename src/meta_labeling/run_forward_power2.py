"""
Power of two other forward measures (idea 09). Written 2026-12-25, before any computation. Nothing is frozen or changed by this study.

WHY: run_forward_power.py (idea 08) found that the frozen forward tests on raw trade returns cannot confirm a gain of the historical size
(trade sd 26.9 points; P(accept) 0.14 at n = 200 for the historical +1.94 %). The dispersion is dominated by a few very volatile coins.
QUESTION: would a forward test on (M1) volatility-scaled trade returns or (M2) the daily portfolio return reach 80 % power at a realistic gain
within 24 months?

DATA (read only): results/pit_universe_trades.csv (2 502 trades, point-in-time top 50, 2020-02 to 2026-11) and the 4h bars of data/perp_pit
through run_pit_universe.py (imported, unchanged).

MEASURES (fixed now):
 M1 scaled trade return: x = ret / (s * sqrt(24)), s = std of the 100 one-bar log returns ending at bar i_in - 1 (the sigma of the frozen zb signal,
    known at entry). Test form, as the frozen rule: ACCEPT if mean(x) > 0 AND week-block bootstrap (500 draws) 5th percentile of mean(x) > 0.
 M2 portfolio return: daily sum of the 4h returns of the equal-weight portfolio of run_pit_universe.portfolio (same code, cash 0 when flat).
    ACCEPT if mean daily return > 0 AND week-block bootstrap (500 draws) 5th percentile > 0.
    Known before the run (pit_universe.json): portfolio Sharpe 0.90 over 2020-2026 and 0.38 since 2022. Estimate by the normal formula: 80 % power at
    Sharpe 0.38 needs about ((1.645 + 0.84) / 0.38)^2 = 43 years. M2 is kept for completeness; its outcome is expected to be negative.

SIMULATION (same method as run_forward_power.py): centre the values, add an effect, draw whole calendar weeks with replacement until the size is
 reached (last week cut), apply the ACCEPT form. 1 000 samples per size. Adding an effect shifts every mean by the same amount, so one set of samples per
 size gives all effects (common random numbers). Seed 20261225. The random-entry condition is not simulated: powers are upper bounds.
 M1 sizes: n from 50 to 3 000 by 50. M2 sizes: T from 3 to 120 months by 3 (a month = 30.44 days of daily values).
 M2 effect: a shift of the mean daily return equal to S x sd(daily) / sqrt(365), S = annual Sharpe.

REFERENCE EFFECTS (computed by the script from the same data, fixed now): for M1, mean(x) on all trades and on trades since 2022-01-01;
 for M2, Sharpe of the daily portfolio over all days and since 2022-01-01. The DECISION uses the 2022+ value (the more recent and lower one).

PRE-REGISTERED OUTPUTS AND DECISIONS:
 Q1 (report): P(accept) by size at effect 0, at the all-period reference and at the 2022+ reference; n80 / T80 = smallest size with P(accept) >= 0.8 at
    each reference; months needed for M1 at the measured rate (trades per month of the 2 502 trades); for comparison the raw measure of idea 08.
 Q2 (validity): a measure is usable only if P(accept | effect 0) <= 0.10 at its n80 / T80.
 Q3 (freeze decision): a measure qualifies if it is usable and reaches 80 % power at its 2022+ reference within 24 months of forward data.
    If one or both qualify, ONE new forward test is frozen, on the measure with the shorter time (M1 if equal), in a separate new file written and
    committed after this study (frozen_pit_scaled.py for M1, frozen_pit_portfolio.py for M2), with its forward period starting at its own freeze time,
    the same rule and universe as frozen_pit.py, the same 5 % one-sided level, and reported as the 7th forward test of the project.
    If none qualifies, no test is frozen, and the project's next step is the closing decision (watch only, the rule is not traded; the weekly forward
    timer continues).
 Nothing else is decided from this study.

OUTPUT: results/forward_power2.json.
"""
import json
import numpy as np, pandas as pd
import run_pit_universe as P                                          # imported, unchanged (loads data/perp_pit)
OUT = P.OUT; rng = np.random.default_rng(20261225); S, B = 1000, 500
NS = list(range(50, 3001, 50)); TS = list(range(3, 121, 3)); CUT = "2022-01-01"

t = pd.read_csv(f"{OUT}/pit_universe_trades.csv", parse_dates=["t_in"])
lc = {s: np.log(P.D[s].close.values) for s in t.asset.unique()}
sig = np.array([np.diff(lc[a][i - 101:i]).std(ddof=1) if i >= 101 else np.nan for a, i in zip(t.asset, t.i_in)])
t["x"] = t.ret / (sig * np.sqrt(24)); t = t.dropna(subset=["x"]).reset_index(drop=True)
months = (t.t_in.max() - t.t_in.min()).days / 30.44; rate = len(t) / months

el = P.eligibility(P.TOPN); pr = P.portfolio(t[["asset", "i_in", "i_out"]], el)
day = pr.resample("D").sum(); day = day[day.index >= "2020-02-01"]
sh4 = pr.mean() / pr.std() * np.sqrt(P.BPY); sh4_22 = pr[pr.index >= CUT].mean() / pr[pr.index >= CUT].std() * np.sqrt(P.BPY)
shd = lambda v: float(v.mean() / v.std() * np.sqrt(365))


def weeks_of(v, idx):
    w = pd.DatetimeIndex(idx).to_period("W").values
    return [v[w == k] for k in pd.unique(w)]


def sample(weeks, n):
    out, k = [], 0
    while k < n:
        w = weeks[rng.integers(len(weeks))]
        if k + len(w) > n: w = w[: n - k]
        out.append(w); k += len(w)
    return out


def stats(ws):
    sm = np.array([w.sum() for w in ws]); ct = np.array([len(w) for w in ws])
    idx = rng.integers(len(ws), size=(B, len(ws))); bm = sm[idx].sum(1) / ct[idx].sum(1)
    return sm.sum() / ct.sum(), np.percentile(bm, 5)


def power(v, idx, sizes, effects):
    """v centred; returns {size: {effect name: P(accept)}} with common random numbers"""
    weeks = weeks_of(v - v.mean(), idx); res = {}
    for n in sizes:
        st = np.array([stats(sample(weeks, n)) for _ in range(S)]); m, q = st[:, 0], st[:, 1]
        res[n] = {k: float(((m + e > 0) & (q + e > 0)).mean()) for k, e in effects.items()}
    return res


def first80(pw, key):
    ok = [n for n, d in pw.items() if d[key] >= 0.8]; return ok[0] if ok else None


x = t.x.values; x22 = t.x[t.t_in >= CUT]
ref1 = {"zero": 0.0, "all": float(x.mean()), "since2022": float(x22.mean())}
raw = 100 * t.ret.values; ref0 = {"zero": 0.0, "all": float(raw.mean()), "since2022": float(raw[t.t_in >= CUT].mean())}
sdd = float(day.std()); ref2S = {"zero": 0.0, "all": shd(day), "since2022": shd(day[day.index >= CUT])}
ref2 = {k: S_ * sdd / np.sqrt(365) for k, S_ in ref2S.items()}
print(f"{len(t)} trades, {rate:.1f}/month; x mean {ref1['all']:.4f} sd {x.std():.3f} (t-ratio per trade {ref1['all']/x.std():.3f}); 2022+ {ref1['since2022']:.4f} sd {x22.std():.3f}")
print(f"raw mean {ref0['all']:.2f} 2022+ {ref0['since2022']:.2f} pts; portfolio 4h Sharpe {sh4:.2f} (2022+ {sh4_22:.2f}); daily Sharpe {ref2S['all']:.2f} (2022+ {ref2S['since2022']:.2f})")

pw1 = power(x, t.t_in, NS, ref1); pw0 = power(raw, t.t_in, NS, ref0)
TD = {T: int(round(T * 30.44)) for T in TS}; pw2d = power(day.values, day.index, list(TD.values()), ref2); pw2 = {T: pw2d[TD[T]] for T in TS}

res = {"n_trades": int(len(t)), "rate_per_month": rate, "note": "powers are upper bounds: the random-entry condition is not simulated",
       "M1": {"ref": ref1, "sd": float(x.std()), "sd2022": float(x22.std()), "power": pw1}, "RAW": {"ref": ref0, "power": pw0},
       "M2": {"ref_sharpe_daily": ref2S, "ref_shift": ref2, "sharpe_4h": sh4, "sharpe_4h_2022": sh4_22, "days": int(len(day)), "power": pw2}}
for name, pw, conv in (("M1", pw1, lambda n: n / rate), ("RAW", pw0, lambda n: n / rate), ("M2", pw2, lambda T: T)):
    for key in ("all", "since2022"):
        n80 = first80(pw, key); res[name][f"n80_{key}"] = n80; res[name][f"months80_{key}"] = None if n80 is None else float(conv(n80))
        res[name][f"p0_at_n80_{key}"] = None if n80 is None else pw[n80]["zero"]
    n80 = res[name]["n80_since2022"]
    res[name]["Q2_usable"] = n80 is not None and pw[n80]["zero"] <= 0.10
    res[name]["Q3_qualifies"] = bool(res[name]["Q2_usable"] and res[name]["months80_since2022"] <= 24)
    print(name, {k: v for k, v in res[name].items() if k.startswith(("n80", "months80", "p0", "Q"))})
for name, pw, pts in (("M1", pw1, (100, 200, 400, 800, 1500, 3000)), ("RAW", pw0, (100, 200, 400, 800, 1500, 3000)), ("M2", pw2, (6, 12, 24, 48, 120))):
    print(name, pd.DataFrame({n: pw[n] for n in pts}).round(3).to_string())
q = [m for m in ("M1", "M2") if res[m]["Q3_qualifies"]]
res["Q3_decision"] = ("freeze " + min(q, key=lambda m: (res[m]["months80_since2022"], m))) if q else "none qualifies: closing decision (watch only)"
print("Q3:", res["Q3_decision"])
json.dump(res, open(f"{OUT}/forward_power2.json", "w"), indent=1, default=float)
