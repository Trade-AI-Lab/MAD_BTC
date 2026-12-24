"""Numbers script of chapter C ("Sizing, costs and the freezes") of Part II of the 2026-12-24 detailed report.
Reads only src/meta_labeling/results/* (csv, json); computes nothing new beyond summaries of those files (ranges, differences, counts).
Writes report/2026-12-24/detail_C_macros.tex (macros with prefix dc, letters only), report/2026-12-24/tables_detail/C_*.tex (rows only) and figures/fig_c15.pdf (C15).
Only macros that are used in part_C.tex are written (so no macro is defined and never used); names used but not defined are listed.
Run from the repository root:  .venv/bin/python report/2026-12-24/build_detail_C.py
"""
import json, os, re, glob
import numpy as np, pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
R = f"{ROOT}/src/meta_labeling/results"
OUT = f"{ROOT}/report/2026-12-24"
TAB = f"{OUT}/tables_detail"
os.makedirs(TAB, exist_ok=True)
J = lambda n: json.load(open(f"{R}/{n}.json"))
CSV = lambda n: pd.read_csv(f"{R}/{n}.csv")
mac = {}
MIN = "$-$"; PLUS = "$+$"


def num(x, d=2): return f"{x:.{d}f}".replace("-", MIN)
def sgn(x, d=2): return (PLUS if x >= 0 else MIN) + f"{abs(x):.{d}f}"
def pct(x, d=1): return f"{100 * x:.{d}f}".replace("-", MIN) + "\\,\\%"
def spct(x, d=1): return (PLUS if x >= 0 else MIN) + f"{100 * abs(x):.{d}f}\\,\\%"
def pts(x, d=2): return num(100 * x, d)           # return difference in points of percent
def spts(x, d=2): return sgn(100 * x, d)
def big(n): return f"{int(n):,}".replace(",", "\\,")
def S(name, val): mac[name] = val
def rng2(vals, f): return f(min(vals)), f(max(vals))
YW = {2021: "TwentyOne", 2022: "TwentyTwo", 2023: "TwentyThree", 2024: "TwentyFour", 2025: "TwentyFive", 2026: "TwentySix"}
RULE = {"green": "Green", "frozen": "Frozen"}; MODEL = {"logit": "Logit", "gboost": "Gboost", "mlp": "Mlp"}; USE = {"veto": "Veto", "prop": "Prop", "steep": "Steep"}


def table(name, rows):
    open(f"{TAB}/C_{name}.tex", "w").write("".join(" & ".join(map(str, r)) + "\\\\\n" for r in rows))


# =====================================================================================================================
# C01  model on the breakout trades of 50 coins: veto and sizing
nm = CSV("newdata_meta"); ck = CSV("newdata_meta_checks"); ny = CSV("newdata_meta_years"); ng = CSV("newdata_meta_gate")
S("dcMetaNGreen", big(nm[nm.rule == "green"].n.iloc[0])); S("dcMetaNFrozen", big(nm[nm.rule == "frozen"].n.iloc[0]))
for r in ("green", "frozen"):
    g = nm[nm.rule == r]
    S(f"dcMeta{RULE[r]}All", num(g.sharpe_all.iloc[0])); S(f"dcMeta{RULE[r]}Mean", pct(g.mean_all.iloc[0], 1))
    for _, x in g.iterrows():
        k = f"dcMeta{RULE[r]}{MODEL[x.model]}{USE[x.use]}"
        S(k + "S", num(x.sharpe)); S(k + "P", num(x.p_ctrl, 3)); S(k + "D", num(x.dsr18)); S(k + "W", num(x.mean_w))
        if x.use == "veto": S(k + "Pb", num(x.p_boot, 3))
    for _, x in ck[(ck.rule == r) & (ck.seedset == 0)].iterrows():
        k = f"dcMeta{RULE[r]}{MODEL[x.model]}{USE[x.use]}"
        S(k + "Pw", num(x.p_week, 3)); S(k + "G", num(100 * x.gain_per_trade)); S(k + "C", num(x["corr"]))
    for u in USE:
        c = ck[(ck.rule == r) & (ck.model == "mlp") & (ck.use == u)]
        S(f"dcMetaSeed{RULE[r]}{USE[u]}SLo", num(c.sharpe.min())); S(f"dcMetaSeed{RULE[r]}{USE[u]}SHi", num(c.sharpe.max()))
        S(f"dcMetaSeed{RULE[r]}{USE[u]}PLo", num(c.p_week.min(), 3)); S(f"dcMetaSeed{RULE[r]}{USE[u]}PHi", num(c.p_week.max(), 3))
sz = ck[ck.model.isin(["logit", "mlp"]) & ck.use.isin(["prop", "steep"])]
S("dcMetaGainLo", num(100 * sz.gain_per_trade.min(), 1)); S("dcMetaGainHi", num(100 * sz.gain_per_trade.max(), 1))
S("dcMetaCorrLo", num(sz["corr"].min())); S("dcMetaCorrHi", num(sz["corr"].max()))
szn = nm[nm.model.isin(["logit", "mlp"]) & nm.use.isin(["prop", "steep"])]
S("dcMetaWLo", num(szn.mean_w.min())); S("dcMetaWHi", num(szn.mean_w.max()))
S("dcMetaGainGreenMean", pct(nm[nm.rule == "green"].mean_all.iloc[0], 1)); S("dcMetaGainFrozenMean", pct(nm[nm.rule == "frozen"].mean_all.iloc[0], 1))
# gate overlap
gs = ng
for r in ("green", "frozen"):
    g = gs[gs.rule == r]
    S(f"dcMetaGate{RULE[r]}", num(g.sharpe_gate.iloc[0]))
    S(f"dcMetaGateSize{RULE[r]}Lo", num(g.sharpe_size_gate.min())); S(f"dcMetaGateSize{RULE[r]}Hi", num(g.sharpe_size_gate.max()))
S("dcMetaWOnLo", num(gs.w_on.min())); S("dcMetaWOnHi", num(gs.w_on.max())); S("dcMetaWOffLo", num(gs.w_off.min())); S("dcMetaWOffHi", num(gs.w_off.max()))
S("dcMetaPOnLo", num(gs.p_week_on.min(), 2)); S("dcMetaPOnHi", num(gs.p_week_on.max(), 2))
for r in ("green", "frozen"):
    for y in (2023, 2024, 2025, 2026):
        x = ny[(ny.rule == r) & (ny.model == "mlp") & (ny.year == y)].iloc[0]
        S(f"dcMetaYr{RULE[r]}{YW[y]}All", pct(x.mean_all, 1)); S(f"dcMetaYr{RULE[r]}{YW[y]}Mlp", pct(x.mean_weighted, 1))
# first run with the first 200 days of each coin: no result file kept (figures from RESEARCH_LOG.md line 949)
S("dcMetaFirstN", "2\\,386")          # from RESEARCH_LOG.md line 949
S("dcMetaFirstPLo", "0.19")           # from RESEARCH_LOG.md line 949
S("dcMetaFirstPHi", "0.64")           # from RESEARCH_LOG.md line 949
S("dcMetaFirstFrozenP", "0.002")      # from RESEARCH_LOG.md line 949
# table: by year, plain mean and mean weighted (logit, mlp, prop), per rule
rows = []
for r in ("green", "frozen"):
    for y in (2022, 2023, 2024, 2025, 2026):
        a = ny[(ny.rule == r) & (ny.year == y)]
        l, m = a[a.model == "logit"].iloc[0], a[a.model == "mlp"].iloc[0]
        rows.append([RULE[r].lower() if y == 2022 else "", y, int(l.n), num(100 * l.mean_all), num(100 * l.mean_weighted), num(100 * m.mean_weighted), num(l["corr"]), num(m["corr"])])
