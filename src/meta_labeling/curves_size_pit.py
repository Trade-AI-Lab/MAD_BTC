"""
Curves for the reports (idea 10, after the pre-registered run of run_size_pit.py; descriptive, no new test): 4h portfolio returns of the
point-in-time breakout with equal weights, rule 1 and rule 2 weights (results/size_pit_trades.csv), all coins and NEW coins only, each trade's
bar returns scaled by its weight and averaged over the coins eligible that month (run_size_pit.portfolio_w, the same series as its Sharpe).
Usage: python curves_size_pit.py  -> results/size_pit_curves.csv (columns ALL_eq, ALL_w1, ALL_w2, NEW_eq, NEW_w1, NEW_w2)
"""
import numpy as np, pandas as pd
import run_pit_universe as pu
from run_size_pit import portfolio_w, OUT

t = pd.read_csv(f"{OUT}/size_pit_trades.csv", parse_dates=["t_in"]); el = pu.eligibility(pu.TOPN); C = {}
for g, x in (("ALL", t), ("NEW", t[t.new])):
    for k in ("eq", "w1", "w2"):
        C[f"{g}_{k}"] = portfolio_w(x, el, np.ones(len(x)) if k == "eq" else x[k].values)
P = pd.DataFrame(C).fillna(0.0); P.index.name = "time"; P.to_csv(f"{OUT}/size_pit_curves.csv")
print(P.shape, (1 + P).prod().round(2).to_dict())
