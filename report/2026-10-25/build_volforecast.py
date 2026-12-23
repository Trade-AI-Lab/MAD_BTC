"""Tables of the volatility-forecast test (src/meta_labeling/run_volforecast.py -> results/volforecast.json): tables/volfc_skill.tex, tables/volfc_size.tex."""
import os, json, re
ROOT = os.path.abspath(__file__)[: os.path.abspath(__file__).find("MAD_BTC") + len("MAD_BTC")]
J = json.load(open(f"{ROOT}/src/meta_labeling/results/volforecast.json")); T = f"{ROOT}/report/2026-10-25/tables"
f = lambda x, d=2: "--" if x != x else f"{x:.{d}f}"
fix = lambda s: re.sub(r"(?<=[ &])-(?=\d)", "$-$", s)
L0, L1 = J["forecast"]["lag0"]["rows"], J["forecast"]["lag1"]["rows"]
nm = {"s100": "Frozen $\\sigma$ (100 returns)", "ew18": "EWMA, half-life 18 bars (best null)", "har": "Ridge, HAR", "har_range": "Ridge, HAR + range volatility", "full": "Ridge, + volume dispersion, BTC"}
s = ""
for k in ("s100", "ew18", "har", "har_range", "full"):
    r = L0[k]; b = "--" if "boot5_dmse_vs_ewma" not in r else "%+.4f" % r["boot5_dmse_vs_ewma"]
    s += f"{nm[k]} & {r['mse']:.3f} & {r['skill_vs_ewma'] * 100:+.1f} & {b} & {r['ic']:.3f} & {r['ic_events']:.3f} & {L1[k]['skill_vs_ewma'] * 100:+.1f} \\\\\n"
open(f"{T}/volfc_skill.tex", "w").write(fix(s)); print(s)
S = J["sizing"]["rows"]; nm2 = {"both_frozen": "Frozen $\\sigma$ (second frozen rule)", "both_ew18": "EWMA, half-life 18", "both_ew60": "EWMA, half-life 60", "both_har": "Ridge, HAR", "both_har_range": "Ridge, HAR + range", "both_full": "Ridge, + volume, BTC", "both_oracle": "Realised future $\\sigma$ (not a bound)"}
g0 = S["both_frozen"]["gain_per_trade"]; s = ""
for k, lab in nm2.items():
    r = S[k]; d = "--" if k == "both_frozen" else "%+.2f\\,(%.2f)" % ((r["gain_per_trade"] - g0) * 100, r["p_gain_minus_frozen"])
    s += f"{lab} & {r['sharpe']:.2f} & {r['gain_per_trade'] * 100:+.2f} & {r['p_week']:.3f} & {d} & {r['sharpe_cost_Y0.5']:.2f} / {r['sharpe_cost_Y1.0']:.2f} \\\\\n"
open(f"{T}/volfc_size.tex", "w").write(fix(s)); print(s)
