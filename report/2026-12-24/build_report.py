"""Numbers script of the 2026-12-24 report: computes every number quoted in the text and writes
mad_btc_macros.tex (\\newcommand), small tables (tab_*.tex) and the figures (figures/*.pdf).
Reads only files that already exist (src/meta_labeling/results/*, report/2026-10-25/tables/*): it reads no new data and adds no trial.
Run from the repository root:  .venv/bin/python report/2026-12-24/build_report.py
"""
import json, os
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates, matplotlib.ticker

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
R = f"{ROOT}/src/meta_labeling/results"
OUT = f"{ROOT}/report/2026-12-24"
FIG = f"{OUT}/figures"
os.makedirs(FIG, exist_ok=True)
J = lambda n: json.load(open(f"{R}/{n}.json"))
mac = {}

# ---------- helpers ---------------------------------------------------------------------------------------------
def tex(s): return s.replace("%", "\\%")
def pct(x, d=1): return (f"{100 * x:.{d}f}").replace("-", "$-$") + "\\,\\%"
def pc(x, d=0): return pct(x, d)            # alias
def num(x, d=2): return f"{x:.{d}f}".replace("-", "$-$")
def pts(x, d=2): return ("$+$" if x >= 0 else "$-$") + f"{100 * abs(x):.{d}f}"
def setm(name, val): mac[name] = val

def stats(r, B=365):
    r = r.dropna(); nz = np.flatnonzero(r.values != 0); r = r.iloc[nz[0]:]
    eq = (1 + r).cumprod(); y = (r.index[-1] - r.index[0]).days / 365.25
    return dict(cagr=eq.iloc[-1] ** (1 / y) - 1, vol=r.std() * np.sqrt(B), sharpe=r.mean() / r.std() * np.sqrt(B),
                dd=(eq / eq.cummax() - 1).min(), a=r.index[0], b=r.index[-1], mult=eq.iloc[-1])

# ---------- figure style ----------------------------------------------------------------------------------------
BLUE, ORANGE, GREEN, GRAY, PINK, LGRAY = "#2a6fdb", "#e8643a", "#1b9e77", "#85857f", "#d6609a", "#bdbdb6"
plt.rcParams.update({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#e6e6e1",
                     "grid.linewidth": 0.5, "axes.edgecolor": "#888", "figure.dpi": 150, "legend.frameon": False})
def save(fig, name): fig.savefig(f"{FIG}/{name}.pdf", bbox_inches="tight"); plt.close(fig)

# ======================================================================================================================
# 1. daily series of the 8-coin and 50-coin strategies
C = pd.read_csv(f"{R}/synthesis_series_crypto.csv", index_col=0, parse_dates=True)
fro, gre, btc, ew8 = stats(C.bo_frozen), stats(C.bo_green), stats(C.bh_btc), stats(C.bh_8)
froG, greG = stats(C.bo_frozen_btc50[C.index >= "2021-01-01"]), stats(C.bo_green_btc50[C.index >= "2021-01-01"])
fro21, gre21 = stats(C.bo_frozen[C.index >= "2021-01-01"]), stats(C.bo_green[C.index >= "2021-01-01"])
p_fro, p_gre, p_bh = stats(C.p_bo_frozen), stats(C.p_bo_green), stats(C.p_bh)
p_froG = stats(C.p_bo_frozen_btc50)
for k, s in (("fro", fro), ("gre", gre), ("btc", btc), ("ewe", ew8), ("pfro", p_fro), ("pgre", p_gre), ("pbh", p_bh)):
    setm(k + "Cagr", pct(s["cagr"])); setm(k + "Sharpe", num(s["sharpe"])); setm(k + "DD", pct(s["dd"], 0)); setm(k + "Vol", pct(s["vol"], 0))
setm("froMult", num(fro["mult"], 1)); setm("btcMult", num(btc["mult"], 1))
setm("froStart", f"{fro['a']:%B %Y}"); setm("seriesEnd", f"{fro['b']:%d %B %Y}".lstrip("0"))
setm("froGateSharpe", num(froG["sharpe"])); setm("froTwentyOneSharpe", num(fro21["sharpe"])); setm("froGateDD", pct(froG["dd"], 0))
setm("greGateSharpe", num(greG["sharpe"])); setm("greTwentyOneSharpe", num(gre21["sharpe"]))
# control at the same risk: BTC buy-and-hold scaled to the volatility of the frozen rule (constant weight)
ctl = C.bh_btc * (fro["vol"] / btc["vol"]); ctlS = stats(ctl)
setm("ctlWeight", pct(fro["vol"] / btc["vol"], 0)); setm("ctlCagr", pct(ctlS["cagr"])); setm("ctlDD", pct(ctlS["dd"], 0)); setm("ctlSharpe", num(ctlS["sharpe"]))
# first-half / second-half Sharpe of the frozen rule (stability)
mid = fro["a"] + (fro["b"] - fro["a"]) / 2
h1, h2 = stats(C.bo_frozen[C.index <= mid]), stats(C.bo_frozen[C.index > mid])
setm("froHalfOne", num(h1["sharpe"])); setm("froHalfTwo", num(h2["sharpe"]))
yr = lambda r: (1 + r).groupby(r.index.year).prod() - 1
Yf, Yc, Yb = yr(C.bo_frozen.loc["2019":]), yr(ctl.loc["2019":]), yr(C.bh_btc.loc["2019":])
setm("froYearsPos", str(int((Yf.iloc[:-1] > 0).sum()))); setm("froYearsAll", str(len(Yf) - 1)); setm("froWorstYear", pct(Yf.iloc[:-1].min(), 0))
setm("btcYearsPos", str(int((Yb.iloc[:-1] > 0).sum()))); setm("btcWorstYear", pct(Yb.iloc[:-1].min(), 0))

# ======================================================================================================================
# 2. frozen-rule baselines and forward scores (frozen_*.json)
fb, fg, fs, fv, fo = J("frozen_breakout"), J("frozen_gate"), J("frozen_size"), J("frozen_size_vol"), J("frozen_size_oi")
b1 = fb["baselines"]["dev_before_2026-02-28"]
setm("devN", str(b1["n"])); setm("devMean", pct(b1["mean_net"], 2)); setm("devWin", pct(b1["win"], 0)); setm("devBootFive", pct(b1["boot5"], 1))
g = fg["baselines"]["since_2021"]
setm("gateKept", str(g["n_kept"])); setm("gateAll", str(g["n_all"])); setm("gateMeanKept", pct(g["mean_kept"], 2)); setm("gateMeanVeto", pct(g["mean_vetoed"], 2))
s1 = fs["baselines"]["walk_forward_2022_2026_logit_prop"]
setm("sizeN", f"{s1['n']:,}".replace(",", "\\,")); setm("sizeSharpeEqual", num(s1["sharpe_all"])); setm("sizeSharpeModel", num(s1["sharpe_size"]))
setm("sizeGain", num(100 * s1["gain_per_trade"])); setm("sizePWeek", num(s1["p_week"], 3)); setm("sizeCorr", num(s1["corr"]))
s2 = fv["baselines"]["walk_forward_2022_2026"]
setm("volNtrades", f"{s2['n']:,}".replace(",", "\\,")); setm("volSharpeEqual", num(s2["sharpe_equal"])); setm("volSharpeBoth", num(s2["sharpe_both"])); setm("volSharpeModel", num(s2["sharpe_model"]))
setm("volGainBoth", num(100 * s2["gain_both"])); setm("volGainModel", num(100 * s2["gain_model"])); setm("volBootBoth", num(100 * s2["boot5_both"])); setm("volPWeek", num(s2["p_week_both"], 3))
s3 = fo["baselines"]["walk_forward_2023_2026_events_with_open_interest"]
setm("oiN", f"{s3['n']:,}".replace(",", "\\,")); setm("oiSharpeEqual", num(s3["sharpe_equal"])); setm("oiSharpeVol", num(s3["sharpe_vol"])); setm("oiSharpeOI", num(s3["sharpe_oi_walkforward_cuts"]))
setm("oiGainVol", num(100 * s3["gain_vol"])); setm("oiGainOI", num(100 * s3["gain_oi_walkforward_cuts"])); setm("oiPWeek", num(s3["p_week_oi"], 3)); setm("oiBootFive", num(100 * s3["boot5_oi"]))
setm("freezeStamp", "23 December 2026, 16:00"); setm("gateFreezeStamp", "14 December 2026, 16:00"); setm("breakoutFreezeStamp", "25 October 2026, 20:00")
setm("forwardNeeded", "200"); setm("forwardGateNeeded", "100")
hist = {n: pd.read_csv(f"{R}/{n}.csv") for n in ("frozen_size_history", "frozen_size_vol_history", "frozen_size_oi_history")}
setm("forwardNow", str(int(hist["frozen_size_history"].n.iloc[-1])))
setm("forwardAsof", str(hist["frozen_size_history"]["asof"].iloc[-1]))
fbh = pd.read_csv(f"{R}/frozen_breakout_history.csv")      # read only
setm("forwardBreakoutNow", str(int(fbh.n.iloc[-1])))
fbl = fbh.iloc[-1]; setm("forwardBreakoutMean", pct(fbl.mean_net, 2) if fbl.n else "none")
fgh = pd.read_csv(f"{R}/frozen_gate_history.csv").iloc[-1]; setm("forwardGateNow", str(int(fgh.n_kept))); setm("forwardGateVetoed", str(int(fgh.n_vetoed)))
fp = J("frozen_pit"); fph = pd.read_csv(f"{R}/frozen_pit_history.csv").iloc[-1]
setm("pitFreezeStamp", f"{pd.Timestamp(fp['freeze_ts']):%d %B %Y, %H:%M}".lstrip("0")); setm("forwardPitNow", str(int(fph.n))); setm("forwardPitNeeded", str(fp["preregistered_verdict"]["min_forward_trades"]) if "min_forward_trades" in fp["preregistered_verdict"] else "200")
for key, w in (("", "pit_study_2020-02_to_2026-11"), ("Two", "since_2022"), ("Dec", "seen_2026-12-01_to_freeze")):
    b = fp["baselines"][w]; setm(f"fpit{key}N", f"{b['n']:,}".replace(",", "\\,")); setm(f"fpit{key}Mean", pct(b["mean_net"], 2)); setm(f"fpit{key}Boot", pct(b["boot5"], 2))
    setm(f"fpit{key}Coins", str(b["coins"])); setm(f"fpit{key}P", num(b["p_random"], 3))
