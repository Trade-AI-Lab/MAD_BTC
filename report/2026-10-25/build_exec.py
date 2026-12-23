"""Tables of the execution-cost study (src/meta_labeling/run_exec_cost.py -> results/exec_cost.json): tables/exec_meas.tex and tables/exec_size.tex."""
import os, json
ROOT = os.path.abspath(__file__)[: os.path.abspath(__file__).find("MAD_BTC") + len("MAD_BTC")]
J = json.load(open(f"{ROOT}/src/meta_labeling/results/exec_cost.json")); T = f"{ROOT}/report/2026-10-25/tables"; S = J["scenarios_since2022"]; B = J["base_since2022"]
row = lambda name, r, c=None: f"{name} & {(r.get('mean_cost_side', 0) if c is None else c) * 100:.2f} & {r['sharpe']:.2f} & {r['ann'] * 100:.1f} & {r['mean_trade'] * 100:+.2f} \\\\\n".replace(" -", " $-$")
m = "".join([row("Earlier studies (0.1\\,\\% per side only)", B, 0.0)] + [row(n, S[k]) for n, k in [
    ("Fill at the close of the first minute", "latency 1 min"), ("Fill at the 5-minute VWAP", "latency 5 min VWAP"), ("Half Corwin--Schultz spread", "half-spread (CS)"),
    ("Spread and 5-minute VWAP", "spread + latency 5 min"), ("Flat $+0.20$\\,\\% per side", "flat +0.20 % / side"), ("Flat $+0.50$\\,\\% per side", "flat +0.50 % / side"), ("Flat $+1.00$\\,\\% per side", "flat +1.00 % / side")]])
open(f"{T}/exec_meas.tex", "w").write(m)
sz = ""
for Q, lab in [(1e4, "10\\,000"), (1e5, "100\\,000"), (1e6, "1\\,000\\,000"), (1e7, "10\\,000\\,000")]:
    a, b = S[f"all: spread+lat5+impact Y=0.5 Q=${Q:,.0f}"], S[f"all: spread+lat5+impact Y=1.0 Q=${Q:,.0f}"]
    sz += f"\\${lab} & \\${lab[:-6] if len(lab) > 6 else ''}{'' } & {a['mean_cost_side'] * 100:.2f} & {a['sharpe']:.2f} & {a['mean_trade'] * 100:+.2f} & {b['mean_cost_side'] * 100:.2f} & {b['sharpe']:.2f} & {b['mean_trade'] * 100:+.2f} \\\\\n".replace(" -", " $-$")
sz = ""
for Q, cap in [(1e4, "0.5\\,M"), (1e5, "5\\,M"), (1e6, "50\\,M"), (1e7, "500\\,M")]:
    a, b = S[f"all: spread+lat5+impact Y=0.5 Q=${Q:,.0f}"], S[f"all: spread+lat5+impact Y=1.0 Q=${Q:,.0f}"]
    sz += f"\\${Q / 1000:,.0f}\\,k & \\${cap} & {a['mean_cost_side'] * 100:.2f} & {a['sharpe']:.2f} & {a['mean_trade'] * 100:+.2f} & {b['mean_cost_side'] * 100:.2f} & {b['sharpe']:.2f} & {b['mean_trade'] * 100:+.2f} \\\\\n".replace(" -", " $-$")
sz = sz.replace("\\$10,000\\,k", "\\$10\\,M").replace("\\$1,000\\,k", "\\$1\\,M").replace("\\$100\\,k", "\\$100\\,k")
open(f"{T}/exec_size.tex", "w").write(sz); print(m); print(sz)
