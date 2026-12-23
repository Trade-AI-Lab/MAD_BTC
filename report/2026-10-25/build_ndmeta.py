"""Tables of the model veto / sizing study on 50 coins (run_newdata_meta.py, run_newdata_meta_checks.py) -> tables/ndmeta.tex, tables/ndmeta_seeds.tex. Run from report/2026-10-25."""
import pandas as pd
R = "../../src/meta_labeling/results"
r = pd.read_csv(f"{R}/newdata_meta.csv"); c = pd.read_csv(f"{R}/newdata_meta_checks.csv")
nm = {"logit": "logistic", "gboost": "gradient boosting", "mlp": "neural net"}; us = {"veto": "veto", "prop": "size, prop", "steep": "size, steep"}
L = []
for _, x in r.iterrows():
    L.append(f"{x.rule} & {nm[x.model]} & {us[x.use]} & {x.mean_w:.2f} & {x.sharpe_all:.2f} & {x.sharpe:.2f} & {x.p_ctrl:.3f} & {x.dsr18:.2f} \\\\")
open("tables/ndmeta.tex", "w").write("\n".join(L) + "\n")
S = []
for rule in ("green", "frozen"):
    for ss in range(4):
        row = [f"{rule}" if ss == 0 else "", str(ss)]
        for u in ("veto", "prop", "steep"):
            x = c[(c.rule == rule) & (c.model == "mlp") & (c.seedset == ss) & (c.use == u)].iloc[0]
            row += [f"{x.sharpe:.2f}", f"{x.p_week:.3f}"]
        S.append(" & ".join(row) + " \\\\")
open("tables/ndmeta_seeds.tex", "w").write("\n".join(S) + "\n")
g = pd.read_csv(f"{R}/newdata_meta_gate.csv"); G = []
for _, x in g.iterrows():
    G.append(f"{x.rule} & {nm[x.model]} & {us[x.use]} & {x.sharpe_all:.2f} & {x.sharpe_gate:.2f} & {x.sharpe_size:.2f} & {x.sharpe_size_gate:.2f} & {x.w_on:.2f} / {x.w_off:.2f} \\\\")
open("tables/ndmeta_gate.tex", "w").write("\n".join(G) + "\n")