b = fp["baselines"]["pit_study_2020-02_to_2026-11"]; setm("fpitKept", f"{b['n_kept']:,}".replace(",", "\\,")); setm("fpitMeanKept", pct(b["mean_kept"], 2)); setm("fpitMeanVeto", pct(b["mean_vetoed"], 2))
FS = pd.read_csv(f"{R}/forward_summary.csv", header=None, names=["run", "rule", "score", "verdict"])
mk = FS[FS.rule == "market"].iloc[-1].score; import re as _re
setm("fwdBtcFall", pct(-float(_re.search(r"BTC (-?[0-9.]+)%", mk).group(1)) / 100, 1)); setm("fwdBtcAbove", _re.search(r"on ([0-9]+)% of", mk).group(1) + "\\,\\%")
setm("fwdLastRun", FS.run.iloc[-1].replace("T", ", "))

# ======================================================================================================================
# 3. walk-forward optimisation
W12 = pd.read_csv(f"{R}/walkforward_grid12_yearly.csv", index_col=0); W96 = pd.read_csv(f"{R}/walkforward_grid96_yearly.csv", index_col=0)
a, b = W12.loc["walk-forward (selected)"], W96.loc["walk-forward (selected)"]
setm("wfoTwelveSharpe", num(a.sharpe)); setm("wfoTwelveDSR", num(a.dsr_12)); setm("wfoTwelveCagr", pct(a.ann, 1)); setm("wfoTwelveDD", pct(a.maxdd, 0)); setm("wfoTwelveExpo", pct(a.expo, 0))
setm("wfoNinetySixSharpe", num(b.sharpe)); setm("wfoNinetySixDSR", num(b.dsr_96)); setm("wfoNinetySixCagr", pct(b.ann, 1)); setm("wfoNinetySixDD", pct(b.maxdd, 0))
bhs = W12.loc["buy & hold 8 coins"]; bhx = W12.loc["buy & hold x exposure of WF"]
setm("wfoBHSharpe", num(bhs.sharpe)); setm("wfoBHDD", pct(bhs.maxdd, 0)); setm("wfoBHCagr", pct(bhs.ann, 1))
setm("wfoCtlCagr", pct(bhx.ann, 1)); setm("wfoCtlDD", pct(bhx.maxdd, 0))
setm("froExpo", pct(W12.loc["frozen rule fixed (k12 H24 vol)"].expo, 0)); setm("greExpo", pct(W12.loc["green rule fixed (k12 H24 no vol)"].expo, 0))
gf = W12.loc["green rule fixed (k12 H24 no vol)"]; setm("wfoHindsightSharpe", num(gf.sharpe))
WS = pd.read_csv(f"{R}/wfo_series.csv", index_col=0, parse_dates=True)

# ======================================================================================================================
# 4. gate, 50 coins
ND = pd.read_csv(f"{R}/newdata_summary.csv"); MS = pd.read_csv(f"{R}/market_state_wf.csv")
nd = lambda rule, v: ND[(ND.rule == rule) & (ND.variant == v)].iloc[0]
setm("ndGreenN", f"{int(nd('green', 'breakout, no gate').n):,}".replace(",", "\\,")); setm("ndGreenSharpe", num(nd("green", "breakout, no gate").sharpe)); setm("ndGreenGate", num(nd("green", "fixed btc50-on").sharpe))
setm("ndGreenChosen", num(nd("green", "gate chosen each year from earlier data").sharpe))
setm("ndFrozenSharpe", num(nd("frozen", "breakout, no gate").sharpe)); setm("ndFrozenGate", num(nd("frozen", "fixed btc50-on").sharpe)); setm("ndFrozenChosen", num(nd("frozen", "gate chosen each year from earlier data").sharpe))
ms = lambda rule, v: MS[(MS.rule == rule) & (MS.variant == v)].iloc[0]
setm("msGreenPlain", num(ms("green", "unfiltered").sharpe)); setm("msFrozenPlain", num(ms("frozen", "unfiltered").sharpe))
setm("msGreenChosen", num(ms("green", "WF-selected gate").sharpe)); setm("msFrozenChosen", num(ms("frozen", "WF-selected gate").sharpe))
setm("msGreenFixed", num(ms("green", "fixed btc50-on (2021+)").sharpe)); setm("msFrozenFixed", num(ms("frozen", "fixed btc50-on (2021+)").sharpe))
setm("gateSharpeGain", num(ms("green", "fixed btc50-on (2021+)").sharpe - 0, 2))
fund = pd.read_csv(f"{R}/newdata_summary_funding.csv"); fnd = fund[(fund.rule == "green") & (fund.variant.str.contains("no gate"))].iloc[0]
setm("ndFundingSharpe", num(fnd.sharpe))

# ======================================================================================================================
# 5. machine learning on MAD, other asset classes, long-horizon trend
P = pd.read_csv(f"{R}/results_pooled.csv"); O = pd.read_csv(f"{R}/otherassets_summary.csv")
setm("mlCells", str(len(P))); setm("mlSignificant", str(int((P.p_perm < 0.05).sum()))); setm("mlBestDSR", num(P.dsr.max()))
setm("oaCells", str(len(O))); setm("oaPermSig", str(int((O.p_perm < 0.05).sum()))); setm("oaSharpeSig", str(int((O.p_sharpe < 0.05).sum())))
setm("oaAssets", "75")
T = pd.read_csv(f"{R}/tsmom_summary.csv"); Tc = pd.read_csv(f"{R}/tsmom_crypto_summary.csv")
t75 = T[(T.group == "ALL 75") & (T.sig == "ts252") & (T.side == "long")]
t75 = t75.iloc[0]
setm("tsSharpe", num(t75.sharpe)); setm("tsBench", num(t75.bench_sharpe)); setm("tsDD", pct(t75.dd, 0)); setm("tsBenchDD", pct(t75.bench_dd, 0)); setm("tsPMean", num(t75.p_mean, 2))
mad_all = stats(C.mad_all_ens); setm("madCagr", pct(mad_all["cagr"])); setm("madSharpe", num(mad_all["sharpe"])); setm("madDD", pct(mad_all["dd"], 0))
E = pd.read_csv(f"{R}/ensemble_series.csv", index_col=0, parse_dates=True)
setm("madWfSharpe", num(stats((1 + E["all-trades ensemble"]).groupby(E.index.floor("D")).prod() - 1)["sharpe"]))
ra = pd.read_csv(f"{R}/ensemble_pooled.csv");

# ======================================================================================================================
# 6. sizing: controls, extra information
vs = J("volsize")["rows"]
setm("volOnlySharpe", num(vs["vol"]["sharpe"])); setm("volOnlyGain", num(100 * vs["vol"]["gain_per_trade"])); setm("volOnlyPWeek", num(vs["vol"]["p_week"], 3))
setm("modelOnlySharpe", num(vs["model"]["sharpe"])); setm("modelOnlyGain", num(100 * vs["model"]["gain_per_trade"])); setm("modelOnlyPWeek", num(vs["model"]["p_week"], 3))
setm("bothSharpe", num(vs["both"]["sharpe"])); setm("bothGain", num(100 * vs["both"]["gain_per_trade"])); setm("bothPWeek", num(vs["both"]["p_week"], 3))
setm("equalSharpeCost", num(vs["equal"]["sharpe_cost_Y1.0"])); setm("bothSharpeCost", num(vs["both"]["sharpe_cost_Y1.0"]))
tk, of, of_t = J("taker"), J("oi_funding"), J("oi_funding")["tilt"]
rows_t, rows_o = tk["rows"], of["rows"]
base_t = rows_t["model_base"]["gain_per_trade"]; base_o = rows_o["model_base"]["gain_per_trade"]
d_taker = rows_t["model_taker"]["gain_per_trade"] - base_t
d_fund = rows_o["model_fund"]["gain_per_trade"] - base_o
oi_key = ["model_oi"]
six_key = ["model_both"]
d_oi = rows_o[oi_key[0]]["gain_per_trade"] - base_o if oi_key else np.nan
d_six = rows_o[six_key[0]]["gain_per_trade"] - base_o if six_key else np.nan
setm("takerDGain", pts(d_taker)); setm("fundDGain", pts(d_fund)); setm("oiDGain", pts(d_oi)); setm("sixDGain", pts(d_six))
setm("randSd", num(100 * of["random"]["r3"]["model_sd"])); setm("randSdT", num(100 * tk["random_control"]["model_dgain_sd"]))
setm("tiltGainOI", num(100 * of_t["both"]["gain_per_trade"])); setm("tiltDGain", num(100 * of_t["both"]["dgain_vs_base"])); setm("tiltDBoot", num(100 * of_t["both"]["dgain_boot5"])); setm("tiltDP", num(of_t["both"]["dgain_p_week"], 2))
oo = J("oi_oos"); setm("oosN", str(oo["n"])); setm("oosAll", str(oo["n_events_total"])); setm("oosRho", num(oo["rho"], 3)); setm("oosPRho", num(oo["p_rho"], 2))
setm("oosGain", num(100 * oo["gain"])); setm("oosBoot", num(100 * oo["boot5"])); setm("oosPWeek", num(oo["p_week"], 2)); setm("oosPShuffle", num(oo["p_shuffle"], 2))
setm("oosFirst", f"{pd.Timestamp(oo['first']):%B %Y}"); setm("oosLast", f"{pd.Timestamp(oo['last']):%B %Y}")
tert = oo["terciles"]; setm("oosTercLow", pct(tert["0"]["mean_ret"], 1)); setm("oosTercMid", pct(tert["1"]["mean_ret"], 1)); setm("oosTercHigh", pct(tert["2"]["mean_ret"], 1))
setm("oiRhoFifty", num(of["univariate"]["oi_chg6"]["rho"], 2))
tt = J("toptrader"); setm("ttN", str(tt["features"]["ta_lvl"]["n"]))
setm("ttRhoMax", num(max(abs(v["rho"]) for v in tt["features"].values()), 2)); setm("ttPMin", num(min(v["p"] for v in tt["features"].values()), 2))
setm("ttFeatures", str(len(tt["features"])))

