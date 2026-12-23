"""Table of the taker-buy volume test (src/meta_labeling/run_taker.py -> results/taker.json): tables/taker.tex."""
import os, json, re
ROOT = os.path.abspath(__file__)[: os.path.abspath(__file__).find("MAD_BTC") + len("MAD_BTC")]
J = json.load(open(f"{ROOT}/src/meta_labeling/results/taker.json")); T = f"{ROOT}/report/2026-10-25/tables"; Rw = J["rows"]; rc = J["random_control"]
fix = lambda s: re.sub(r"(?<=[ &(])-(?=\d)", "$-$", s)
s = ""
for lab, m, b in (("11 features (frozen model)", "model_base", "both_base"), ("+ 3 taker features", "model_taker", "both_taker"), ("+ 3 taker features, lagged one bar", "model_taker_lag1", "both_taker_lag1")):
    r, q = Rw[m], Rw[b]; d = "--" if m == "model_base" else "%+.2f\\,(%.2f)" % (r["dgain_vs_base"] * 100, r["dgain_p_week"])
    s += f"{lab} & {r['sharpe']:.2f} & {r['gain_per_trade'] * 100:+.2f} & {d} & {q['sharpe']:.2f} & {q['gain_per_trade'] * 100:+.2f} & {q['sharpe_cost_Y0.5']:.2f} / {q['sharpe_cost_Y1.0']:.2f} \\\\\n"
s += f"+ 3 random features (mean of 100 draws) & -- & {Rw['model_base']['gain_per_trade'] * 100 + rc['model_dgain_mean'] * 100:+.2f} & {rc['model_dgain_mean'] * 100:+.2f}\\,($\\pm${rc['model_dgain_sd'] * 100:.2f}) & -- & {Rw['both_base']['gain_per_trade'] * 100 + rc['both_dgain_mean'] * 100:+.2f} & -- \\\\\n"
open(f"{T}/taker.tex", "w").write(fix(s)); print(s)
