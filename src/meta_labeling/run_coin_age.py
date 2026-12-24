"""
Idea 05, step 1 (DESCRIPTIVE, post hoc): does the age of a coin since its perpetual listing explain the gap between the earlier coin list
(OLD, +3.2 %/trade) and coins never used before (NEW, +0.1 %) on the survivorship-free top-50 universe?
Trades: run_pit_universe.events() unchanged (frozen breakout, top 50 point-in-time, 2020-02 to 2026-11, 0.1 %/side). Nothing is refitted.

WRITTEN BEFORE THE FIRST RUN (this header is committed before any output exists):

AGE: age at entry = entry time minus the first 4h bar of the coin in data/perp_pit (archive of data.binance.vision, which starts 2020-01-01).
  Coins whose first bar is 2020-01-01 00:00 (listed before the archive start; Binance perpetuals began in 2019-09) have an age known only within
  [a, a + 4 months]. Their trade is put in a bucket only if a and a + 4 months fall in the same bucket; otherwise it is left out (count reported).
BUCKETS (fixed now): < 6, 6-12, 12-24, >= 24 months (month = 30.44 days).

REPORTED (no verdict, labelled post hoc): per bucket: trades, coins, mean net per trade, week-block bootstrap 90 % interval (2000 draws);
  the same split by OLD / NEW; mean of trades with age >= 12 months minus age < 12 months, with its week-block 90 % interval, on ALL and on NEW.

TRIGGER FOR STEP 2 (fixed now, threshold 12 months fixed now): step 2 is run only if ALL three hold:
  T1 the four bucket means on ALL are non-decreasing with age;
  T2 on ALL, mean(age >= 12) - mean(age < 12) has a week-block bootstrap 5th percentile > 0;
  T3 on NEW coins only, mean(age >= 12) - mean(age < 12) > 0 (OLD mixes age with selection by hand, so the effect must exist without it).
STEP 2 (only if triggered, separate file frozen_pit_age.py): freeze the rule "top-50 point-in-time breakout, excluding coins listed less than 12 months
  before the entry bar" and score it in the forward test only, against the unfiltered frozen_pit rule. No verdict from 2020-2026 trades.
If the trigger fails, idea 05 is closed with this description; no other threshold or bucket is tried.
"""
import sys, json
sys.argv = sys.argv[:1]
from core import *
import run_pit_universe as P

OUT = f"{ROOT}/src/meta_labeling/results"; MONTH = pd.Timedelta(days=30.44); ARCH0 = pd.Timestamp("2020-01-01")
EDGES = [0, 6, 12, 24, np.inf]; NAMES = ["<6", "6-12", "12-24", ">=24"]


def bucket(m):
    return int(np.searchsorted(EDGES, m, side="right") - 1)


def main():
    ev, el = P.events()
    first = {s: d.open_date.min() for s, d in P.D.items()}
    a = np.array([(t - first[s]) / MONTH for s, t in zip(ev.asset, ev.t_in)])
    cens = np.array([first[s] == ARCH0 for s in ev.asset])
    b_lo = np.array([bucket(x) for x in a]); b_hi = np.array([bucket(x + 4) for x in a])
    keep = ~cens | (b_lo == b_hi)
    ev = ev.assign(age=a, b=b_lo, cens=cens)[keep].reset_index(drop=True)
    out = {"n_all": int(len(keep)), "n_left_out_censored": int((~keep).sum()), "n": int(len(ev)), "buckets": {}, "by_group": {}}
    for i, nm in enumerate(NAMES):
        e = ev[ev.b == i]
        out["buckets"][nm] = {"n": int(len(e)), "coins": int(e.asset.nunique()), "mean": float(e.ret.mean()) if len(e) else None,
                              "ci": [float(x) for x in P.boot_mean(e)[[0, 2]]] if len(e) > 20 else None}
        for g, sub in (("OLD", e[~e.new]), ("NEW", e[e.new])):
            out["by_group"].setdefault(g, {})[nm] = {"n": int(len(sub)), "mean": float(sub.ret.mean()) if len(sub) else None}
    for g, e in (("ALL", ev), ("NEW", ev[ev.new])):
        hi, lo = e[e.age >= 12], e[e.age < 12]; d = P.boot_diff(hi, lo)[0]
        out[f"diff12_{g}"] = {"n_hi": int(len(hi)), "n_lo": int(len(lo)), "mean_hi": float(hi.ret.mean()), "mean_lo": float(lo.ret.mean()),
                              "diff": float(hi.ret.mean() - lo.ret.mean()), "d5": float(d[0]), "d95": float(d[2])}
    m = [out["buckets"][nm]["mean"] for nm in NAMES]
    T1 = all(m[i] is not None and m[i + 1] is not None and m[i + 1] >= m[i] for i in range(3))
    T2 = out["diff12_ALL"]["d5"] > 0; T3 = out["diff12_NEW"]["diff"] > 0
    out.update(T1=bool(T1), T2=bool(T2), T3=bool(T3), step2=bool(T1 and T2 and T3))
    out["age_old_vs_new_median_months"] = {"OLD": float(ev[~ev.new].age.median()), "NEW": float(ev[ev.new].age.median())}
    json.dump(out, open(f"{OUT}/coin_age.json", "w"), indent=1)
    print(f"trades {out['n']} (left out censored {out['n_left_out_censored']})")
    for nm in NAMES:
        r = out["buckets"][nm]; o, n_ = out["by_group"]["OLD"][nm], out["by_group"]["NEW"][nm]
        f = lambda x: "  -  " if x is None else f"{100*x:+.2f}%"
        print(f"{nm:>6}: n {r['n']:4d} coins {r['coins']:3d} mean {f(r['mean'])} ci {r['ci'] and [round(100*x,2) for x in r['ci']]} | OLD n {o['n']} {f(o['mean'])} | NEW n {n_['n']} {f(n_['mean'])}")
    for g in ("ALL", "NEW"):
        r = out[f"diff12_{g}"]; print(f"{g}: >=12 {100*r['mean_hi']:+.2f}% (n {r['n_hi']}) vs <12 {100*r['mean_lo']:+.2f}% (n {r['n_lo']}): diff {100*r['diff']:+.2f} [{100*r['d5']:+.2f}, {100*r['d95']:+.2f}]")
    print("median age OLD/NEW (months):", out["age_old_vs_new_median_months"], "| T1", T1, "T2", T2, "T3", T3, "-> step 2" if out["step2"] else "-> idea 05 closed")


if __name__ == "__main__":
    main()