table("meta_years", rows)

# =====================================================================================================================
# C02  freeze of the model sizing rule
fs = J("frozen_size"); hs = CSV("frozen_size_history")
b1 = fs["baselines"]["walk_forward_2022_2026_logit_prop"]
S("dcFrzNTrain", big(fs["model"]["n_train"])); S("dcFrzBase", num(fs["model"]["base_rate"], 4)); S("dcFrzFirst", fs["model"]["train_first"][:10]); S("dcFrzLastExit", fs["model"]["train_last_exit"][:10])
S("dcFrzNBase", big(b1["n"])); S("dcFrzSharpeEqual", num(b1["sharpe_all"])); S("dcFrzSharpeSize", num(b1["sharpe_size"])); S("dcFrzGain", num(100 * b1["gain_per_trade"])); S("dcFrzPWeek", num(b1["p_week"], 3)); S("dcFrzCorr", num(b1["corr"]))
S("dcFrzFwd", str(int(hs.n.iloc[-1]))); S("dcFrzAsof", str(hs["asof"].iloc[-1])); S("dcFrzNeeded", str(fs["preregistered_verdict"]["min_forward_trades"]))
S("dcFrzStamp", fs["freeze_ts"][:16]); S("dcFrzCommit", fs["git_commit"]); S("dcFrzCoins", str(len(fs["universe"])))
S("dcFrzIntercept", num(fs["model"]["intercept"], 3))
table("freeze_coef", [[f.replace("_", "\\_"), num(m, 3), num(s, 3), num(c, 3)] for f, m, s, c in zip(fs["model"]["features"], fs["model"]["scaler_mean"], fs["model"]["scaler_scale"], fs["model"]["coef"])])
table("freeze_hash", [[k.replace("_", "\\_"), v] for k, v in fs["code_sha"].items()])

# =====================================================================================================================
# C03  execution costs
ex = J("exec_cost"); sc = ex["scenarios_since2022"]; ms = ex["measured"]; trd = CSV("exec_cost_trades"); byc = CSV("exec_cost_by_coin")
S("dcExecTrades", big(len(trd))); S("dcExecDownloads", big(2 * len(trd)))
S("dcExecBaseSharpe", num(ex["base_since2022"]["sharpe"])); S("dcExecBaseCagr", pct(ex["base_since2022"]["ann"], 1)); S("dcExecBaseTrade", pct(ex["base_since2022"]["mean_trade"], 2))
S("dcExecBaseDD", pct(ex["base_since2022"]["maxdd"], 0)); S("dcExecGross", pct(ex["base_since2022"]["mean_trade"] + 0.002, 2))
S("dcExecAllSharpe", num(ex["base_all"]["sharpe"])); S("dcExecAllTrade", pct(ex["base_all"]["mean_trade"], 2))
for k, nme in (("in_lat1", "InOne"), ("out_lat1", "OutOne"), ("in_lat5", "InFive"), ("out_lat5", "OutFive"), ("in_spread", "InSpread"), ("out_spread", "OutSpread")):
    S(f"dcExecM{nme}", pct(ms[k]["mean"], 2)); S(f"dcExecM{nme}Med", pct(ms[k]["median"], 2)); S(f"dcExecM{nme}P", pct(ms[k]["p90"], 2)); S(f"dcExecM{nme}Se", pct(ms[k]["se"], 2))
alls = lambda Y, Q: sc[f"all: spread+lat5+impact Y={Y} Q=${Q:,}"]
for Q, w in ((10_000, "TenK"), (100_000, "HundredK"), (1_000_000, "Million"), (10_000_000, "TenM")):
    S(f"dcExec{w}Low", num(alls(1.0, Q)["sharpe"])); S(f"dcExec{w}High", num(alls(0.5, Q)["sharpe"]))
    S(f"dcExec{w}TradeLow", pct(alls(1.0, Q)["mean_trade"], 2)); S(f"dcExec{w}TradeHigh", pct(alls(0.5, Q)["mean_trade"], 2))
    S(f"dcExec{w}CostLow", pct(alls(1.0, Q)["mean_cost_side"], 2)); S(f"dcExec{w}CostHigh", pct(alls(0.5, Q)["mean_cost_side"], 2))
S("dcExecSpreadLat", num(sc["spread + latency 5 min"]["sharpe"])); S("dcExecSpreadLatCost", pct(sc["spread + latency 5 min"]["mean_cost_side"], 2))
S("dcExecFlatOne", num(sc["flat +1.00 % / side"]["sharpe"]))
adv = ex["by_adv_tercile_since2022"]
for k, w in (("low", "Low"), ("mid", "Mid"), ("high", "High")):
    S(f"dcExecT{w}", pct(adv[k]["mean_ret"], 1)); S(f"dcExecT{w}N", str(adv[k]["n"])); S(f"dcExecT{w}Adv", f"{adv[k]['adv_median_usd'] / 1e6:.0f}"); S(f"dcExecT{w}Imp", pct(adv[k]["impact_1m"], 2))
S("dcExecCoins", str(len(byc)))
# cost ladder: total cost per side (0.1 % of the earlier studies plus the flat extra), net and gross per trade
lad = []
for key, extra in (("flat +0.05 % / side", 0.0005), ("flat +0.10 % / side", 0.001), ("flat +0.20 % / side", 0.002), ("flat +0.30 % / side", 0.003), ("flat +0.50 % / side", 0.005), ("flat +0.75 % / side", 0.0075), ("flat +1.00 % / side", 0.01)):
    x = sc[key]; lad.append((10 + 10000 * extra, x))
rows = [[10, num(100 * (ex["base_since2022"]["mean_trade"] + 0.002)), num(100 * ex["base_since2022"]["mean_trade"]), num(ex["base_since2022"]["sharpe"]), num(100 * ex["base_since2022"]["ann"], 1), num(100 * ex["base_since2022"]["maxdd"], 0)]]
for tot, x in lad:
    rows.append([f"{tot:.0f}", num(100 * (ex["base_since2022"]["mean_trade"] + 0.002)), num(100 * x["mean_trade"]), num(x["sharpe"]), num(100 * x["ann"], 1), num(100 * x["maxdd"], 0)])
table("exec_ladder", rows)
for key, nme in (("flat +0.10 % / side", "Twenty"), ("flat +0.20 % / side", "Thirty")):
    S(f"dcExecBps{nme}Sharpe", num(sc[key]["sharpe"])); S(f"dcExecBps{nme}Trade", pct(sc[key]["mean_trade"], 2)); S(f"dcExecBps{nme}Cagr", pct(sc[key]["ann"], 1))
S("dcExecBpsHalfSharpe", num(sc["flat +0.50 % / side"]["sharpe"]))
table("exec_measured", [[lab, num(100 * ms[k]["mean"]), num(100 * ms[k]["median"]), num(100 * ms[k]["p90"]), num(100 * ms[k]["se"], 3)] for lab, k in (
    ("Entry, fill at close of 1st minute", "in_lat1"), ("Entry, fill at 5-minute VWAP", "in_lat5"), ("Exit, fill at close of 1st minute", "out_lat1"), ("Exit, fill at 5-minute VWAP", "out_lat5"),
    ("Entry, Corwin--Schultz full spread", "in_spread"), ("Exit, Corwin--Schultz full spread", "out_spread"))])