# ======================================================================================================================
# 7. execution cost
ex = J("exec_cost"); sc = ex["scenarios_since2022"]
setm("exBase", num(ex["base_since2022"]["sharpe"])); setm("exBaseTrade", pct(ex["base_since2022"]["mean_trade"], 2)); setm("exBaseCagr", pct(ex["base_since2022"]["ann"], 1))
setm("exGrossTrade", pct(ex["base_since2022"]["mean_trade"] + 0.002, 2))
setm("exSpreadLat", num(sc["spread + latency 5 min"]["sharpe"])); setm("exSpreadLatCost", num(100 * sc["spread + latency 5 min"]["mean_cost_side"], 2))
setm("exFlatTwenty", num(sc["flat +0.10 % / side"]["sharpe"])); setm("exFlatThirty", num(sc["flat +0.20 % / side"]["sharpe"]))
setm("exFlatTwentyTrade", pct(sc["flat +0.10 % / side"]["mean_trade"], 2)); setm("exFlatThirtyTrade", pct(sc["flat +0.20 % / side"]["mean_trade"], 2))
setm("exFlatOne", num(sc["flat +1.00 % / side"]["sharpe"]))
alls = lambda Y, Q: sc[f"all: spread+lat5+impact Y={Y} Q=${Q:,}"]
setm("exTenKLow", num(alls(1.0, 10_000)["sharpe"])); setm("exTenKHigh", num(alls(0.5, 10_000)["sharpe"]))
setm("exHundredKLow", num(alls(1.0, 100_000)["sharpe"])); setm("exHundredKHigh", num(alls(0.5, 100_000)["sharpe"]))
setm("exMillionLow", num(alls(1.0, 1_000_000)["sharpe"])); setm("exMillionHigh", num(alls(0.5, 1_000_000)["sharpe"]))
setm("exTenMLow", num(alls(1.0, 10_000_000)["sharpe"])); setm("exTenMHigh", num(alls(0.5, 10_000_000)["sharpe"]))
adv = ex["by_adv_tercile_since2022"]
setm("exTercLow", pct(adv["low"]["mean_ret"], 1)); setm("exTercMid", pct(adv["mid"]["mean_ret"], 1)); setm("exTercHigh", pct(adv["high"]["mean_ret"], 1))
setm("exAdvLow", f"{adv['low']['adv_median_usd'] / 1e6:.0f}")
setm("exSpreadIn", pct(ex["measured"]["in_spread"]["mean"], 2)); setm("exSpreadOut", pct(ex["measured"]["out_spread"]["mean"], 2))
tr = pd.read_csv(f"{R}/exec_cost_trades.csv"); setm("exTrades", f"{len(tr):,}".replace(",", "\\,")); setm("exDownloads", f"{2 * len(tr):,}".replace(",", "\\,"))

# ======================================================================================================================
# 8. counts
setm("nCoinsMain", "8"); setm("nCoinsNew", "50")
ev = pd.read_csv(f"{R}/exec_cost_trades.csv"); setm("nEventsFifty", f"{len(ev):,}".replace(",", "\\,"))

# ======================================================================================================================
# FIGURES
# ---- fig_mad: where MAD stands -----------------------------------------------------------------------------------
fig, ax = plt.subplots(1, 2, figsize=(6.5, 2.5))
ax[0].hist(O.p_perm.values, bins=np.linspace(0, 1, 11), color=LGRAY, edgecolor="white")
ax[0].axhline(len(O) / 10, color=GRAY, ls="--", lw=0.8); ax[0].axvline(0.05, color=ORANGE, lw=1.2)
ax[0].text(0.07, ax[0].get_ylim()[1] * 0.92, "p = 0.05", color="#333", fontsize=7); ax[0].text(0.55, len(O) / 10 + 1.5, "uniform: no skill", color="#333", fontsize=7)
ax[0].set_xlabel("p-value against shifted signals"); ax[0].set_ylabel(f"cells (of {len(O)})"); ax[0].set_title("MAD on 35 ETFs and 40 futures", fontsize=8, loc="left")
d = np.sort(P.dsr.values)[::-1]
ax[1].scatter(range(len(d)), d, s=14, color=BLUE, zorder=3); ax[1].axhline(0.95, color=ORANGE, lw=1.2)
ax[1].text(len(d) * 0.45, 0.965, "DSR 0.95 (needed)", color="#333", fontsize=7); ax[1].set_ylim(0, 1.05)
ax[1].set_xlabel("meta-labeling cell, sorted"); ax[1].set_ylabel("deflated Sharpe ratio"); ax[1].set_title("Model filter on MAD trades, 5 coins", fontsize=8, loc="left")
save(fig, "fig_mad")

# ---- fig_finance: growth of 1, drawdown, calendar years ---------------------------------------------------------
s0 = pd.Timestamp("2019-01-01")
fr, cl, bt = C.bo_frozen[C.index >= s0], ctl[ctl.index >= s0], C.bh_btc[C.index >= s0]
fig = plt.figure(figsize=(6.5, 6.6)); gs = fig.add_gridspec(3, 1, height_ratios=[1.5, 0.9, 1.0], hspace=0.38)
ax1, ax2, ax3 = (fig.add_subplot(gs[i]) for i in range(3))
for r, c, lw, ls, lab in ((bt, GRAY, 1.1, "--", "BTC buy-and-hold"), (cl, ORANGE, 1.3, "-", f"BTC at the same risk ({100 * fro['vol'] / btc['vol']:.0f} % weight)"), (fr, BLUE, 1.6, "-", "Frozen breakout, 8 coins")):
    eq = (1 + r).cumprod(); ax1.plot(eq.index, eq, color=c, lw=lw, ls=ls, label=lab)
    ax2.plot(eq.index, eq / eq.cummax() - 1, color=c, lw=lw, ls=ls)
ax1.set_yscale("log"); ax1.set_ylabel("growth of 1 (log)"); ax1.legend(loc="upper left", fontsize=7)
ax1.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}")); ax1.set_yticks([0.5, 1, 2, 5, 10])
ax2.set_ylabel("fall from the peak"); ax2.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=0))
Y = pd.DataFrame({"BTC buy-and-hold": yr(bt), "BTC, same risk": yr(cl), "Frozen breakout": yr(fr)}); Y = Y[Y.index <= 2026]
w = 0.27
for i, (c, col) in enumerate(zip(Y.columns, (GRAY, ORANGE, BLUE))):
    ax3.bar(np.arange(len(Y)) + (i - 1) * w, Y[c].values, w, color=col, edgecolor="white", linewidth=0.5)
ax3.set_xticks(range(len(Y))); ax3.set_xticklabels([f"{y}" if y < 2026 else "2026*" for y in Y.index]); ax3.axhline(0, color="#555", lw=0.6)
ax3.set_ylabel("return of the year"); ax3.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=0))
ax3.text(0.99, 0.97, "* to 14 December", transform=ax3.transAxes, ha="right", va="top", fontsize=7, color="#444")
save(fig, "fig_finance")

# ---- fig_wfo ---------------------------------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(6.5, 3.0))
spec = (("bh", GRAY, "--", 1.0, "BTC and 7 coins, buy-and-hold"), ("bh_scaled", ORANGE, "-", 1.2, "Buy-and-hold at the exposure of the 12-variant rule"),
        ("wfo96", PINK, "-", 1.4, "Walk-forward, 96 variants"), ("wfo12", BLUE, "-", 1.7, "Walk-forward, 12 variants"), ("green_fixed", GREEN, ":", 1.3, "Fixed variant picked in hindsight"))
for k, c, ls, lw, lab in spec:
    eq = (1 + WS[k]).cumprod(); ax.plot(eq.index, eq, color=c, ls=ls, lw=lw, label=lab)
ax.set_yscale("log"); ax.set_yticks([1, 2, 5, 10, 20]); ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
ax.set_ylabel("growth of 1 (log)"); ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=2, fontsize=7)
save(fig, "fig_wfo")

# ---- fig_gate ---------------------------------------------------------------------------------------------------
fig, ax = plt.subplots(1, 2, figsize=(6.5, 2.7), gridspec_kw=dict(width_ratios=[1.25, 1]))
labs = [("No gate", "breakout, no gate"), ("BTC > 50-day mean", "fixed btc50-on"), ("BTC > 200-day mean", "fixed btc200-on"), ("Share of coins up", "fixed breadth-on"), ("Own 200-day mean", "fixed own200-on"), ("Chosen each year", "gate chosen each year from earlier data")]
v = [nd("frozen", k).sharpe for _, k in labs][::-1]; cols = [ORANGE if "Chosen" in l else (GRAY if l == "No gate" else BLUE) for l, _ in labs][::-1]
ax[0].barh([l for l, _ in labs][::-1], v, color=cols, height=0.62); ax[0].set_xlim(0, 2)
for i, x in enumerate(v): ax[0].text(x + 0.03, i, f"{x:.2f}", va="center", fontsize=7)
ax[0].set_title("50 other coins, frozen rule", fontsize=8, loc="left"); ax[0].set_xlabel("Sharpe ratio, 4 hours")
labs2 = [("No gate", "unfiltered"), ("BTC > 50-day,\nfixed after the fact", "fixed btc50-on (2021+)"), ("Chosen each year", "WF-selected gate")]
v2 = [ms("frozen", k).sharpe for _, k in labs2][::-1]; cols2 = [ORANGE, BLUE, GRAY]
ax[1].barh([l for l, _ in labs2][::-1], v2, color=cols2, height=0.55); ax[1].set_xlim(0, 2)
for i, x in enumerate(v2): ax[1].text(x + 0.03, i, f"{x:.2f}", va="center", fontsize=7)
ax[1].set_title("8 coins, frozen rule", fontsize=8, loc="left"); ax[1].set_xlabel("Sharpe ratio, 4 hours")
fig.tight_layout(); save(fig, "fig_gate")

