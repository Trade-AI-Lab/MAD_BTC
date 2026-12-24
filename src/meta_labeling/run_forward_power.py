"""
Power of the frozen forward tests (idea 08). Written 2026-12-25, before any computation. Nothing is frozen or changed: the verdict rules of
frozen_breakout.py (n >= 100) and frozen_pit.py (n >= 200) stay as they are; this study only says what those verdicts can and cannot detect.

QUESTION: if the frozen breakout rule has a true mean edge of D points per trade, what is the probability that the forward test ACCEPTS at its
pre-registered size, and what is the smallest D detected with probability 0.8 (MDE80)?

DATA (read only): results/pit_universe_trades.csv, the 2 502 survivorship-free trades of run_pit_universe.py (mean +1.94 %, NEW coins +0.06 %,
point-in-time top 50, 2020-02 to 2026-11). These trades give the dispersion and the week clustering of trade returns; their mean is removed.

METHOD (fixed now):
 - Centre the returns: r0 = ret - mean(ret). An effect D is added: r = r0 + D.
 - One simulated forward sample of size n: draw whole calendar weeks of trades (week of t_in, with replacement) until n trades are reached;
   the last week is cut to give exactly n. This keeps the clustering of trades in the same week, as the real forward trades will have.
 - On each sample apply the bootstrap part of the frozen ACCEPT rule: mean > 0 AND week-block bootstrap (500 draws) 5th percentile of the mean > 0.
   REJECT = mean <= 0. The random-entry condition (p_random < 0.05) needs bars and is NOT simulated: the power found is therefore an UPPER bound.
 - Grid: n in {100, 200, 400, 800}; D in {0, 0.25, 0.5, 1.0, 1.5, 2.0, 3.0} points. 1 000 samples per cell. Seed 20261225.
 - MDE80(n): smallest D of a finer grid (step 0.1 point, 0 to 5) with P(accept) >= 0.8, found by the same simulation (1 000 samples per D).
 - Reference effects (from result files, not chosen): NEW coins +0.06, ALL point-in-time +1.94, earlier coin list (OLD) about +3.2,
   2018-2019 on other exchanges +1.66, Binance spot 2018-2019 +0.50.

PRE-REGISTERED OUTPUTS AND DECISIONS:
 P1 (report): table P(accept) and P(reject) by n and D; MDE80 for n = 100, 200, 400, 800; months needed for each n at the measured rates
    (point-in-time universe about 30 trades a month; 8 coins about 5 a month).
 P2 (check of the criterion): P(accept | D = 0) at n = 200. If > 0.10, the report says the bootstrap part of the rule is too lenient and the
    random-entry condition carries the control of false accepts.
 P3 (what a forward 'inconclusive' or 'reject' means): if P(accept | D = 1.0, n = 200) < 0.8, every report of the frozen_pit verdict at n = 200 must
    state that a non-accept does not exclude an edge of 1 point per trade (the MDE80 is given with it).
 P4 (extension, written before the data): if MDE80(200) > 1.0 point, a separate file frozen_pit_extension.py is written and committed BEFORE the
    frozen_pit forward sample reaches 100 trades. Same rule, same code, a second look at the smallest n of the grid with P(accept | D = 1.0) >= 0.8.
    The n = 200 verdict of frozen_pit.py stays the official first verdict; the extension is reported as a second, separate look. If MDE80(200) <= 1.0,
    no extension is written.
 Nothing else is decided from this study.

OUTPUT: results/forward_power.json.
"""
import json, os
import numpy as np, pandas as pd
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results")
rng = np.random.default_rng(20261225)
NS, DS, S, B = [100, 200, 400, 800], [0, 0.25, 0.5, 1.0, 1.5, 2.0, 3.0], 1000, 500
FINE = np.round(np.arange(0, 5.0001, 0.1), 1)
REF = {"NEW coins": 0.06, "Binance spot 2018-2019": 0.50, "other exchanges 2018-2019": 1.66, "ALL point-in-time": 1.94, "OLD coin list": 3.2}

t = pd.read_csv(f"{OUT}/pit_universe_trades.csv", parse_dates=["t_in"])
r0 = 100 * (t.ret.values - t.ret.values.mean())                     # points, centred
wk = t.t_in.dt.to_period("W").values
weeks = [r0[wk == w] for w in pd.unique(wk)]
months = (t.t_in.max() - t.t_in.min()).days / 30.44; rate_pit = len(t) / months


def sample(n):
    """whole weeks drawn with replacement until n trades; last week cut. returns list of week arrays"""
    out, k = [], 0
    while k < n:
        w = weeks[rng.integers(len(weeks))]
        if k + len(w) > n: w = w[: n - k]
        out.append(w); k += len(w)
    return out


def stats(ws):
    """sample mean and week-block bootstrap 5th pct of the mean (B draws), both at D = 0"""
    sm = np.array([w.sum() for w in ws]); ct = np.array([len(w) for w in ws])
    idx = rng.integers(len(ws), size=(B, len(ws)))
    bm = sm[idx].sum(1) / ct[idx].sum(1)
    return sm.sum() / ct.sum(), np.percentile(bm, 5)


# Adding D to every trade adds D exactly to the sample mean and to every bootstrap mean (ratio sum/count), so one set of
# S samples per n at D = 0 gives P(accept | D) for every D with common random numbers (same draws for all D).
res = {"n_trades_source": int(len(t)), "weeks_source": len(weeks), "sd_trade_pts": float(r0.std()), "rate_pit_per_month": rate_pit,
       "rate_8coins_per_month": 5.0, "note": "power is an upper bound: the random-entry condition is not simulated", "cells": [], "mde80": {}}
for n in NS:
    st = np.array([stats(sample(n)) for _ in range(S)]); m, q = st[:, 0], st[:, 1]
    acc = lambda D: float(((m + D > 0) & (q + D > 0)).mean()); rej = lambda D: float((m + D <= 0).mean())
    for D in DS: res["cells"].append({"n": n, "D": D, "p_accept": acc(D), "p_reject": rej(D)})
    pf = [acc(D) for D in FINE]; ok = [D for D, p in zip(FINE, pf) if p >= 0.8]
    res["mde80"][str(n)] = float(ok[0]) if ok else None
    res.setdefault("ref_power", {})[str(n)] = {k: acc(v) for k, v in REF.items()}
    res.setdefault("se_mean_pts", {})[str(n)] = float(m.std())
    print(f"n={n}: sd of sample mean {m.std():.2f} pt, MDE80 {res['mde80'][str(n)]}, P(acc|0) {acc(0):.3f}, P(acc|1) {acc(1.0):.3f}, "
          f"months pit {n / rate_pit:.1f}, months 8 coins {n / 5:.0f}")
c = {(x["n"], x["D"]): x for x in res["cells"]}
res["P2_too_lenient"] = c[(200, 0)]["p_accept"] > 0.10
res["P3_must_state_mde"] = c[(200, 1.0)]["p_accept"] < 0.8
res["P4_extension"] = (res["mde80"]["200"] is None) or (res["mde80"]["200"] > 1.0)
ext = [n for n in NS if c[(n, 1.0)]["p_accept"] >= 0.8]; res["P4_extension_n"] = ext[0] if ext else None
print(pd.DataFrame(res["cells"]).pivot(index="D", columns="n", values="p_accept").round(3))
print("ref power:", json.dumps(res["ref_power"], indent=0))
print("P2", res["P2_too_lenient"], "P3", res["P3_must_state_mde"], "P4", res["P4_extension"], "P4 n", res["P4_extension_n"])
json.dump(res, open(f"{OUT}/forward_power.json", "w"), indent=1)
