"""Table of the volatility-weighting control (src/meta_labeling/run_volsize.py -> results/volsize.json): tables/volsize.tex."""
import os, json
ROOT = os.path.abspath(__file__)[: os.path.abspath(__file__).find("MAD_BTC") + len("MAD_BTC")]
J = json.load(open(f"{ROOT}/src/meta_labeling/results/volsize.json")); T = f"{ROOT}/report/2026-10-25/tables"
nm = {"equal": "Equal weights", "vol": "Volatility: $w\\propto 1/\\sigma$", "model": "Model: $w\\propto p/b$ (frozen rule)", "both": "Model $\\times$ volatility"}
f = lambda x, d=2: "--" if x != x else f"{x:.{d}f}"
s = ""
for k, r in J["rows"].items():
    s += f"{nm[k]} & {r['sharpe']:.2f} & {'--' if k == 'equal' else '%+.2f' % (r['gain_per_trade'] * 100)} & {f(r['p_week'], 3)} & {f(r['p_shuffle'], 3)} & {r['sharpe_cost_Y0.5']:.2f} / {r['sharpe_cost_Y1.0']:.2f} \\\\\n"
open(f"{T}/volsize.tex", "w").write(s.replace(" -0", " $-$0")); print(s)