# ---- fig_size: Sharpe of the three rules, and the added information ----------------------------------------------
fig, ax = plt.subplots(1, 2, figsize=(6.5, 2.7), gridspec_kw=dict(width_ratios=[1, 1.15]))
names = ["Rule 1\nmodel", "Rule 2\nmodel x vol.", "Rule 3\n+ open interest"]
eq_ = [s1["sharpe_all"], s2["sharpe_equal"], s3["sharpe_equal"]]; rl_ = [s1["sharpe_size"], s2["sharpe_both"], s3["sharpe_oi_walkforward_cuts"]]
x = np.arange(3)
ax[0].bar(x - 0.19, eq_, 0.36, color=GRAY, label="equal weights"); ax[0].bar(x + 0.19, rl_, 0.36, color=BLUE, label="sized")
for i in range(3): ax[0].text(x[i] + 0.19, rl_[i] + 0.02, f"{rl_[i]:.2f}", ha="center", fontsize=7); ax[0].text(x[i] - 0.19, eq_[i] + 0.02, f"{eq_[i]:.2f}", ha="center", fontsize=7)
ax[0].set_xticks(x); ax[0].set_xticklabels(names, fontsize=7); ax[0].set_ylim(0, 1.7); ax[0].set_ylabel("Sharpe ratio, 4 hours"); ax[0].legend(loc="upper center", ncol=2, fontsize=7)
ax[0].set_title("Walk-forward, in sample for the rule", fontsize=8, loc="left")
lab = ["Taker volume\n(3 features)", "Funding\n(3 features)", "Open interest\n(3 features)", "Funding and OI\n(6 features)"]
dv = [100 * d_taker, 100 * d_fund, 100 * d_oi, 100 * d_six]; sd = 100 * of["random"]["r3"]["model_sd"]
y = np.arange(4)[::-1]
ax[1].axvspan(-2 * sd, 2 * sd, color="#e6e6e1", zorder=0); ax[1].axvline(0, color="#555", lw=0.7)
ax[1].scatter(dv, y, color=BLUE, s=22, zorder=3); ax[1].set_yticks(y); ax[1].set_yticklabels(lab, fontsize=7); ax[1].set_xlim(-0.12, 0.12)
ax[1].set_xlabel("change in gain per trade (points)"); ax[1].set_title("Added inputs vs. random inputs (grey band)", fontsize=8, loc="left")
fig.tight_layout(); save(fig, "fig_size")

# ---- fig_exec ------------------------------------------------------------------------------------------------------
Q = [10_000, 100_000, 1_000_000, 10_000_000]
fig, ax = plt.subplots(figsize=(6.5, 2.7))
for Yc_, c, lab in ((0.5, BLUE, "impact coefficient 0.5"), (1.0, ORANGE, "impact coefficient 1.0 (conservative)")):
    ax.plot(Q, [alls(Yc_, q)["sharpe"] for q in Q], marker="o", color=c, lw=1.5, ms=4, label=lab)
ax.axhline(ex["base_since2022"]["sharpe"], color=GRAY, ls="--", lw=1); ax.text(10_500, ex["base_since2022"]["sharpe"] + 0.03, "earlier studies: 0.1 % per side only", fontsize=7, color="#333")
ax.axhline(0, color="#555", lw=0.6); ax.set_xscale("log"); ax.set_xticks(Q); ax.set_xticklabels(["$10k\n(capital $0.5M)", "$100k\n($5M)", "$1M\n($50M)", "$10M\n($500M)"])
ax.set_xlabel("size of one trade"); ax.set_ylabel("Sharpe ratio, 4 hours"); ax.legend(loc="lower left", fontsize=7); ax.set_ylim(-0.7, 1.3)
save(fig, "fig_exec")


# ---- toy drawings (invented data, marked as such in the report) -------------------------------------------------------
def toyfig(w=3.0, h=1.6):
    f, a = plt.subplots(figsize=(w, h)); a.set_xticks([]); a.set_yticks([]); a.grid(False)
    for sp in ("left", "bottom"): a.spines[sp].set_color("#888")
    return f, a
rng = np.random.default_rng(3)
# MAD: price, fast and slow average, long when fast > slow
f, a = toyfig(); x = np.arange(80); pr = 100 + np.cumsum(np.r_[rng.normal(0, 0.6, 30), rng.normal(0.9, 0.6, 20), rng.normal(-0.9, 0.6, 30)])
fast = pd.Series(pr).ewm(span=5).mean(); slow = pd.Series(pr).ewm(span=20).mean()
a.plot(x, pr, color=LGRAY, lw=1); a.plot(x, fast, color=BLUE, lw=1.4); a.plot(x, slow, color=ORANGE, lw=1.4)
a.text(1, pr.max(), "price", fontsize=7, color="#555", va="top"); a.text(62, fast.iloc[62] + 4, "fast", fontsize=7, color=BLUE); a.text(62, slow.iloc[62] - 6, "slow", fontsize=7, color=ORANGE)
save(f, "toy_mad")
# breakout: price, entry on a first cross, hold 24 bars
f, a = toyfig(); x = np.arange(70); pr = 100 + np.cumsum(np.r_[rng.normal(0, 0.4, 30), [2.2, 2.5, 2.0], rng.normal(0.1, 0.5, 37)])
a.plot(x, pr, color=GRAY, lw=1.2); a.axvspan(33, 57, color=BLUE, alpha=0.12); a.scatter([33], [pr[33]], color=BLUE, zorder=3, s=22); a.scatter([57], [pr[57]], color=ORANGE, zorder=3, s=22)
a.text(33, pr[33] - 4.5, "entry", fontsize=7, color=BLUE, ha="center"); a.text(57, pr[57] - 4.5, "exit", fontsize=7, color=ORANGE, ha="center"); a.text(45, pr.max(), "held 24 bars", fontsize=7, color="#555", ha="center", va="top")
a.annotate("sharp rise,\nbig volume", xy=(31, pr[31]), xytext=(4, pr.max() - 1), fontsize=7, color="#555", arrowprops=dict(arrowstyle="->", color="#555", lw=0.6), va="top")
save(f, "toy_breakout")
# walk-forward timeline
f, a = toyfig(3.0, 1.5); a.set_xlim(0, 10); a.set_ylim(-0.5, 3.4)
for i, y_ in enumerate((2.6, 1.6, 0.6)):
    a.barh(y_, 3 + 2 * i, left=0, height=0.55, color=LGRAY); a.barh(y_, 1.6, left=3 + 2 * i, height=0.55, color=BLUE)
    a.text(0.1, y_, "choose variant", fontsize=6.5, va="center", color="#333"); a.text(3.1 + 2 * i, y_, "trade", fontsize=6.5, va="center", color="white")
a.set_xlabel("time", fontsize=7)
save(f, "toy_wfo")
# gate: price above / below its slow average
f, a = toyfig(); x = np.arange(80); pr = 100 + np.cumsum(np.r_[rng.normal(0.5, 0.7, 30), rng.normal(-0.7, 0.7, 25), rng.normal(0.6, 0.7, 25)])
sl = pd.Series(pr).rolling(20, min_periods=1).mean()
a.plot(x, pr, color=GRAY, lw=1.1); a.plot(x, sl, color=ORANGE, lw=1.4); on = pr > sl.values
a.fill_between(x, pr.min() - 3, pr.min() - 1, where=on, color=BLUE, alpha=0.6, step="mid"); a.text(2, pr.min() + 0.2, "gate on", fontsize=7, color=BLUE, va="bottom")
a.text(30, sl.iloc[30] + 8, "50-day mean", fontsize=7, color=ORANGE)
save(f, "toy_gate")
# sizing: bars of weights on four trades
f, a = toyfig(3.0, 1.5); wv = [0.4, 1.0, 1.6, 0.9]; rv = [-2, 1, 5, 2]
a.bar(np.arange(4) - 0.18, wv, 0.34, color=BLUE); a.bar(np.arange(4) + 0.18, np.array(rv) / 3, 0.34, color=LGRAY); a.axhline(0, color="#555", lw=0.6)
a.text(-0.3, 1.85, "blue: weight w, grey: return", fontsize=6.5, color="#333"); a.set_ylim(-0.9, 2.0)
for i in range(4): a.text(i, -0.8, f"trade {i + 1}", fontsize=6.5, ha="center", color="#333")
save(f, "toy_size")
# cost: price path, order fills above the quote
f, a = toyfig(); t = np.linspace(0, 1, 40); a.step(t, 100 + np.r_[0, np.cumsum(rng.normal(0, 0.05, 39))], color=GRAY, lw=1)
a.axhline(100, color=BLUE, lw=1.2); a.axhline(100.35, color=ORANGE, lw=1.2, ls="--"); a.text(0.02, 100.05, "price at the open", fontsize=7, color=BLUE); a.text(0.02, 100.4, "price paid (spread, delay, impact)", fontsize=7, color=ORANGE)
a.annotate("", xy=(0.93, 100.33), xytext=(0.93, 100.02), arrowprops=dict(arrowstyle="<->", color="#333", lw=0.7)); a.text(0.86, 100.17, "cost", fontsize=7, ha="right", color="#333")
save(f, "toy_cost")

# ======================================================================================================================
# small tables
def table(name, rows):
    open(f"{OUT}/tables/{name}.tex", "w").write("".join(" & ".join(map(str, r)) + "\\\\\n" for r in rows))
table("tab_freezes", [
    ["1. Breakout rule (8 coins)", "25 Oct 2026", f"{mac['forwardBreakoutNow']} / 100", "mean net $>0$, bootstrap 5th pct $>0$, random-entry $p<0.05$"],
    ["2. BTC 50-day gate", "14 Dec 2026", f"{mac['forwardGateNow']} / 100", "kept mean $>0$ and above vetoed mean"],
    ["3. Sizing: model", "23 Dec 2026", f"{mac['forwardNow']} / 200", "gain per trade $>0$, bootstrap 5th pct $>0$, shuffle $p<0.05$"],
    ["4. Sizing: model $\\times$ volatility", "23 Dec 2026", f"{int(hist['frozen_size_vol_history'].n.iloc[-1])} / 200", "as rule 3; volatility kept only if it adds to rule 3"],
    ["5. Sizing: + open-interest tilt", "23 Dec 2026", f"{int(hist['frozen_size_oi_history'].n.iloc[-1])} / 200", "as rule 3; tilt kept only if it adds to rule 4"],
    ["6. Breakout, top 50 point in time", "24 Dec 2026", f"{mac['forwardPitNow']} / 200", "as rule 1, on the coins of the month's top 50"]])