table("exec_adv", [[k, adv[k]["n"], f"{adv[k]['adv_median_usd'] / 1e6:.0f}", num(100 * adv[k]["mean_ret"]), num(100 * adv[k]["spread"]), num(100 * adv[k]["in_lat5"]), num(100 * adv[k]["impact_1m"])] for k in ("low", "mid", "high")])

# =====================================================================================================================
# C04  control: model sizing against a plain volatility weighting
vs = J("volsize"); vr = vs["rows"]; vy = CSV("volsize_years")
S("dcVsN", big(vs["n"])); S("dcVsCorrMV", num(vs["corr_model_vol"])); S("dcVsCorrPSigma", num(vs["corr_p_sigma"])); S("dcVsCorrSigmaRet", num(vs["corr_sigma_ret"]))
for i, w in enumerate(("Low", "Mid", "High")): S(f"dcVsTerc{w}", spct(vs["mean_ret_by_sigma_tercile"][i], 1))
for k, w in (("equal", "Equal"), ("vol", "Vol"), ("model", "Model"), ("both", "Both")):
    x = vr[k]
    S(f"dcVs{w}S", num(x["sharpe"])); S(f"dcVs{w}CostHalf", num(x["sharpe_cost_Y0.5"])); S(f"dcVs{w}CostOne", num(x["sharpe_cost_Y1.0"]))
    if k != "equal":
        S(f"dcVs{w}G", spts(x["gain_per_trade"])); S(f"dcVs{w}Pw", num(x["p_week"], 3)); S(f"dcVs{w}Ps", num(x["p_shuffle"], 3)); S(f"dcVs{w}B", spts(x["boot5"]))
S("dcVsWithinG", spts(vs["model_within_sigma_terciles"]["gain_per_trade"])); S("dcVsWithinP", num(vs["model_within_sigma_terciles"]["p_week"], 3))
for c in ("gain_vol", "gain_model", "gain_both"):
    S(f"dcVsYr{c.split('_')[1].capitalize()}Lo", spts(vy[c].min())); S(f"dcVsYr{c.split('_')[1].capitalize()}Hi", spts(vy[c].max()))
S("dcVsYearsPos", str(int((vy[["gain_vol", "gain_model", "gain_both"]] > 0).all(axis=1).sum()))); S("dcVsYearsAll", str(len(vy)))
table("vol_years", [[int(x.year), int(x.n), num(100 * x.mean_all), spts(x.gain_vol), spts(x.gain_model), spts(x.gain_both)] for x in vy.itertuples()])

# =====================================================================================================================
# C05  second frozen rule
fv = J("frozen_size_vol"); hv = CSV("frozen_size_vol_history"); b2 = fv["baselines"]["walk_forward_2022_2026"]
S("dcFvSigmaM", num(fv["volatility"]["sigma_median"], 4)); S("dcFvC", num(fv["volatility"]["scale_c"], 3)); S("dcFvMaxW", num(b2["max_w"])); S("dcFvNTrain", big(fv["volatility"]["n_train"]))
S("dcFvN", big(b2["n"])); S("dcFvEqual", num(b2["sharpe_equal"])); S("dcFvBoth", num(b2["sharpe_both"])); S("dcFvModel", num(b2["sharpe_model"]))
S("dcFvGainBoth", num(100 * b2["gain_both"])); S("dcFvGainModel", num(100 * b2["gain_model"])); S("dcFvBoot", num(100 * b2["boot5_both"])); S("dcFvP", num(b2["p_week_both"], 3))
S("dcFvFwd", str(int(hv.n.iloc[-1]))); S("dcFvNeeded", str(fv["preregistered_verdict"]["min_forward_trades"])); S("dcFvCommit", fv["git_commit"])
S("dcFvScoreCheckN", "528")           # from RESEARCH_LOG.md line 975 (scoring path check on 2025+ trades, in sample, not evidence)
table("freeze2_hash", [[k.replace("_", "\\_"), v] for k, v in fv["code_sha"].items()])

# =====================================================================================================================
# C06  better volatility forecast
vf = J("volforecast"); vfy = CSV("volforecast_years"); f0, f1 = vf["forecast"]["lag0"], vf["forecast"]["lag1"]; sr = vf["sizing"]["rows"]
S("dcVfBars", big(f0["n_bars"])); S("dcVfEvents", big(f0["n_events_bars"])); S("dcVfSizeN", big(vf["sizing"]["n"]))
for k, w in (("s100", "Frozen"), ("ew18", "Ewma"), ("har", "Har"), ("har_range", "HarRange"), ("full", "Full")):
    x = f0["rows"][k]; y = f1["rows"][k]
    S(f"dcVf{w}Mse", num(x["mse"], 3)); S(f"dcVf{w}Skill", num(100 * x["skill_vs_ewma"], 1)); S(f"dcVf{w}Ic", num(x["ic"], 3)); S(f"dcVf{w}IcEv", num(x["ic_events"], 3)); S(f"dcVf{w}MseEv", num(x["mse_events"], 3))
    S(f"dcVf{w}SkillLag", num(100 * y["skill_vs_ewma"], 1))
    if "boot5_dmse_vs_ewma" in x: S(f"dcVf{w}Boot", num(x["boot5_dmse_vs_ewma"], 4))
