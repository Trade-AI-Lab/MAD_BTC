"""Table of the open-interest / funding test (src/meta_labeling/run_oi_funding.py -> results/oi_funding.json): tables/oi_funding.tex."""
import os, json, re
ROOT = os.path.abspath(__file__)[: os.path.abspath(__file__).find("MAD_BTC") + len("MAD_BTC")]
J = json.load(open(f"{ROOT}/src/meta_labeling/results/oi_funding.json")); T = f"{ROOT}/report/2026-10-25/tables"; Rw = J["rows"]; rc = J["random"]["r3"]; tl = J["tilt"]
fix = lambda s: re.sub(r"(?<=[ &(])-(?=\d)", "$-$", s)
ch = lambda r: "--" if "dgain_vs_base" not in r else "%+.2f\\,(%.2f)" % (r["dgain_vs_base"] * 100, r["dgain_p_week"])
s = ""
for lab, m, b in (("11 features, trained on events with open interest", "model_base", "both_base"), ("11 features, frozen model (all 1\\,659 events)", "model_basefull", "both_basefull"),
                  ("+ 3 funding features", "model_fund", "both_fund"), ("+ 3 open-interest features", "model_oi", "both_oi"), ("+ 6 features (funding and open interest)", "model_both", "both_both"),
                  ("+ 6 features, lagged one more bar", "model_both_lag1", "both_both_lag1")):
    r, q = Rw[m], Rw[b]; s += f"{lab} & {r['sharpe']:.2f} & {r['gain_per_trade'] * 100:+.2f} & {ch(r)} & {q['sharpe']:.2f} & {q['gain_per_trade'] * 100:+.2f} & {ch(q)} & {q['sharpe_cost_Y0.5']:.2f} / {q['sharpe_cost_Y1.0']:.2f} \\\\\n"
s += f"+ 3 random features (mean of 100 draws) & -- & {Rw['model_base']['gain_per_trade'] * 100 + rc['model_mean'] * 100:+.2f} & {rc['model_mean'] * 100:+.2f}\\,($\\pm${rc['model_sd'] * 100:.2f}) & -- & {Rw['both_base']['gain_per_trade'] * 100 + rc['both_mean'] * 100:+.2f} & {rc['both_mean'] * 100:+.2f}\\,($\\pm${rc['both_sd'] * 100:.2f}) & -- \\\\\n"
m, q = tl["model"], tl["both"]
s += f"Post hoc: base weights $\\times$ tercile tilt of OI change & {m['sharpe']:.2f} & {m['gain_per_trade'] * 100:+.2f} & {ch(m)} & {q['sharpe']:.2f} & {q['gain_per_trade'] * 100:+.2f} & {ch(q)} & {q['sharpe_cost_Y0.5']:.2f} / {q['sharpe_cost_Y1.0']:.2f} \\\\\n"
open(f"{T}/oi_funding.tex", "w").write(fix(s)); print(s)