# ---- survivorship-free universe (point-in-time top 50 by volume) -----------------------------------------------------------
PIT = J("pit_universe"); G = {g["group"]: g for g in PIT["groups"]}
p1 = lambda x: pct(x / 100, 1)
setm("pitCoins", str(PIT["coins"])); setm("pitDead", str(PIT["dead"])); setm("pitDataEnd", f"{pd.Timestamp(PIT['data_end']):%B %Y}")
setm("pitAllN", f"{G['ALL']['n']:,}".replace(",", "\\,")); setm("pitAllCoins", str(G["ALL"]["coins"]))
for key, g in (("All", "ALL"), ("Alive", "ALIVE"), ("Dead", "DEAD"), ("New", "NEW coins"), ("Old", "OLD coins"), ("AllTwo", "ALL 2022+"), ("NewTwo", "NEW 2022+")):
    setm(f"pit{key}Mean", p1(G[g]["mean_pct"])); setm(f"pit{key}Low", p1(G[g]["boot5"])); setm(f"pit{key}High", p1(G[g]["boot95"]))
    setm(f"pit{key}N", f"{G[g]['n']:,}".replace(",", "\\,")); setm(f"pit{key}Coins", str(G[g]["coins"]))
setm("pitBias", pts(PIT["bias"]["pts"] / 100, 1)); setm("pitBiasLow", pts(PIT["bias"]["lo"] / 100, 1)); setm("pitBiasHigh", pts(PIT["bias"]["hi"] / 100, 1))
setm("pitGateKept", p1(PIT["gate"]["kept"])); setm("pitGateBlocked", p1(PIT["gate"]["blocked"])); setm("pitGateP", f"{PIT['gate']['p']:.3f}")
setm("pitSharpe", num(PIT["portfolio"]["sharpe"])); setm("pitSharpeTwo", num(PIT["portfolio"]["sharpe22"]))
setm("pitOldNew", pts((G["OLD coins"]["mean_pct"] - G["NEW coins"]["mean_pct"]) / 100, 1))
VWJ = J("pit_volweight"); VWW = VWJ["weightings"]
for key, k in (("Ew", "EW"), ("Vw", "VW"), ("Sq", "SQRT")):
    setm(f"pit{key}Sharpe", num(VWW[k]["sharpe"])); setm(f"pit{key}SharpeTwo", num(VWW[k]["sharpe22"])); setm(f"pit{key}Cagr", pct(VWW[k]["cagr"]))
setm("pitVwDiff", num(VWW["VW"]["diff"])); setm("pitVwDiffLow", num(VWW["VW"]["diff_boot"][0])); setm("pitVwDiffHigh", num(VWW["VW"]["diff_boot"][2]))
setm("pitVwTop", pct(VWW["VW"]["top2_share"], 0)); setm("pitEwTop", pct(VWW["EW"]["top2_share"], 0))
setm("pitRho", num(VWJ["spearman"]["rho"], 2)); setm("pitRhoP", num(VWJ["spearman"]["p"], 2))
FJ = J("pit_funding"); FG = {g["group"]: g for g in FJ["groups"]}
setm("pitFundMean", ("$+$" if FJ["fund"]["mean"] >= 0 else "$-$") + f"{abs(FJ['fund']['mean']):.2f}")
setm("pitFundMedian", ("$+$" if FJ["fund"]["median"] >= 0 else "$-$") + f"{abs(FJ['fund']['median']):.2f}")
setm("pitFundPos", pct(FJ["fund"]["pos"], 0)); setm("pitFundMissing", str(FJ["missing"]))
setm("pitFundNet", p1(FG["ALL"]["mean_pct"])); setm("pitFundLow", p1(FG["ALL"]["boot5"]))
setm("pitFundNewNet", p1(FG["NEW coins"]["mean_pct"])); setm("pitFundTwoNet", p1(FG["ALL 2022+"]["mean_pct"]))
setm("pitFundSharpe", num(FJ["portfolio"]["sharpe_after"])); setm("pitFundSharpeTwo", num(FJ["portfolio"]["sharpe22_after"]))
SJ = J("spot_old"); SG = SJ["groups"][0]
setm("spotN", str(SG["n"])); setm("spotCoins", str(SG["coins"])); setm("spotMean", p1(SG["mean_pct"])); setm("spotLow", p1(SG["boot5"])); setm("spotHigh", p1(SG["boot95"]))
setm("spotRandP", num(SJ["random"]["p"], 2)); setm("spotRandMean", p1(SJ["random"]["mean"]))
setm("spotSharpe", num(SJ["portfolio"]["sharpe"])); setm("spotHoldSharpe", num(SJ["portfolio"]["hold_sharpe"]))
OVJ = J("old_venues"); OVG = {g["group"]: g for g in OVJ["groups"]}; OVP = J("old_venues_posthoc")
setm("ovN", str(OVG["ALL"]["n"])); setm("ovCoins", str(OVG["ALL"]["coins"])); setm("ovMean", p1(OVG["ALL"]["mean_pct"])); setm("ovLow", p1(OVG["ALL"]["boot5"])); setm("ovHigh", p1(OVG["ALL"]["boot95"]))
setm("ovRandMean", p1(OVJ["random"]["mean"])); setm("ovRandP", "<0.001" if OVJ["random"]["p"] < 0.001 else "=" + num(OVJ["random"]["p"], 2)); setm("ovVerdict", OVJ["verdict"])
setm("ovKept", p1(OVJ["gate"]["kept"])); setm("ovBlocked", p1(OVJ["gate"]["blocked"])); setm("ovSharpe", num(OVJ["portfolio"]["sharpe"])); setm("ovHoldSharpe", num(OVJ["portfolio"]["hold_sharpe"]))
setm("ovMedian", p1(OVP["median_pct"])); setm("ovWoTop", p1(OVP["mean_wo_top5_pct"]))
o7, o8 = OVP["parts"]["2017"], OVP["parts"]["2018-2019"]
setm("ovSevenN", str(o7["n"])); setm("ovSevenMean", p1(o7["mean_pct"]))
setm("ovLateN", str(o8["n"])); setm("ovLateMean", p1(o8["mean_pct"])); setm("ovLateLow", p1(o8["boot5"])); setm("ovLateHigh", p1(o8["boot95"])); setm("ovLateP", num(o8["rand_p"], 2))
setm("ovLateKept", p1(o8["kept"])); setm("ovLateBlocked", p1(o8["blocked"]))
PW = J("forward_power"); PWC = {(c["n"], c["D"]): c for c in PW["cells"]}
setm("pwSd", num(PW["sd_trade_pts"], 1)); setm("pwSeTwo", num(PW["se_mean_pts"]["200"])); setm("pwSeHundred", num(PW["se_mean_pts"]["100"]))
setm("pwAccZero", p1(100 * PWC[(200, 0)]["p_accept"])); setm("pwAccOne", p1(100 * PWC[(200, 1.0)]["p_accept"]))
setm("pwAccHist", p1(100 * PW["ref_power"]["200"]["ALL point-in-time"])); setm("pwAccHistHundred", p1(100 * PW["ref_power"]["100"]["ALL point-in-time"]))
setm("pwAccOneEight", p1(100 * PWC[(800, 1.0)]["p_accept"])); setm("pwMdeFour", num(PW["mde80"]["400"], 1)); setm("pwMdeEight", num(PW["mde80"]["800"], 1))
setm("pwMonthsEight", str(round(800 / PW["rate_pit_per_month"])))
PZ = J("forward_power2"); PZ1, PZ0, PZ2 = PZ["M1"], PZ["RAW"], PZ["M2"]
setm("pzRatioScaled", num(PZ1["ref"]["all"] / PZ1["sd"])); setm("pzRatioRaw", num(PZ0["ref"]["all"] / PW["sd_trade_pts"]))
setm("pzScaledNTwo", f"{PZ1['n80_since2022']:,}".replace(",", "\\,")); setm("pzScaledMonthsTwo", str(round(PZ1["months80_since2022"])))
setm("pzScaledMonthsAll", str(round(PZ1["months80_all"]))); setm("pzScaledPowTwoFour", p1(100 * PZ1["power"]["750"]["since2022"]))
setm("pzRawPowThree", p1(100 * PZ0["power"]["3000"]["since2022"])); setm("pzPortSharpeTwo", num(PZ2["ref_sharpe_daily"]["since2022"]))
setm("pzPortPowTen", p1(100 * PZ2["power"]["120"]["since2022"])); setm("pzPortMonthsAll", str(PZ2["n80_all"]))
setm("pzAccZero", p1(100 * max(PZ1["p0_at_n80_since2022"], PZ0["p0_at_n80_all"], PZ2["p0_at_n80_all"])))
SH = J("short_breakdown"); SHG = {g["group"]: g for g in SH["groups"]}; SHY = {int(r["y"]): r for r in SH["by_year"]}
setm("shN", str(SH["n"])); setm("shCoins", str(SH["coins"])); setm("shMean", p1(SHG["ALL"]["mean_pct"])); setm("shLow", p1(SHG["ALL"]["boot5"])); setm("shHigh", p1(SHG["ALL"]["boot95"]))
setm("shFund", num(-SH["fund_mean_pct"], 2)); setm("shRandMean", p1(SH["random"]["mean"])); setm("shRandP", num(SH["random"]["p"], 2)); setm("shNewMean", p1(SHG["NEW coins"]["mean_pct"]))
setm("shYTwo", p1(SHY[2022]["mean_pct"])); setm("shYSix", p1(SHY[2026]["mean_pct"])); setm("shVerdict", SH["verdict"])
setm("shSharpeLong", num(SH["portfolio"]["long"])); setm("shSharpeBoth", num(SH["portfolio"]["long_plus_short"])); setm("shSharpeShort", num(SH["portfolio"]["short"]))
fig, ax = plt.subplots(1, 2, figsize=(6.5, 2.9), gridspec_kw=dict(width_ratios=[1.35, 1]))
rows = [("All coins", "ALL", BLUE), ("Still trading", "ALIVE", BLUE), ("Delisted", "DEAD", ORANGE), ("Earlier coin list", "OLD coins", GRAY), ("New coins", "NEW coins", ORANGE), ("All, 2022 on", "ALL 2022+", BLUE), ("New coins, 2022 on", "NEW 2022+", ORANGE)][::-1]
for i, (lab, g, c) in enumerate(rows):
    m = G[g]["mean_pct"]; ax[0].barh(i, m, color=c, height=0.6); ax[0].plot([G[g]["boot5"], G[g]["boot95"]], [i, i], color="black", lw=1)
    ax[0].text(max(G[g]["boot95"], m) + 0.15, i, f"{m:.1f} % (n={G[g]['n']})", va="center", fontsize=6.5)