S("dcVfEwmaHalf", "18"); S("dcVfSkillLoLag", num(100 * min(f1["rows"][k]["skill_vs_ewma"] for k in ("har", "har_range", "full")), 1)); S("dcVfSkillHiLag", num(100 * max(f1["rows"][k]["skill_vs_ewma"] for k in ("har", "har_range", "full")), 1))
S("dcVfSkillLo", num(100 * min(f0["rows"][k]["skill_vs_ewma"] for k in ("har", "har_range", "full")), 1)); S("dcVfSkillHi", num(100 * max(f0["rows"][k]["skill_vs_ewma"] for k in ("har", "har_range", "full")), 1))
S("dcVfRangeAdds", num(100 * (f0["rows"]["har_range"]["skill_vs_ewma"] - f0["rows"]["har"]["skill_vs_ewma"]), 1)); S("dcVfVolumeAdds", num(100 * (f0["rows"]["full"]["skill_vs_ewma"] - f0["rows"]["har_range"]["skill_vs_ewma"]), 1))
both = ["both_frozen", "both_ew18", "both_ew60", "both_har", "both_har_range", "both_full"]
S("dcVfBothSharpeLo", num(min(sr[k]["sharpe"] for k in both[1:]))); S("dcVfBothSharpeHi", num(max(sr[k]["sharpe"] for k in both[1:])))
S("dcVfBothGainLo", num(100 * min(sr[k]["gain_per_trade"] for k in both[1:]))); S("dcVfBothGainHi", num(100 * max(sr[k]["gain_per_trade"] for k in both[1:])))
dd = [sr[k]["boot5_gain_minus_frozen"] for k in both[1:] if "boot5_gain_minus_frozen" in sr[k]]
gd = [sr[k]["gain_per_trade"] - sr["both_frozen"]["gain_per_trade"] for k in both[1:]]
S("dcVfDiffLo", num(100 * min(gd))); S("dcVfDiffHi", sgn(100 * max(gd))); S("dcVfDiffPLo", num(min(sr[k]["p_gain_minus_frozen"] for k in both[1:] if "p_gain_minus_frozen" in sr[k]), 2)); S("dcVfDiffPHi", num(max(sr[k]["p_gain_minus_frozen"] for k in both[1:] if "p_gain_minus_frozen" in sr[k]), 2))
S("dcVfFrozenSharpe", num(sr["both_frozen"]["sharpe"])); S("dcVfFrozenGain", num(100 * sr["both_frozen"]["gain_per_trade"]))
S("dcVfCorrLo", num(min(sr[k]["corr_with_frozen_vol"] for k in both[1:] if k != "both_oracle")))
S("dcVfCorrLoHar", num(min(sr[k]["corr_with_frozen_vol"] for k in ("both_har", "both_har_range", "both_full", "both_ew18", "both_ew60"))))
S("dcVfCorrHiHar", num(max(sr[k]["corr_with_frozen_vol"] for k in ("both_har", "both_har_range", "both_full", "both_ew18", "both_ew60"))))
S("dcVfOracleSharpe", num(sr["both_oracle"]["sharpe"])); S("dcVfOracleGain", num(100 * sr["both_oracle"]["gain_per_trade"]))
S("dcVfCostLoLo", num(min(sr[k]["sharpe_cost_Y1.0"] for k in both[1:] if k != "both_oracle"))); S("dcVfCostHiHi", num(max(sr[k]["sharpe_cost_Y0.5"] for k in both[1:] if k != "both_oracle")))
S("dcVfCostFrozenLo", num(sr["both_frozen"]["sharpe_cost_Y1.0"])); S("dcVfCostFrozenHi", num(sr["both_frozen"]["sharpe_cost_Y0.5"]))
S("dcVfSpearman", "0.21")             # from RESEARCH_LOG.md line 981 (Spearman future volatility vs trade return, no result file kept)
S("dcVfWeightings", "7"); S("dcVfForecasts", "5")
table("vf_years", [[int(x.year), int(x.n), spts(x.gain_both_frozen), spts(x.gain_both_har), spts(x.gain_both_full), spts(x.gain_both_oracle)] for x in vfy.itertuples()])
table("vf_diff", [[lab, num(sr[k]["sharpe"]), spts(sr[k]["gain_per_trade"]), num(sr[k]["p_week"], 3), (num(sr[k]["p_gain_minus_frozen"], 2) if "p_gain_minus_frozen" in sr[k] else "--"), num(sr[k]["corr_with_frozen_vol"], 2)] for lab, k in (
    ("Frozen $\\sigma$", "both_frozen"), ("EWMA, half-life 18", "both_ew18"), ("EWMA, half-life 60", "both_ew60"), ("Ridge, HAR", "both_har"), ("Ridge, HAR + range", "both_har_range"), ("Ridge, + volume, BTC", "both_full"), ("Realised future $\\sigma$ (oracle)", "both_oracle"))])

# =====================================================================================================================
# C08  taker buy volume
tk = J("taker"); tr_ = tk["rows"]; tky = CSV("taker_years"); rc = tk["random_control"]
S("dcTkN", big(tk["n"])); S("dcTkMissing", num(tk["events_missing_taker"], 0))
S("dcTkModelS", num(tr_["model_base"]["sharpe"])); S("dcTkModelTakerS", num(tr_["model_taker"]["sharpe"])); S("dcTkBothS", num(tr_["both_base"]["sharpe"])); S("dcTkBothTakerS", num(tr_["both_taker"]["sharpe"]))
S("dcTkGainBase", num(100 * tr_["model_base"]["gain_per_trade"])); S("dcTkGainTaker", num(100 * tr_["model_taker"]["gain_per_trade"]))
S("dcTkD", num(100 * tr_["model_taker"]["dgain_vs_base"])); S("dcTkDP", num(tr_["model_taker"]["dgain_p_week"], 2)); S("dcTkDLag", num(100 * tr_["model_taker_lag1"]["dgain_vs_base"])); S("dcTkDLagP", num(tr_["model_taker_lag1"]["dgain_p_week"], 2))
S("dcTkDBoth", num(100 * tr_["both_taker"]["dgain_vs_base"])); S("dcTkDBothP", num(tr_["both_taker"]["dgain_p_week"], 2))
S("dcTkRandP", num(100 * rc["p_model"], 0) + "\\,\\%"); S("dcTkRandPBoth", num(100 * rc["p_both"], 0) + "\\,\\%"); S("dcTkRandMean", num(100 * rc["model_dgain_mean"])); S("dcTkRandSd", num(100 * rc["model_dgain_sd"])); S("dcTkRandPct", num(100 * rc["model_dgain_p95"]))
S("dcTkLagS", num(tr_["model_taker_lag1"]["sharpe"])); S("dcTkBothLagS", num(tr_["both_taker_lag1"]["sharpe"]))
for k, w in (("tbz1", "One"), ("tbz6", "Six"), ("flow12", "Flow")):
    u = tk["univariate"][k]; S(f"dcTkRho{w}", num(u["rho"], 3)); S(f"dcTkTerc{w}Low", pct(u["mean_ret_terciles"][0], 1)); S(f"dcTkTerc{w}High", pct(u["mean_ret_terciles"][2], 1))
    S(f"dcTkYear{w}Lo", num(min(u["by_year"].values()))); S(f"dcTkYear{w}Hi", num(max(u["by_year"].values())))
for k, w in (("tbz1", "One"), ("tbz6", "Six"), ("flow12", "Flow")): S(f"dcTkCoef{w}", num(tk["coef_taker"][k]))
S("dcTkCoefRet", num(tk["coef_taker"]["ret_1"]))
table("tk_main", [[lab, num(tr_[k]["sharpe"]), spts(tr_[k]["gain_per_trade"]), (spts(tr_[k]["dgain_vs_base"]) + " (" + num(tr_[k]["dgain_p_week"], 2) + ")" if "dgain_vs_base" in tr_[k] else "--"), num(tr_[k]["sharpe_cost_Y0.5"]) + " / " + num(tr_[k]["sharpe_cost_Y1.0"])] for lab, k in (
    ("Equal weights", "equal"), ("Model, 11 features (frozen)", "model_base"), ("Model + 3 taker features", "model_taker"), ("Model + 3 taker features, lagged one more bar", "model_taker_lag1"),
    ("Model $\\times$ volatility, 11 features", "both_base"), ("Model $\\times$ volatility + 3 taker features", "both_taker"), ("Model $\\times$ volatility + taker, lagged", "both_taker_lag1"))])
table("tk_uni", [[lab, num(tk["univariate"][k]["rho"], 3)] + [num(tk["univariate"][k]["by_year"][y], 2) for y in ("2022", "2023", "2024", "2025", "2026")] + [pct(t, 1) for t in tk["univariate"][k]["mean_ret_terciles"]] for lab, k in (
    ("Taker share, signal bar", "tbz1"), ("Taker share, mean of 6 bars", "tbz6"), ("Net taker flow, 12 bars", "flow12"))])

# =====================================================================================================================
# C09  funding and open interest
of = J("oi_funding"); orw = of["rows"]; oy = CSV("oi_funding_years"); rd = of["random"]; uv = of["univariate"]; tl = of["tilt"]
S("dcOfN", big(of["n"])); S("dcOfEvents", big(of["n_events_all"])); S("dcOfEventsOi", big(of["n_events_oi"])); S("dcOfMissOi", pct(of["missing"]["oi_chg6"], 0)); S("dcOfMissFund", pct(of["missing"]["fund_last"], 1))
for k, w in (("model_base", "Base"), ("model_fund", "Fund"), ("model_oi", "Oi"), ("model_both", "Both"), ("model_both_lag1", "Lag"), ("model_basefull", "Full")):
    x = orw[k]; S(f"dcOfS{w}", num(x["sharpe"])); S(f"dcOfG{w}", num(100 * x["gain_per_trade"]))
    if "dgain_vs_base" in x: S(f"dcOfD{w}", num(100 * x["dgain_vs_base"])); S(f"dcOfDp{w}", num(x["dgain_p_week"], 2))