ax[0].set_yticks(range(len(rows))); ax[0].set_yticklabels([r[0] for r in rows], fontsize=7); ax[0].axvline(0, color="black", lw=0.6); ax[0].set_xlim(-4, 9.5)
ax[0].set_title("Mean net gain per trade, 90 % interval", fontsize=8, loc="left"); ax[0].set_xlabel("percent per trade")
yr = PIT["by_year"]; ax[1].bar(["'" + str(r["y"])[2:] for r in yr], [r["mean_pct"] for r in yr], color=[BLUE if r["mean_pct"] >= 0 else ORANGE for r in yr], width=0.6)
ax[1].axhline(0, color="black", lw=0.6); ax[1].set_title("All coins, by year", fontsize=8, loc="left"); ax[1].set_ylabel("percent per trade"); ax[1].tick_params(axis="x", labelsize=7)
fig.tight_layout(); save(fig, "fig_pit")

# ---- limit-order entry (src/meta_labeling/run_limit_entry.py, pre-registered) -----------------------------------------
LE = J("limit_entry"); LV = LE["variants"]; pp = lambda x: ("$+$" if x >= 0 else "$-$") + f"{100 * abs(x):.2f}"
setm("leN", f"{LE['n']:,}".replace(",", "\\,")); setm("leBase", pct(LE["baseline_fee0.1"]["mean_c1"], 2)); setm("leOpen", pct(LE["baseline_fee0.1"]["mean_open"], 2))
setm("leDelay", num(100 * (LE["baseline_fee0.1"]["mean_open"] - LE["baseline_fee0.1"]["mean_c1"]), 2))
pv = LV[LE["primary"]]; setm("lePrimFill", pct(pv["fill"], 0)); setm("lePrimMean", pct(pv["mean"], 2)); setm("lePrimD", pp(pv["D"])); setm("lePrimLo", pp(pv["D5"])); setm("lePrimHi", pp(pv["D95"]))
setm("leVerdict", LE["verdict"]); setm("leSharpeBase", num(LE["sharpe_baseline_c1"])); setm("leSharpePrim", num(LE["sharpe_primary"]))
setm("leFilled", pct(pv["ret_filled"], 2)); setm("leMissed", pct(pv["ret_missed"], 2)); setm("leSkip", num(-100 * LV["c0.1_B_strict_fee0.1"]["D"], 2))
setm("leMaker", pp(LV["c0.0_A_strict_maker_taker"]["D"]))
rows = []
for c in ("0.0", "0.1", "0.25"):
    a, b = LV[f"c{c}_A_strict_fee0.1"], LV[f"c{c}_B_strict_fee0.1"]
    rows.append([f"{float(c):g} $\\times s$" + (" (primary)" if c == "0.1" else ""), pct(a["fill"], 0), pct(a["ret_filled"], 2), pct(a["ret_missed"], 2),
                 f"{pp(a['D'])} [{pp(a['D5'])}, {pp(a['D95'])}]", f"{pp(b['D'])} [{pp(b['D5'])}, {pp(b['D95'])}]"])
open(f"{OUT}/tables/tab_limit.tex", "w").write("".join(" & ".join(r) + "\\\\\n" for r in rows))

# ---- fig_vsbtc: cumulative return of the frozen strategies against BTC, forward period included (src/meta_labeling/curves_vs_btc.py)
V = pd.read_csv(f"{R}/curves_vs_btc.csv", index_col=0, parse_dates=True); F0 = pd.Timestamp("2026-10-26"); VJ = J("curves_vs_btc")
VN = {"btc": "BTC buy-and-hold", "bo8": "Breakout, 8 coins", "bo8_btc50": "Breakout, 8 coins, BTC 50-day gate", "pit50": "Breakout, top 50", "pit50_gate": "Breakout, top 50, BTC 300-bar gate"}
VC = {"btc": GRAY, "bo8": BLUE, "bo8_btc50": GREEN, "pit50": ORANGE, "pit50_gate": PINK}
win = {"btc": "2019-01-01", "bo8": "2019-01-01", "bo8_btc50": "2019-01-01", "pit50": "2020-02-01", "pit50_gate": "2020-02-01"}
for k, tag in (("btc", "Btc"), ("bo8", "Bo"), ("bo8_btc50", "BoG"), ("pit50", "Pit"), ("pit50_gate", "PitG")):
    st = VJ[k]["full"]; f = VJ[k]["forward"]["total"]   # same numbers as the detailed record D07 (all calendar days, 365-day year)
    setm(f"vs{tag}Cagr", pct(st["cagr"])); setm(f"vs{tag}Sharpe", num(st["sharpe"])); setm(f"vs{tag}DD", pct(st["maxdd"], 0)); setm(f"vs{tag}Fwd", pct(f, 1)); setm(f"vs{tag}FwdAbs", pct(abs(f), 1))
st = VJ["btc_2020"]["full"]; setm("vsBtcTwoCagr", pct(st["cagr"])); setm("vsBtcTwoSharpe", num(st["sharpe"])); setm("vsBtcTwoDD", pct(st["maxdd"], 0))
setm("vsLastDay", f"{V.index[-1]:%d %B %Y}".lstrip("0"))
fig = plt.figure(figsize=(6.5, 7.4)); gs = fig.add_gridspec(3, 1, height_ratios=[1.25, 1.25, 1.0], hspace=0.42)
def vpanel(ax, keys, start, title):
    for k in keys:
        r = V[k][V.index >= start].fillna(0); eq = (1 + r).cumprod()
        ax.plot(eq.index, eq, color=VC[k], lw=1.1 if k == "btc" else 1.5, ls="--" if k == "btc" else "-", label=VN[k])
        ax.text(eq.index[-1] + pd.Timedelta(days=25), eq.iloc[-1], f"{eq.iloc[-1]:.1f}", color="#333", fontsize=7, va="center")
    ax.axvspan(F0, V.index[-1], color="#f0efe9", zorder=0); ax.set_yscale("log"); ax.set_ylabel("growth of 1 (log)")
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}")); ax.set_yticks([0.5, 1, 2, 5, 10, 20])
    ax.set_title(title, fontsize=8, loc="left"); ax.legend(loc="upper left", fontsize=7)
ax1, ax2, ax3 = (fig.add_subplot(gs[i]) for i in range(3))
vpanel(ax1, ("btc", "bo8", "bo8_btc50"), "2019-01-01", "8 coins (spot), from January 2019")
vpanel(ax2, ("btc", "pit50", "pit50_gate"), "2020-02-01", "Top 50 by volume, point in time, from February 2020 (dead coins included)")
for a in (ax1, ax2): a.text(F0 - pd.Timedelta(days=20), a.get_ylim()[0] * 1.08, "forward period", fontsize=7, color="#555", ha="right", va="bottom")
for k in ("btc", "bo8", "bo8_btc50", "pit50", "pit50_gate"):
    r = V[k][V.index >= F0].fillna(0); eq = (1 + r).cumprod() - 1; eq = pd.concat([pd.Series([0.0], index=[F0 - pd.Timedelta(days=1)]), eq])
    ax3.plot(eq.index, eq, color=VC[k], lw=1.1 if k == "btc" else 1.5, ls="--" if k == "btc" else "-", label=VN[k])
ax3.axhline(0, color="#555", lw=0.6); ax3.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=0)); ax3.set_ylabel("return since 26 Oct")
ax3.set_title("Forward period only (after the first freeze, 25 October 2026)", fontsize=8, loc="left"); ax3.legend(loc="lower left", fontsize=7, ncol=2)
ax3.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%d %b"))
save(fig, "fig_vsbtc")

# ---- fig_hercbo8: bo8 against the HERC+PAMR book of quant_crypto and BTC (descriptive, src/meta_labeling/curves_herc_bo8.py)
HB = J("herc_bo8"); HC = pd.read_csv(f"{R}/herc_bo8_curves.csv", index_col=0, parse_dates=True)
for blk, bt in (("backtest", "Bt"), ("paper", "Pa"), ("paper_valid", "Pv"), ("paper_after_bo8_freeze", "Fr")):
    for k, kt in (("herc", "Herc"), ("bo8", "Bo"), ("btc", "Btc")):
        s = HB[blk][k]; setm(f"hb{bt}{kt}Sharpe", num(s["sharpe"])); setm(f"hb{bt}{kt}Log", num(s["sharpe_log"])); setm(f"hb{bt}{kt}Cagr", pct(s["cagr"]))
        setm(f"hb{bt}{kt}DD", pct(s["maxdd"], 0)); setm(f"hb{bt}{kt}Tot", pct(s["total"], 1)); setm(f"hb{bt}{kt}Mult", num(1 + s["total"]))
    setm(f"hb{bt}CorrHB", num(HB[blk]["corr_herc_bo8"])); setm(f"hb{bt}CorrHBtc", num(HB[blk]["corr_herc_btc"]))