for k, w in (("both_base", "Base"), ("both_fund", "Fund"), ("both_oi", "Oi"), ("both_both", "Both"), ("both_both_lag1", "Lag"), ("both_basefull", "Full")):
    x = orw[k]; S(f"dcOfPS{w}", num(x["sharpe"]))
    if "dgain_vs_base" in x: S(f"dcOfPD{w}", sgn(100 * x["dgain_vs_base"])); S(f"dcOfPDp{w}", num(x["dgain_p_week"], 2))
S("dcOfRandFund", pct(rd["p_model_fund"], 0)); S("dcOfRandOi", pct(rd["p_model_oi"], 0)); S("dcOfRandPOi", pct(rd["p_both_oi"], 0)); S("dcOfRandPFund", pct(rd["p_both_fund"], 0)); S("dcOfRandPBoth", pct(rd["p_both_both"], 0)); S("dcOfRandBoth", pct(rd["p_model_both"], 0))
S("dcOfRandSd", num(100 * rd["r3"]["model_sd"])); S("dcOfRandSdSix", num(100 * rd["r6"]["model_sd"]))
for k, w in (("oi_chg6", "Six"), ("oi_chgbo", "Bo"), ("oi_rel", "Rel"), ("fund_last", "FLast"), ("fund_3d", "FThree"), ("fund_lvl", "FLvl")):
    u = uv[k]; S(f"dcOfRho{w}", num(u["rho"], 2)); S(f"dcOfTerc{w}Low", pct(u["mean_ret_terciles"][0], 1)); S(f"dcOfTerc{w}Mid", pct(u["mean_ret_terciles"][1], 1)); S(f"dcOfTerc{w}High", pct(u["mean_ret_terciles"][2], 1))
    if "partial_rho_ret_given_p" in u: S(f"dcOfPart{w}", num(u["partial_rho_ret_given_p"], 2)); S(f"dcOfWithP{w}", num(u["rho_with_model_p"], 2))
for y in ("2023", "2024", "2025", "2026"): S(f"dcOfYear{YW[int(y)]}", num(uv["oi_chg6"]["by_year"][y], 2))
S("dcOfCoefOi", num(of["coef"]["oi_chg6"])); S("dcOfCoefRet", num(of["coef"]["ret_1"])); S("dcOfCoefRetDay", num(of["coef"]["ret_24"]))
S("dcOfTiltGainModel", num(100 * tl["model"]["dgain_vs_base"])); S("dcOfTiltPModel", num(tl["model"]["dgain_p_week"], 2)); S("dcOfTiltGainBoth", num(100 * tl["both"]["dgain_vs_base"])); S("dcOfTiltPBoth", num(tl["both"]["dgain_p_week"], 2))
S("dcOfTiltSharpeModel", num(tl["model"]["sharpe"])); S("dcOfTiltSharpeBoth", num(tl["both"]["sharpe"])); S("dcOfTiltCostLo", num(tl["both"]["sharpe_cost_Y1.0"])); S("dcOfTiltCostHi", num(tl["both"]["sharpe_cost_Y0.5"]))
S("dcOfTiltBootBoth", sgn(100 * tl["both"]["dgain_boot5"])); S("dcOfTiltBootModel", sgn(100 * tl["model"]["dgain_boot5"]))
for y in ("2023", "2024", "2025", "2026"): S(f"dcOfTiltBoth{YW[int(y)]}", sgn(100 * tl["both"]["dgain_by_year"][y])); S(f"dcOfTiltModel{YW[int(y)]}", sgn(100 * tl["model"]["dgain_by_year"][y]))
S("dcOfFirstDGain", "$-$0.12")        # from RESEARCH_LOG.md line 996 (first run, OI model worse than random; no result file kept)
S("dcOfFirstTail", "38")              # from RESEARCH_LOG.md line 996 (heavy tails up to 38 in the first run)
S("dcOfFirstFilled", "233")           # from RESEARCH_LOG.md line 996 (events without OI filled with zero in the first run)
S("dcOfEighth", "8")
table("of_years", [[int(x.year), int(x.n), spts(x.gain_model_base), spts(x.gain_model_fund), spts(x.gain_model_oi), spts(x.gain_model_both)] for x in oy.itertuples()])
table("of_uni", [[lab, num(uv[k]["rho"], 2)] + [num(uv[k]["by_year"][y], 2) for y in ("2023", "2024", "2025", "2026")] + [pct(t, 1) for t in uv[k]["mean_ret_terciles"]] for lab, k in (
    ("OI change, 24 h", "oi_chg6"), ("OI change, 12 bars", "oi_chgbo"), ("OI level vs 100 bars", "oi_rel"), ("Funding, last rate", "fund_last"), ("Funding, 3 days", "fund_3d"), ("Funding, level", "fund_lvl"))])

# =====================================================================================================================
# C10  third frozen rule
fo = J("frozen_size_oi"); ho = CSV("frozen_size_oi_history"); b3 = fo["baselines"]["walk_forward_2023_2026_events_with_open_interest"]; oc = fo["open_interest"]
S("dcFoQOne", num(oc["q1"], 3)); S("dcFoQTwo", num(oc["q2"], 3)); S("dcFoNTrain", big(oc["n_train"])); S("dcFoC", num(oc["scale_c"], 3)); S("dcFoMaxW", num(b3["max_w"]))
S("dcFoN", big(b3["n"])); S("dcFoEqual", num(b3["sharpe_equal"])); S("dcFoVol", num(b3["sharpe_vol"])); S("dcFoOi", num(b3["sharpe_oi_walkforward_cuts"])); S("dcFoOiFixed", num(b3["sharpe_oi_fixed_cuts"]))
S("dcFoGainVol", num(100 * b3["gain_vol"])); S("dcFoGainOi", num(100 * b3["gain_oi_walkforward_cuts"])); S("dcFoGainFixed", num(100 * b3["gain_oi_fixed_cuts"])); S("dcFoBoot", num(100 * b3["boot5_oi"])); S("dcFoP", num(b3["p_week_oi"], 3))
for i, w in enumerate(("Low", "Mid", "High")): S(f"dcFoShare{w}", pct(b3["shares_by_tilt"][i], 0))
S("dcFoFwd", str(int(ho.n.iloc[-1]))); S("dcFoNeeded", str(fo["preregistered_verdict"]["min_forward_trades"])); S("dcFoCommit", fo["git_commit"])
S("dcFoScoreCheckN", "155")           # from RESEARCH_LOG.md line 1005 (scoring path check on trades since 2026-06, in sample, not evidence)
table("freeze3_hash", [[k.replace("_", "\\_"), v] for k, v in fo["code_sha"].items()])