setm("hbBtStart", f"{pd.Timestamp(HB['backtest']['herc']['start']):%d %B %Y}".lstrip("0")); setm("hbBtEnd", f"{pd.Timestamp(HB['backtest']['herc']['end']):%d %B %Y}".lstrip("0"))
setm("hbPaStart", f"{pd.Timestamp(HB['paper']['herc']['start']):%d %B %Y}".lstrip("0")); setm("hbPaEnd", f"{pd.Timestamp(HB['paper']['herc']['end']):%d %B %Y}".lstrip("0"))
setm("hbQcCommit", HB["quant_crypto_commit"])
HBN = {"herc": "HERC+PAMR book (quant\\_crypto)", "bo8": "Breakout, 8 coins (bo8)", "btc": "BTC buy-and-hold"}; HBC = {"herc": PINK, "bo8": BLUE, "btc": GRAY}
fig = plt.figure(figsize=(6.5, 7.2)); gs = fig.add_gridspec(3, 1, height_ratios=[1.5, 0.7, 1.15], hspace=0.38)
a1, a2, a3 = (fig.add_subplot(gs[i]) for i in range(3))
X = HC[HC.block == "backtest"]; x0 = X.index[0] - pd.offsets.BDay(1)
for k in ("herc", "bo8", "btc"):
    s = HB["backtest"][k]; eq = pd.concat([pd.Series([1.0], [x0]), (1 + X[k]).cumprod()])
    a1.plot(eq.index, eq, color=HBC[k], lw=1.1 if k == "btc" else 1.5, ls="--" if k == "btc" else "-",
            label=f"{HBN[k].replace(chr(92), '')}: Sharpe {s['sharpe']:.2f} (log {s['sharpe_log']:.2f}), CAGR {100 * s['cagr']:.1f}%, max DD {100 * s['maxdd']:.0f}%")
    a1.text(eq.index[-1] + pd.Timedelta(days=25), eq.iloc[-1], f"{eq.iloc[-1]:.2f}", color="#333", fontsize=7, va="center")
    a2.plot(eq.index, eq / eq.cummax() - 1, color=HBC[k], lw=0.9, ls="--" if k == "btc" else "-")
a1.set_yscale("log"); a1.set_ylabel("growth of 1 (log)"); a1.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}"))
a1.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter()); a1.set_yticks([0.5, 1, 2, 3, 5]); a1.legend(loc="upper left", fontsize=6.5)
a1.set_title("Backtests on the HERC calendar, net of fees, 5 January 2021 to 16 July 2026", fontsize=8, loc="left"); a1.tick_params(labelbottom=False)
a2.set_ylabel("drawdown"); a2.yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=0)); a2.set_xlim(a1.get_xlim())
X = HC[HC.block == "paper"]; x0 = X.index[0] - pd.Timedelta(days=1)
for k in ("herc", "bo8", "btc"):
    s = HB["paper"][k]; eq = pd.concat([pd.Series([1.0], [x0]), (1 + X[k]).cumprod()])
    a3.plot(eq.index, eq, color=HBC[k], lw=1.1 if k == "btc" else 1.5, ls="--" if k == "btc" else "-",
            label=f"{HBN[k].replace(chr(92), '')}: Sharpe {s['sharpe']:.2f}, max DD {100 * s['maxdd']:.0f}%")
    a3.text(eq.index[-1] + pd.Timedelta(days=3), eq.iloc[-1], f"{100 * (eq.iloc[-1] - 1):+.1f}%", color="#333", fontsize=7, va="center")
for t, lab in ((pd.Timestamp(HB["paper_valid_from"]), "HERC paper valid from 14 July"), (pd.Timestamp(HB["bo8_freeze"]).normalize(), "bo8 frozen 25 October")):
    a3.axvline(t, color="#555", lw=0.7, ls=":"); a3.text(t + pd.Timedelta(days=2), 1.36, lab, fontsize=6.5, color="#555", va="top")
a3.axhline(1, color="#555", lw=0.6); a3.set_ylabel("growth of 1"); a3.legend(loc="lower left", fontsize=6.5)
a3.set_title(f"HERC paper-trading period, {mac['hbPaStart']} to {mac['hbPaEnd']} (bo8 frozen only from 25 October)", fontsize=8, loc="left")
a3.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%b %Y"))
save(fig, "fig_hercbo8")

# ---- fig_hercbo8ema: EMA return and EMA Sharpe of the same three series (descriptive, src/meta_labeling/ema_herc_bo8.py)
HE = J("herc_bo8_ema"); HEC = pd.read_csv(f"{R}/herc_bo8_ema.csv", header=[0, 1], index_col=0, parse_dates=True)
setm("heHL", str(HE["halflife"]))
for k, kt in (("herc", "Herc"), ("bo8", "Bo"), ("btc", "Btc")):
    setm(f"he{kt}Neg", pct(HE["share_sharpe_negative"][k], 0)); setm(f"he{kt}Last", num(HE["last_sharpe"][k])); setm(f"he{kt}LastRet", pct(HE["last_ret"][k], 0))
    for y in ("2022", "2024", "2025", "2026"): setm(f"he{kt}Y{chr(65 + int(y) - 2021)}", num(HE["by_year_mean_sharpe"][y][k]))
setm("heHercAboveBtc", pct(HE["share_sharpe_above_btc"]["herc"], 0)); setm("heBoAboveBtc", pct(HE["share_sharpe_above_btc"]["bo8"], 0))
setm("heHercAboveBo", pct(HE["share_herc_above_bo8"], 0))
fig, (a1, a2) = plt.subplots(2, 1, figsize=(6.5, 5.4), sharex=True)
for k in ("herc", "bo8", "btc"):
    kw = dict(color=HBC[k], lw=1.0 if k == "btc" else 1.3, ls="--" if k == "btc" else "-")
    a1.plot(HEC.index, 100 * HEC[("ret", k)], label=HBN[k].replace(chr(92), ""), **kw); a2.plot(HEC.index, HEC[("sharpe", k)], **kw)
for a, col, f, gap in ((a1, "ret", "{:+.0f}%", 0.09), (a2, "sharpe", "{:+.2f}", 0.07)):   # end labels, kept apart by a fraction of the y range
    lo, hi = a.get_ylim(); v = {k: (100 if col == "ret" else 1) * HEC[(col, k)].iloc[-1] for k in ("herc", "bo8", "btc")}; y = {}
    for k in sorted(v, key=v.get): y[k] = max(v[k], max(y.values(), default=-1e9) + gap * (hi - lo))
    for k in v: a.text(HEC.index[-1] + pd.Timedelta(days=20), y[k], f.format(v[k]), color=HBC[k], fontsize=7, va="center")
for a in (a1, a2):
    a.axhline(0, color="#555", lw=0.6); a.axvline(pd.Timestamp(HE["join_date"]), color="k", lw=0.7, ls=":")
    a.axvline(pd.Timestamp(HB["bo8_freeze"]).normalize(), color=BLUE, lw=0.7, ls=":")
a1.set_ylabel("EMA return (% a year)"); a2.set_ylabel("EMA Sharpe"); a1.legend(loc="upper right", fontsize=6.5)
a1.set_title(f"Half-life {HE['halflife']} business days; backtests until 10 June 2026 (black dotted), then paper; blue dotted: bo8 frozen", fontsize=8, loc="left")
a2.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%Y"))
save(fig, "fig_hercbo8ema")

# ---- fig_sizepit: frozen sizing rules on the point-in-time trades, coins never used (idea 10, src/meta_labeling/run_size_pit.py, pre-registered)
SZ = J("size_pit"); SN, SA, SO = SZ["groups"]["NEW"], SZ["groups"]["ALL"], SZ["groups"]["OLD"]; SP = SZ["portfolio"]; pq = lambda x: ("$+$" if x >= 0 else "$-$") + f"{abs(x):.2f}"
setm("spNewN", f"{SN['n']:,}".replace(",", "\\,")); setm("spNewMean", p1(SN["mean_pct"])); setm("spGOne", pq(SN["g_w1"])); setm("spGOneLow", pq(SN["boot5_w1"])); setm("spGOneHigh", pq(SN["boot95_w1"]))
setm("spPOne", num(SN["p_shuffle_w1"], 3)); setm("spGOneWeek", pq(SN["g_within_week_w1"])); setm("spGTwo", pq(SN["g_w2"])); setm("spGTwoLow", pq(SN["boot5_w2"])); setm("spPTwo", num(SN["p_shuffle_w2"], 3))
setm("spGDiff", pq(SN["g_diff"])); setm("spGDiffLow", pq(SN["boot5_diff"])); setm("spAllGOne", pq(SA["g_w1"])); setm("spOldGOne", pq(SO["g_w1"])); setm("spOldGTwo", pq(SO["g_w2"]))
setm("spVOne", SZ["verdict"]["R1_rule1"]); setm("spVTwo", SZ["verdict"]["R2_rule2"]); setm("spVVol", SZ["verdict"]["vol_factor"])
for g in ("ALL", "NEW"):
    for k, tg in (("eq", "Eq"), ("w1", "One"), ("w2", "Two")):
        setm(f"sp{g.title()}Sh{tg}", num(SP[f"{g}_{k}"]["sharpe"])); setm(f"sp{g.title()}ShTwo{tg}", num(SP[f"{g}_{k}"]["sharpe22"]))
ST = pd.read_csv(f"{R}/size_pit_trades.csv", parse_dates=["t_in"]); SNT = ST[ST.new].reset_index(drop=True)
gq = lambda x, w: 100 * ((w - w.mean()) * x.ret).sum() / len(x)   # checks after the result (RESEARCH_LOG), recomputed from the trades
cn = ((SNT.w1 - SNT.w1.mean()) * SNT.ret).groupby(SNT.asset).sum().sort_values(); setm("spTopFive", pct(cn.tail(5).sum() / cn.sum(), 0))
dd_ = ((SNT.w1 - SNT.w1.mean()) * SNT.ret).sort_values(); setm("spDropTen", pq(100 * dd_.iloc[:-10].sum() / len(SNT)))
x5 = SNT[SNT.t_in.dt.year != 2025]; setm("spNoFive", pq(gq(x5, x5.w1))); setm("spSpear", num(SNT.p.corr(SNT.ret, method="spearman"), 3))
qq = pd.qcut(SNT.p, 5, labels=False); QW = SNT.ret.groupby(qq).apply(lambda r: (r > 0).mean()); QM = 100 * SNT.ret.groupby(qq).mean()
setm("spWinLow", num(QW.iloc[0], 2)); setm("spWinHigh", num(QW.iloc[-1], 2))
SC = pd.read_csv(f"{R}/size_pit_curves.csv", index_col=0, parse_dates=True)
mw = {f"{g}_{k}": (ST if g == "ALL" else SNT)[k].mean() for g in ("ALL", "NEW") for k in ("w1", "w2")}
fig = plt.figure(figsize=(6.5, 7.0)); gs = fig.add_gridspec(2, 2, height_ratios=[1.3, 1.0], hspace=0.38, wspace=0.28)
SPN = {"eq": "equal weights", "w1": "rule 1 (model)", "w2": "rule 2 (model x volatility)"}; SPC = {"eq": GRAY, "w1": BLUE, "w2": ORANGE}
def sp_panel(ax, g, title):
    for k in ("eq", "w1", "w2"):
        r = SC[f"{g}_{k}"] / (mw[f"{g}_{k}"] if k != "eq" else 1.0); eq = (1 + r).cumprod().resample("D").last()
        ax.plot(eq.index, eq, color=SPC[k], lw=1.1 if k == "eq" else 1.5, ls="--" if k == "eq" else "-", label=f"{SPN[k]}, Sharpe {SP[f'{g}_{k}']['sharpe']:.2f}")
        ax.text(eq.index[-1] + pd.Timedelta(days=25), eq.iloc[-1], f"{eq.iloc[-1]:.2f}", color="#333", fontsize=7, va="center")
    ax.set_yscale("log"); ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}")); ax.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
    lim = ax.get_ylim(); ax.set_yticks([v for v in ((1, 1.25, 1.5, 2, 2.5, 3) if g == "ALL" else (0.9, 1, 1.1, 1.2, 1.3)) if lim[0] <= v <= lim[1]]); ax.set_ylim(lim)
    ax.axvline(pd.Timestamp("2022-01-01"), color="#999", lw=0.6, ls=":"); ax.set_ylabel("growth of 1 (log)"); ax.set_title(title, fontsize=8, loc="left")
    ax.xaxis.set_major_locator(matplotlib.dates.YearLocator(1 if g == "ALL" else 2)); ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%Y"))
    if g == "ALL": ax.legend(loc="upper left", fontsize=6.5)
    else: ax.legend(loc="lower center", fontsize=6, bbox_to_anchor=(0.5, -0.42), ncol=1)