# =====================================================================================================================
# C11  out-of-sample test of the OI tilt
oo = J("oi_oos"); oot = CSV("oi_oos_trades")
S("dcOosN", str(oo["n"])); S("dcOosAll", str(oo["n_events_total"])); S("dcOosRho", num(oo["rho"], 3)); S("dcOosPRho", num(oo["p_rho"], 2)); S("dcOosGain", num(100 * oo["gain"])); S("dcOosBoot", num(100 * oo["boot5"])); S("dcOosPWeek", num(oo["p_week"], 2)); S("dcOosPShuffle", num(oo["p_shuffle"], 2))
S("dcOosFirst", pd.Timestamp(oo["first"]).strftime("%B %Y")); S("dcOosLast", pd.Timestamp(oo["last"]).strftime("%B %Y")); S("dcOosQOne", num(oo["cuts"]["q1"], 3)); S("dcOosQTwo", num(oo["cuts"]["q2"], 3))
S("dcOosEqual", pct(oo["mean_ret_equal"], 2)); S("dcOosTilt", pct(oo["mean_ret_tilt"], 2))
for i, w in enumerate(("Low", "Mid", "High")): S(f"dcOosTerc{w}", pct(oo["terciles"][str(i)]["mean_ret"], 1)); S(f"dcOosTerc{w}N", str(oo["terciles"][str(i)]["n"]))
for y in ("2022", "2023", "2024", "2025", "2026"): S(f"dcOosYear{YW[int(y)]}", sgn(oo["by_year"][y]["rho"], 2)); S(f"dcOosYear{YW[int(y)]}N", str(oo["by_year"][y]["n"]))
S("dcOosFifty", num(of["univariate"]["oi_chg6"]["rho"], 2))
S("dcOosSe", "0.06")                  # from RESEARCH_LOG.md line 1012 (standard error of rho about 0.06; power about 80 % for a true -0.15, estimated, no result file)
S("dcOosPower", "80\\,\\%")           # from RESEARCH_LOG.md line 1012 (estimated power)
S("dcOosAssets", str(len(oo["by_asset"])))
table("oos_year", [[y, oo["by_year"][y]["n"], sgn(oo["by_year"][y]["rho"], 2)] for y in oo["by_year"]])
table("oos_asset", [[a.replace("USDT", ""), n] for a, n in oo["by_asset"].items()])
table("oos_terc", [[lab, oo["terciles"][str(i)]["n"], pct(oo["terciles"][str(i)]["mean_ret"], 1), ["1.5", "1", "0.5"][i]] for i, lab in enumerate(("Lowest tercile of OI change", "Middle", "Highest"))])

# =====================================================================================================================
# C12, C13  long/short ratios
def ls_block(fname, pre, labels):
    t = J(fname); f = t["features"]
    S(f"dc{pre}Events", str(t["n_events"])); S(f"dc{pre}Thr", num(t["threshold"], 4)); S(f"dc{pre}CorrFeat", num(t.get("corr_ta_tp", t.get("corr_ga_tk")), 2))
    ns = sorted({v["n"] for v in f.values()}); S(f"dc{pre}NLo", str(ns[0])); S(f"dc{pre}NHi", str(ns[-1]))
    S(f"dc{pre}RhoMax", num(max(abs(v["rho"]) for v in f.values()), 3)); S(f"dc{pre}PMin", num(min(v["p"] for v in f.values()), 2))
    S(f"dc{pre}Signals", str(sum(v["verdict"] == "signal" for v in f.values()))); S(f"dc{pre}Hints", str(sum(v["verdict"] == "hint" for v in f.values())))
    S(f"dc{pre}LagPMin", num(min(v["p_lag1"] for v in f.values()), 2))
    for k, w in labels.items():
        v = f[k]; S(f"dc{pre}Rho{w}", num(v["rho"], 3)); S(f"dc{pre}P{w}", num(v["p"], 2)); S(f"dc{pre}Lag{w}", sgn(v["rho_lag1"], 2)); S(f"dc{pre}LagP{w}", num(v["p_lag1"], 2)); S(f"dc{pre}N{w}", str(v["n"]))
        S(f"dc{pre}TercLow{w}", pct(v["tercile_mean_ret"][0], 1)); S(f"dc{pre}TercMid{w}", pct(v["tercile_mean_ret"][1], 1)); S(f"dc{pre}TercHigh{w}", pct(v["tercile_mean_ret"][2], 1))
        for y, r_ in v["by_year"].items(): S(f"dc{pre}Year{w}{YW[int(y)]}", sgn(r_, 2))
    names = {"ta_lvl": "Top traders, accounts, level", "tp_lvl": "Top traders, positions, level", "ta_chg6": "Top traders, accounts, 24 h change", "tp_chg6": "Top traders, positions, 24 h change",
             "ga_lvl": "All accounts, level", "tk_lvl": "Taker volume ratio, level", "ga_chg6": "All accounts, 24 h change", "tk_chg6": "Taker volume ratio, 24 h change"}
    table(fname, [[names[k], v["n"], sgn(v["rho"], 3), num(v["p"], 2), sgn(v["rho_lag1"], 2), num(v["p_lag1"], 2)] + [pct(x, 1) for x in v["tercile_mean_ret"]] + [", ".join(f"{y[2:]}: {r_:+.2f}".replace("-", "$-$") for y, r_ in v["by_year"].items())] for k, v in f.items()])
    return t

ls_block("toptrader", "Tt", {"ta_lvl": "TaLvl", "tp_lvl": "TpLvl", "ta_chg6": "TaChg", "tp_chg6": "TpChg"})
ls_block("ls_others", "Ls", {"ga_lvl": "GaLvl", "tk_lvl": "TkLvl", "ga_chg6": "GaChg", "tk_chg6": "TkChg"})