axA = fig.add_subplot(gs[0, :]); sp_panel(axA, "ALL", "All point-in-time trades (2 502 trades, top 50 by volume, dead coins included)")
axB = fig.add_subplot(gs[1, 0]); sp_panel(axB, "NEW", "Coins never used to fit the rules (1 017 trades)")
axC = fig.add_subplot(gs[1, 1]); xq = np.arange(5)
axC.bar(xq, QW.values, color=[ORANGE if v < 0.45 else BLUE for v in QW.values], width=0.6)
for i in xq: axC.text(i, QW.iloc[i] + 0.01, f"{QW.iloc[i]:.2f}\n({QM.iloc[i]:+.1f} %)", ha="center", fontsize=6.5)
axC.set_xticks(xq); axC.set_xticklabels(["1\nlow p", "2", "3", "4", "5\nhigh p"], fontsize=7); axC.set_ylim(0, 0.65); axC.set_ylabel("share of winning trades")
axC.set_title("Coins never used: win rate by fifth of p\n(mean return in brackets; computed after the result)", fontsize=8, loc="left")
save(fig, "fig_sizepit")

# ---- fig_sizeold: frozen sizing rule 1 on the 2017-2019 trades of other venues (idea 11, src/meta_labeling/run_size_old.py, pre-registered)
SO_ = J("size_old"); SOG = SO_["groups"]; SOA, SOB, SO7, SO8 = SOG["A"], SOG["B"], SOG["A_2017"], SOG["A_2018_2019"]; SOP = SO_["portfolio_A"]
r3 = lambda x: ("$+$" if x >= 0 else "$-$") + f"{abs(x):.3f}"
setm("soN", str(SOA["n"])); setm("soCoins", str(SOA["coins"])); setm("soBN", str(SOB["n"])); setm("soMean", p1(SOA["mean_pct"]))
setm("soRho", r3(SOA["rho"])); setm("soRhoLow", r3(SOA["rho_boot5"])); setm("soRhoHigh", r3(SOA["rho_boot95"])); setm("soRhoP", num(SOA["rho_p_shuffle"], 3)); setm("soAuc", num(SOA["auc"], 2))
setm("soGOne", pq(SOA["g_w1"])); setm("soGOneLow", pq(SOA["boot5_w1"])); setm("soGOneHigh", pq(SOA["boot95_w1"])); setm("soPOne", num(SOA["p_shuffle_w1"], 3))
setm("soRhoSeven", r3(SO7["rho"])); setm("soRhoEight", r3(SO8["rho"])); setm("soRhoEightLow", r3(SO8["rho_boot5"])); setm("soRhoEightHigh", r3(SO8["rho_boot95"]))
setm("soGOneEight", pq(SO8["g_w1"])); setm("soGTwoEight", pq(SO8["g_w2"])); setm("soPTwoEight", num(SO8["p_shuffle_w2"], 3))
setm("soRhoB", r3(SOB["rho"])); setm("soGOneB", pq(SOB["g_w1"])); setm("soGTwoB", pq(SOB["g_w2"])); setm("soPTwoB", num(SOB["p_shuffle_w2"], 3)); setm("soGTwoA", pq(SOA["g_w2"]))
setm("soVOne", SO_["verdict"]["C1_rank"]); setm("soVTwo", SO_["verdict"]["C2_gain"])
for k, tg in (("eq", "Eq"), ("w1", "One"), ("w2", "Two")):
    setm(f"soSh{tg}", num(SOP[k]["sharpe"])); setm(f"soShEight{tg}", num(SOP[k]["sharpe_2018_2019"])); setm(f"soFin{tg}", num(SOP[k]["final"]))
SOF = pd.DataFrame(SO_["fifths"]["A"]); setm("soWinLow", num(SOF.win.iloc[0], 2)); setm("soWinHigh", num(SOF.win.iloc[-1], 2))
SOC = pd.read_csv(f"{R}/size_old_curves.csv", index_col=0, parse_dates=True)       # weights already divided by their mean weight (same mean exposure)
fig = plt.figure(figsize=(6.5, 6.6)); gs = fig.add_gridspec(2, 2, height_ratios=[1.3, 1.0], hspace=0.42, wspace=0.32)
ax = fig.add_subplot(gs[0, :]); ends = []
for k in ("eq", "w1", "w2"):
    eq = (1 + SOC[k]).cumprod().resample("D").last(); ends.append((float(eq.iloc[-1]), k))
    ax.plot(eq.index, eq, color=SPC[k], lw=1.1 if k == "eq" else 1.5, ls="--" if k == "eq" else "-", label=f"{SPN[k]}, Sharpe {SOP[k]['sharpe']:.2f} (2018-2019: {SOP[k]['sharpe_2018_2019']:.2f})")
ax.set_yscale("log"); ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}")); ax.yaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
lim = ax.get_ylim(); ax.set_yticks([v for v in (0.8, 1, 1.5, 2, 3, 4, 5) if lim[0] <= v <= lim[1]]); ax.set_ylim(lim)
ends.sort(); pos = []
for v, _ in ends: pos.append(v if not pos else max(v, pos[-1] * 1.07))
for (v, k), y in zip(ends, pos): ax.text(SOC.index[-1] + pd.Timedelta(days=12), y, f"{v:.2f}", color=SPC[k], fontsize=7, va="center")
ax.set_xlim(SOC.index[0], SOC.index[-1] + pd.Timedelta(days=75))
ax.axvline(pd.Timestamp("2018-01-01"), color="#999", lw=0.6, ls=":"); ax.set_ylabel("growth of 1 (log)"); ax.legend(loc="lower right", fontsize=6.5)
ax.xaxis.set_major_locator(matplotlib.dates.MonthLocator((1, 7))); ax.xaxis.set_major_formatter(matplotlib.dates.DateFormatter("%Y-%m"))
ax.set_title(f"2017-2019, Bitfinex, Coinbase, Bitstamp: {SOA['n']} trades, top 20 by volume (period never used)", fontsize=8, loc="left")
ax = fig.add_subplot(gs[1, 0]); spn_ = SNT.p.corr(SNT.ret, method="spearman")
rows_ = [("A\nall", SOA), ("A\n2017", SO7), ("A\n2018-19", SO8), ("Binance\n2018-19", SOB)]
for i, (lab, g_) in enumerate(rows_):
    ax.errorbar(i, g_["rho"], yerr=[[g_["rho"] - g_["rho_boot5"]], [g_["rho_boot95"] - g_["rho"]]], fmt="o", color=BLUE if i else ORANGE, ms=5, capsize=3, lw=1.2)
ax.plot(len(rows_), spn_, "s", color=GRAY, ms=5); ax.axhline(0, color="#555", lw=0.7)
ax.set_xticks(range(len(rows_) + 1)); ax.set_xticklabels([r[0] for r in rows_] + ["new coins\n(idea 10)"], fontsize=6.3); ax.set_xlim(-0.5, len(rows_) + 0.5)
ax.set_ylabel("Spearman rho (p, return)"); ax.set_title("Does p rank the trades?\n(5th-95th bootstrap interval)", fontsize=8, loc="left")
ax = fig.add_subplot(gs[1, 1]); xq = np.arange(5); wall = (SOF.win * SOF.n).sum() / SOF.n.sum()
ax.bar(xq, SOF.win.values, color=BLUE, width=0.6); ax.axhline(wall, color="#555", lw=0.7, ls="--")
for i in xq: ax.text(i, SOF.win.iloc[i] + 0.01, f"{SOF.win.iloc[i]:.2f}\n({SOF.mean_pct.iloc[i]:+.1f} %)", ha="center", fontsize=6.5)
ax.set_xticks(xq); ax.set_xticklabels(["1\nlow p", "2", "3", "4", "5\nhigh p"], fontsize=7); ax.set_ylim(0, 0.7); ax.set_ylabel("share of winning trades")
ax.set_title("2017-2019: win rate by fifth of p\n(mean return in brackets)", fontsize=8, loc="left")
save(fig, "fig_sizeold")

with open(f"{OUT}/mad_btc_macros.tex", "w") as f:
    f.write("% written by build_report.py: do not edit\n")
    for k, v in mac.items(): f.write(f"\\newcommand{{\\{k}}}{{{v}}}\n")
print(len(mac), "macros")
for k in ("oiRhoFifty", "oiDGain", "sixDGain", "madWfSharpe", "tsSharpe", "tsBench", "oaPermSig", "mlSignificant", "forwardNow", "forwardBreakoutNow", "ctlWeight", "ctlCagr", "ctlSharpe", "froHalfOne", "froHalfTwo", "msGreenFixed"):
    print(k, mac.get(k))