# =====================================================================================================================
# C14  state of the five freezes
fb, fg = J("frozen_breakout"), J("frozen_gate")
hb = pd.read_csv(f"{R}/frozen_breakout_history.csv"); hg = None
S("dcFzAsof", str(hs["asof"].iloc[-1])); S("dcFzFwdBreakout", str(int(hb.n.iloc[-1]))); S("dcFzAsofBreakout", str(hb["asof"].iloc[-1]))
S("dcFzFwdOne", str(int(hs.n.iloc[-1]))); S("dcFzFwdTwo", str(int(hv.n.iloc[-1]))); S("dcFzFwdThree", str(int(ho.n.iloc[-1])))
S("dcFzNeedBreakout", str(fb["preregistered_verdict"]["min_forward_trades"])); S("dcFzNeedGate", str(fg["preregistered_verdict"]["min_forward_gated_trades"])); S("dcFzNeedSize", str(fs["preregistered_verdict"]["min_forward_trades"]))
S("dcFzBreakoutN", str(fb["baselines"]["dev_before_2026-02-28"]["n"])); S("dcFzBreakoutMean", pct(fb["baselines"]["dev_before_2026-02-28"]["mean_net"], 2)); S("dcFzBreakoutBoot", pct(fb["baselines"]["dev_before_2026-02-28"]["boot5"], 1)); S("dcFzBreakoutWin", pct(fb["baselines"]["dev_before_2026-02-28"]["win"], 0))
sn = fb["baselines"]["seen_2026-02-28_to_freeze"]; S("dcFzSeenN", str(sn["n"])); S("dcFzSeenMean", pct(sn["mean_net"], 2)); S("dcFzSeenBoot", pct(sn["boot5"], 1))
gz = fg["baselines"]["since_2021"]; S("dcFzGateKept", str(gz["n_kept"])); S("dcFzGateAll", str(gz["n_all"])); S("dcFzGateMeanKept", pct(gz["mean_kept"], 2)); S("dcFzGateMeanVeto", pct(gz["mean_vetoed"], 2)); S("dcFzGateBoot", pct(gz["boot5_kept"], 1))
S("dcFzStampBreakout", fb["freeze_ts"][:16]); S("dcFzStampGate", fg["freeze_ts"][:16]); S("dcFzStampSize", fs["freeze_ts"][:16])
S("dcFzCommitBreakout", fb["git_commit"]); S("dcFzCommitGate", fg["git_commit"]); S("dcFzCommitOne", fs["git_commit"]); S("dcFzCommitTwo", fv["git_commit"]); S("dcFzCommitThree", fo["git_commit"])
S("dcFzFrozenAt", fg["frozen_at"][:10])
S("dcFzPerYear", "300")               # from RESEARCH_LOG.md line 1005 / old report: about 300 forward trades a year for the 50 perpetuals (estimated)
S("dcFzMonthsGate", "20")             # from the 2026-10-25 report: about 5 trades a month, about 20 months for 100 breakout trades (estimated)
table("fz_baselines", [
    ["1. Breakout, 8 coins", fb["freeze_ts"][:16], fb["git_commit"], f"{fb['baselines']['dev_before_2026-02-28']['n']} trades, mean {100 * fb['baselines']['dev_before_2026-02-28']['mean_net']:.2f}\\,\\%, boot. 5th pct {100 * fb['baselines']['dev_before_2026-02-28']['boot5']:.1f}\\,\\% (before 2026-02-28)"],
    ["2. BTC 50-day gate", fg["freeze_ts"][:16], fg["git_commit"], f"{gz['n_kept']} kept of {gz['n_all']}, kept mean {100 * gz['mean_kept']:.2f}\\,\\%, vetoed {100 * gz['mean_vetoed']:.2f}\\,\\% (2021 to freeze)".replace("-", MIN)],
    ["3. Sizing: model", fs["freeze_ts"][:16], fs["git_commit"], f"{b1['n']} trades, Sharpe {b1['sharpe_all']:.2f} to {b1['sharpe_size']:.2f}, gain {100 * b1['gain_per_trade']:.2f} pt, week $p$ {b1['p_week']:.3f}"],
    ["4. Sizing: model $\\times$ volatility", fs["freeze_ts"][:16], fv["git_commit"], f"{b2['n']} trades, Sharpe {b2['sharpe_equal']:.2f} to {b2['sharpe_both']:.2f}, gain {100 * b2['gain_both']:.2f} pt, week $p$ {b2['p_week_both']:.3f}"],
    ["5. Sizing: + open-interest tilt", fs["freeze_ts"][:16], fo["git_commit"], f"{b3['n']} trades, Sharpe {b3['sharpe_equal']:.2f} to {b3['sharpe_oi_walkforward_cuts']:.2f}, gain {100 * b3['gain_oi_walkforward_cuts']:.2f} pt, week $p$ {b3['p_week_oi']:.3f}"],
])
table("fz_updates", [
    ["1. Breakout", "\\texttt{frozen\\_breakout.py} (fetches the new bars itself)", "\\texttt{frozen\\_breakout.json}, \\texttt{frozen\\_breakout\\_history.csv}"],
    ["2. Gate", "\\texttt{frozen\\_gate.py} (after \\texttt{fetch\\_klines.py})", "\\texttt{frozen\\_gate.json}"],
    ["3. Model sizing", "\\texttt{fetch\\_perp\\_klines.py}, \\texttt{frozen\\_size.py}", "\\texttt{frozen\\_size.json}, \\texttt{frozen\\_size\\_history.csv}"],
    ["4. Model $\\times$ volatility", "as 3, then \\texttt{frozen\\_size\\_vol.py}", "\\texttt{frozen\\_size\\_vol.json}, \\texttt{frozen\\_size\\_vol\\_history.csv}"],
    ["5. OI tilt", "as 4, then \\texttt{frozen\\_size\\_oi.py}", "\\texttt{frozen\\_size\\_oi.json}, \\texttt{frozen\\_size\\_oi\\_history.csv}"],
])


# =====================================================================================================================
# C15  entry by limit order (placed after C03 in the text)
le = J("limit_entry"); lv = le["variants"]; lt = CSV("limit_entry_trades"); lb = le["baseline_fee0.1"]; lbm = le["baseline_maker_taker"]; lp = lv[le["primary"]]
assert le["primary"] == "c0.1_A_strict_fee0.1" and le["verdict"] == "no clear difference" and len(lv) == 24 and len(lt) == le["n"]
CW = {0.0: "Zero", 0.1: "Tenth", 0.25: "Quarter"}; FB = {"A": "A", "B": "B"}
S("dcLeN", big(le["n"])); S("dcLeStart", le["start"]); S("dcLeEnd", le["end"]); S("dcLeSMed", pct(le["s_median"], 1)); S("dcLeVariants", str(len(lv)))
S("dcLeBase", spct(lb["mean_c1"], 3)); S("dcLeOpen", spct(lb["mean_open"], 3)); S("dcLeDelay", num(100 * (lb["mean_open"] - lb["mean_c1"]), 2))
S("dcLeFill", pct(lp["fill"], 0)); S("dcLeMean", spct(lp["mean"], 3)); S("dcLeD", spts(lp["D"], 3)); S("dcLeDLo", spts(lp["D5"], 3)); S("dcLeDHi", spts(lp["D95"], 3))
S("dcLeDOpt", spts(lv["c0.1_A_optimistic_fee0.1"]["D"], 3)); S("dcLeVerdict", le["verdict"])
S("dcLeSharpeStudy", num(le["sharpe_study_open"])); S("dcLeSharpeBase", num(le["sharpe_baseline_c1"])); S("dcLeSharpePrim", num(le["sharpe_primary"]))
S("dcLeMissed", big(int(round((1 - lp["fill"]) * le["n"]))))
for c, w in ((0.1, "Tenth"), (0.25, "Quarter"), (0.0, "Zero")):
    v = lv[f"c{c}_A_strict_fee0.1"]; vb = lv[f"c{c}_B_strict_fee0.1"]
    S(f"dcLe{w}Fill", pct(v["fill"], 0)); S(f"dcLe{w}Filled", spct(v["ret_filled"], 2)); S(f"dcLe{w}MissedRet", spct(v["ret_missed"], 2))
    S(f"dcLe{w}DA", spts(v["D"], 3)); S(f"dcLe{w}DB", spts(vb["D"], 2)); S(f"dcLe{w}DBHi", spts(vb["D95"], 2)); S(f"dcLe{w}DBLo", spts(vb["D5"], 2))
S("dcLeMissedZeroN", str(int(round((1 - lv["c0.0_A_strict_fee0.1"]["fill"]) * le["n"]))))
S("dcLeZeroOptFill", pct(lv["c0.0_A_optimistic_fee0.1"]["fill"], 0)); S("dcLeZeroOptD", spts(lv["c0.0_A_optimistic_fee0.1"]["D"], 3))
mt = lv["c0.0_A_strict_maker_taker"]; S("dcLeMtD", spts(mt["D"], 3)); S("dcLeMtLo", spts(mt["D5"], 3)); S("dcLeMtHi", spts(mt["D95"], 3))
S("dcLeFeeSaving", num(100 * (0.0005 - 0.0002), 2))   # taker 0.05 % minus maker 0.02 % on the entry (run_limit_entry.py header, FEES)
mt1 = lv["c0.1_A_strict_maker_taker"]; S("dcLeMtTenthD", spts(mt1["D"], 3)); S("dcLeMtTenthLo", spts(mt1["D5"], 3)); S("dcLeMtTenthHi", spts(mt1["D95"], 3))
fq = lt.filled_primary.astype(bool)
S("dcLeMedFilled", spct(lt.ret[fq].median(), 2)); S("dcLeMedMissed", spct(lt.ret[~fq].median(), 2))
S("dcLePosFilled", pct((lt.ret[fq] > 0).mean(), 0)); S("dcLePosMissed", pct((lt.ret[~fq] > 0).mean(), 0))
S("dcLeAllMean", spct(lt.ret.mean(), 2))
dA = [v["D"] for v in lv.values()]; S("dcLeAnyPos", str(sum(v["D5"] > 0 for v in lv.values()))); S("dcLeAnyNeg", str(sum(v["D95"] < 0 for v in lv.values())))
S("dcLeAnyPosFee", str(sum(v["D5"] > 0 for k, v in lv.items() if "fee0.1" in k))); S("dcLeAnyNegFee", str(sum(v["D95"] < 0 for k, v in lv.items() if "fee0.1" in k)))
S("dcLeNegBoth", str(sum(v["D95"] < 0 for k, v in lv.items() if "_B_" in k)))
rows = []
for c in (0.0, 0.1, 0.25):
    for fb in ("A", "B"):
        for rule in ("strict", "optimistic"):
            a = lv[f"c{c}_{fb}_{rule}_fee0.1"]; m = lv[f"c{c}_{fb}_{rule}_maker_taker"]
            rows.append([f"{c:g}" if (fb, rule) == ("A", "strict") else "", fb if rule == "strict" else "", rule, pct(a["fill"], 0), spct(a["mean"], 3), spts(a["D"], 3), spts(a["D5"], 3), spts(a["D95"], 3), spts(m["D"], 3), spts(m["D5"], 3), spts(m["D95"], 3)])
table("le_variants", rows)
table("le_adverse", [[f"{c:g}", pct(lv[f"c{c}_A_strict_fee0.1"]["fill"], 0), str(int(round(lv[f"c{c}_A_strict_fee0.1"]["fill"] * le["n"]))), spct(lv[f"c{c}_A_strict_fee0.1"]["ret_filled"], 2), spct(lv[f"c{c}_A_strict_fee0.1"]["ret_missed"], 2),
                      spts(lv[f"c{c}_A_strict_fee0.1"]["ret_missed"] - lv[f"c{c}_A_strict_fee0.1"]["ret_filled"], 2)] for c in (0.0, 0.1, 0.25)])
# figure: study net return of filled and missed signals, by c (bars) and at c = 0.1 (histogram)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
with plt.rc_context({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#e6e6e1", "grid.linewidth": 0.5, "axes.edgecolor": "#888", "figure.dpi": 150, "legend.frameon": False}):
    fig, ax = plt.subplots(1, 2, figsize=(6.8, 2.8), gridspec_kw={"width_ratios": [1, 1.25], "wspace": 0.32})
    cs = (0.0, 0.1, 0.25); xx = np.arange(3); w = 0.36
    fl = [100 * lv[f"c{c}_A_strict_fee0.1"]["ret_filled"] for c in cs]; ms = [100 * lv[f"c{c}_A_strict_fee0.1"]["ret_missed"] for c in cs]
    ax[0].bar(xx - w / 2, fl, w, color="#2a6fdb", label="filled"); ax[0].bar(xx + w / 2, ms, w, color="#e8643a", label="missed")
    for i, c in enumerate(cs):
        ax[0].text(i - w / 2, fl[i] + 0.1, f"{fl[i]:.1f}", ha="center", fontsize=7); ax[0].text(i + w / 2, ms[i] + 0.1, f"{ms[i]:.1f}", ha="center", fontsize=7)
    ax[0].set_xticks(xx); ax[0].set_xticklabels([f"c = {c:g}\nfill {100 * lv[f'c{c}_A_strict_fee0.1']['fill']:.0f} %" for c in cs]); ax[0].set_ylabel("mean study net return (%)"); ax[0].set_ylim(0, 6); ax[0].legend(loc="upper left", fontsize=7)
    bins = np.linspace(-25, 40, 66); r = 100 * lt.ret.clip(-25, 40)
    ax[1].hist(r[fq], bins=bins, density=True, alpha=0.6, color="#2a6fdb", label=f"filled (n = {int(fq.sum())})"); ax[1].hist(r[~fq], bins=bins, density=True, alpha=0.6, color="#e8643a", label=f"missed (n = {int((~fq).sum())})")
    ax[1].axvline(100 * lt.ret[fq].median(), color="#2a6fdb", lw=1, ls="--"); ax[1].axvline(100 * lt.ret[~fq].median(), color="#e8643a", lw=1, ls="--")
    ax[1].set_xlabel("study net return of the signal (%)"); ax[1].set_ylabel("density"); ax[1].legend(loc="upper right", fontsize=7); ax[1].set_title("c = 0.1 (dashed: median)", fontsize=8)
    fig.savefig(f"{OUT}/figures/fig_c15.pdf", bbox_inches="tight"); plt.close(fig)

# =====================================================================================================================
# constants written in the scripts or in RESEARCH_LOG.md (parameters, not results)
S("dcAlpha", "0.05")                  # level of every pre-registered one-sided test (frozen_*.json preregistered_verdict, run_*.py headers)
S("dcYLow", "0.5"); S("dcYHigh", "1")  # impact coefficient Y of run_exec_cost.py (keys 'Y=0.5' and 'Y=1.0' of exec_cost.json)
S("dcLogitC", "0.1")                  # logistic C of run_newdata_meta.py and frozen_size.py
S("dcExecRound", "0.2")               # round trip fee of the earlier studies (2 x 0.1 %): gross per trade = net + 0.2 pt (RESEARCH_LOG.md line 1022, estimated)
S("dcMetaCombos", str(len(nm)))       # rule x model x use combinations counted for the DSR
S("dcDrawsShuffle", "2\\,000")        # draws of the random veto / shuffled weights (RESEARCH_LOG.md line 946)
S("dcDrawsBoot", "2\\,000")        # week-block bootstrap resamples of run_limit_entry.py (header: 2000 resamples)
S("dcDrawsRand", "100")               # draws of random features (run_taker.py, run_oi_funding.py)
S("dcRlD", "$-$0.136")                # from RESEARCH_LOG.md line 985 (quant_crypto RL ablation K=1, no result file kept here)
S("dcRlGpu", "99")                    # from RESEARCH_LOG.md line 985 (about 99 h of GPU, estimated)
S("dcRlWeeks", "200")                 # from RESEARCH_LOG.md line 985 (about 200 weeks of trades, estimated)
S("dcTkMismatch", "15\\,000")         # from RESEARCH_LOG.md line 987 (stored volume differs for 1 bar in 15 000)
_t = fo_tilt = oc["tilt"]
S("dcTiltHigh", f"{_t[0]:g}"); S("dcTiltMid", f"{_t[1]:g}"); S("dcTiltLow", f"{_t[2]:g}")

# =====================================================================================================================
# write only the macros used in part_C.tex
txt = open(f"{OUT}/part_C.tex").read() if os.path.exists(f"{OUT}/part_C.tex") else ""
used = set(re.findall(r"\\(dc[A-Za-z]+)", txt))
bad = [k for k in mac if not re.fullmatch(r"dc[A-Za-z]+", k)]
assert not bad, bad
undefined = sorted(used - set(mac))
unused = sorted(set(mac) - used)
with open(f"{OUT}/detail_C_macros.tex", "w") as f:
    f.write("% written by build_detail_C.py: do not edit\n")
    for k in sorted(used & set(mac)): f.write(f"\\newcommand{{\\{k}}}{{{mac[k]}}}\n")
print(f"macros written: {len(used & set(mac))}; defined but unused (not written): {len(unused)}; used but undefined: {len(undefined)}")
if undefined: print("UNDEFINED:", " ".join(undefined))
if os.environ.get("DC_DUMP"):
    with open(os.environ["DC_DUMP"], "w") as f:
        for k in sorted(mac): f.write(f"{k} = {mac[k]}\n")
