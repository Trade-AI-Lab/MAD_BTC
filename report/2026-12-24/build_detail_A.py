"""Numbers script of chapter A ("MAD and learning on MAD") of Part II of the 2026-12-24 detailed report.

Reads src/meta_labeling/results/* (csv, json). Optionally reads the gitignored folder study/ (Optuna sqlite files and
Merton csv files of June 2026); if it is missing, the values come from RESEARCH_LOG.md and are marked as such.
Computes only summaries of these files (ranges, counts, differences) plus the weekly Deflated Sharpe Ratio of the dz rule,
recomputed with deflated_sharpe_ratio of src/multi_optimiser_momentum_strategy.py.
Writes report/2026-12-24/detail_A_macros.tex (macros with prefix da, letters only) and report/2026-12-24/tables_detail/A_*.tex
(table rows only).

Numbers that exist only in RESEARCH_LOG.md (the June 2026 studies wrote no result file that is kept) are set with LOG(),
which writes the comment "from RESEARCH_LOG.md line N" next to the macro.

Run from the repository root:  .venv/bin/python report/2026-12-24/build_detail_A.py
"""
import glob
import json
import re
import os
import sqlite3
import sys
from collections import Counter

import numpy as np
import pandas as pd
from scipy.stats import kurtosis, skew, spearmanr

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, ROOT)
sys.path.insert(0, f"{ROOT}/src")
from src.multi_optimiser_momentum_strategy import deflated_sharpe_ratio  # noqa: E402

R = f"{ROOT}/src/meta_labeling/results"
OUT = f"{ROOT}/report/2026-12-24"
TAB = f"{OUT}/tables_detail"
os.makedirs(TAB, exist_ok=True)
CSV = lambda n, **k: pd.read_csv(f"{R}/{n}.csv", **k)

mac = {}     # name -> value
note = {}    # name -> comment written after the macro
MIN, PLUS = "$-$", "$+$"


def num(x, d=2): return f"{x:.{d}f}".replace("-", MIN)
def sgn(x, d=2): return (PLUS if x >= 0 else MIN) + f"{abs(x):.{d}f}"
def pct(x, d=1): return f"{100 * x:.{d}f}".replace("-", MIN) + "\\,\\%"
def pct0(x): return pct(x, 0)
def big(n): return f"{int(n):,}".replace(",", "\\,")
def S(name, val, why=None):
    mac[name] = val
    if why: note[name] = why


LOGHINT = {}
LOGTXT = open(f"{ROOT}/RESEARCH_LOG.md", encoding="utf-8").read().split("\n")
LOGNORM = [t.replace("\u2212", "-").replace("\u2013", "-").replace("~", "").replace("\u202f", "") for t in LOGTXT]


def LOG(name, val, line):
    """Value that exists only in RESEARCH_LOG.md (no result file kept). The line number is searched in the log: the line
    nearest to the hint that contains every number of the value; the hint (first integer of `line`) is only a starting point."""
    mac[name] = val
    LOGHINT[name] = (int(re.match(r"\d+", str(line)).group()), str(line))


def resolve_log_lines():
    for name, (hint, why) in LOGHINT.items():
        v = mac[name].replace("\\,", "").replace("\\%", "").replace("$-$", "").replace("$", "").replace("\\", "")
        toks = re.findall(r"\d+(?:\.\d+)?", v)
        cands = [i + 1 for i, t in enumerate(LOGNORM) if all(re.search(r"(?<![\d.])" + re.escape(k) + r"(?![\d])", t.replace(",", "")) for k in toks)]
        if not cands:
            note[name] = f"from RESEARCH_LOG.md (line not found automatically, hint {hint}: {why})"
            print("WARNING: not found in the log:", name, mac[name])
            continue
        best = min(cands, key=lambda c: abs(c - hint))
        note[name] = f"from RESEARCH_LOG.md line {best}" + ("" if abs(best - hint) < 40 else f" (WARNING: far from the hint {hint})")


def table(name, rows):
    with open(f"{TAB}/A_{name}.tex", "w") as f:
        for r in rows:
            f.write(" & ".join(map(str, r)) + " \\\\\n")


W = ["", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten", "Eleven", "Twelve", "Thirteen", "Fourteen"]
LBW = {5: "Five", 10: "Ten", 20: "Twenty", 40: "Forty"}

# constants of the project used in several studies
LOG("daBar", "0.95", "13-35 (Deflated Sharpe acceptance bar)")
LOG("daAlpha", "0.05", "272-304 (threshold of the permutation p-value)")
LOG("daFee", "0.1\\,\\%", "308-322 (fee per side, MAD studies of October 2026)")
LOG("daFeeHalf", "0.05\\,\\%", "907-914 (fee per side on ETFs and futures)")

# =====================================================================================================================
# A01  plain MAD, bugs fixed, first relaunch of 18 studies   (RESEARCH_LOG.md 2026-06-06, lines 675-770)
fam_dirs = {"momentum": "Plain", "band_momentum": "Band", "regime_momentum": "Regime", "vol_momentum": "Vol"}
fam_log = {"Plain": 300, "Band": 100, "Regime": 300, "Vol": 100}   # log lines 753, 442-500, 760, 360-436 (trials per study)
for fam, key in fam_dirs.items():
    cnt = []
    for f in glob.glob(f"{ROOT}/study/study_{fam}_strategy_*.db"):
        con = sqlite3.connect(f)
        cnt.append(con.execute("select count(*) from trials").fetchone()[0])
        con.close()
    if cnt:
        S(f"daTrials{key}", str(Counter(cnt).most_common(1)[0][0]), "mode of the trial count of the Optuna files in study/ (gitignored)")
        S(f"daStudies{key}", str(len(cnt)), "number of Optuna files in study/ (gitignored)")
    else:
        LOG(f"daTrials{key}", str(fam_log[key]), "753 (300 trials per study) and RESEARCH_LOG.md lines 360-500")
        LOG(f"daStudies{key}", {"Plain": "12", "Band": "6", "Regime": "12", "Vol": "6"}[key], "study/ not available; count from the log")
LOG("daOneDotIR", "26\\,946", "753-760")
LOG("daOneDotSharpe", "1\\,142", "753-760")
LOG("daOneSaneLo", "1.11", "762-764")
LOG("daOneSaneHi", "1.63", "762-764")
table("sane", [["ADA", "1d", "1.11"], ["BTC", "1d", "1.11"], ["DOT", "4h", "1.28"], ["ADA", "4h", "1.18"], ["ADA", "1h", "1.63"]])   # RESEARCH_LOG.md lines 762-764
# regime sanity check, BTC 4h 2022-01 to 2023-06, x=10 y=80 tema   (lines 738-749)
LOG("daOneSanPlainTr", "19", "745")
LOG("daOneSanRegTr", "15", "746")
table("sanity", [["Plain MAD", "19", "867.2", "32.3\\,\\%"], ["Regime MAD (ADX gate)", "15", "1107.7", "32.3\\,\\%"],
                 ["Buy and hold", "--", "588.8", "60.3\\,\\%"]])   # RESEARCH_LOG.md lines 744-748
LOG("daOneSanBhDD", "60.3\\,\\%", "748")

# =====================================================================================================================
# A02  full-span walk-forward, per-timeframe windows, 1d dropped, objective hardening   (lines 505-556)
LOG("daTwoOldMonths", "15", "513")
LOG("daTwoFoldsOneH", "27", "515-519")
LOG("daTwoFoldsFourH", "12", "534")
LOG("daTwoMinTrades", "5", "544-555")
LOG("daTwoIRCap", "3", "544-555")
LOG("daTwoMinFolds", "3", "646-650")
table("folds", [["1h", "train 12 / val 3", "27", "26", "16"], ["4h", "train 18 / val 6", "12", "8", "5"],
                ["1d", "any window", "at most 27", "0", "0"]])   # RESEARCH_LOG.md lines 527-531
LOG("daTwoFoldsOkOneH", "26", "528")
LOG("daTwoFoldsOkFourH", "8", "529")
LOG("daTwoMedTrOneH", "16", "528")
LOG("daTwoMedTrFourH", "5", "529")
LOG("daTwoOldFoldsFourH", "3", "536-538 (3 of 27 folds before the wider window)")

# =====================================================================================================================
# A03  regime gate (MAD + ADX), Sharpe bug, corrected comparison, Merton stress test and its demotion   (lines 557-668, 719-750)
LOG("daThreeBugLo", "16", "566-572")
LOG("daThreeBugHi", "14", "566-572")
LOG("daThreeBugFold", "13.5", "576-579")
LOG("daThreeFixLo", "3", "576-579")
LOG("daThreeFixHi", "1", "576-579")
LOG("daThreeScoreFall", "0.0 to 0.5", "645-651 (best objective fell from 3.0)")
# corrected comparison plain vs regime, median and p90 of the OOS Sharpe over all finite trials   (lines 591-600)
cmp_pr = [("BTC", "1h", -0.50, -0.26, -0.13, 0.47), ("BTC", "4h", -0.01, 0.13, 0.54, 0.58), ("ETH", "1h", -0.25, 0.00, 0.17, 0.49),
          ("ETH", "4h", 0.39, 0.33, 0.79, 0.92), ("BNB", "1h", -0.28, -0.01, 0.12, 0.52), ("BNB", "4h", -0.08, 0.30, 0.55, 1.10)]
table("regime_plain", [[c, t] + [num(v) for v in (a, b, c2, d)] for c, t, a, b, c2, d in cmp_pr])
S("daThreeMedWins", str(sum(1 for r in cmp_pr if r[3] > r[2])), "tally of the table above (log lines 595-600)")
S("daThreePNWins", str(sum(1 for r in cmp_pr if r[5] > r[4])), "tally of the table above (log lines 595-600)")
# Merton stress test: top-10 trials per regime 4h study (files in study/, gitignored)
mfiles = sorted(glob.glob(f"{ROOT}/study/merton_stress_study_regime_momentum_strategy_*_binance_4h.csv"))
if len(mfiles) == 3:
    allm = []
    for f in mfiles:
        d = pd.read_csv(f)
        coin = os.path.basename(f).split("strategy_")[1][:3].title()
        S(f"daMert{coin}", num(d.robustness.max()), "max robustness in the top-10 file of study/ (gitignored)")
        S(f"daMert{coin}Cap", str(int((d.wfo_score >= 2.999).sum())), "trials with the WFO score at the cap, of 10")
        allm.append(d)
    allm = pd.concat(allm)
    S("daMertRho", num(spearmanr(allm.wfo_score, allm.robustness)[0]), "Spearman rho, WFO score vs robustness, 30 trials (3 coins x 10)")
    S("daMertCapMax", num(allm[allm.wfo_score >= 2.999].robustness.max()), "highest robustness among trials with the WFO score at the cap")
else:
    LOG("daMertBnb", "0.49", "620-623")
    LOG("daMertBtc", "0.23", "620-623")
    LOG("daMertEth", "0.17", "620-623")
    LOG("daMertRho", "n/a", "no result file kept")
    LOG("daMertCapMax", "n/a", "no result file kept")
    LOG("daMertBnbCap", "n/a", "no result file kept"); LOG("daMertBtcCap", "n/a", "no result file kept"); LOG("daMertEthCap", "n/a", "no result file kept")
pm = {c: f"{ROOT}/study/merton_stress_study_momentum_strategy_{c}USDT_binance_1d.csv" for c in ("BTC", "ETH")}
if all(os.path.exists(f) for f in pm.values()):
    for c, f in pm.items():
        S(f"daMertPlain{c.title()}", num(pd.read_csv(f).robustness.max()), "max robustness in the top-10 file of study/ (plain 1d, gitignored)")
    S("daMertPlainScore", num(pd.concat([pd.read_csv(f) for f in pm.values()]).wfo_score.min(), 0), "smallest WFO score of these 20 trials (the later cap is 3)")
else:
    LOG("daMertPlainBtc", "0.46", "620 (study/ not available)"); LOG("daMertPlainEth", "0.52", "620 (study/ not available)"); LOG("daMertPlainScore", "13", "620")

# =====================================================================================================================
# A04  neutral band and the three-way verdict   (lines 440-500)
band = [("BTC", "1h", -0.50, -0.13, -0.33, 0.11, -0.26, 0.47), ("BTC", "4h", -0.01, 0.54, -0.14, 0.39, 0.13, 0.58),
        ("ETH", "1h", -0.25, 0.17, -0.13, 0.38, 0.00, 0.49), ("ETH", "4h", 0.39, 0.79, 0.37, 0.60, 0.33, 0.92),
        ("BNB", "1h", -0.28, 0.12, -0.17, 0.37, -0.01, 0.52), ("BNB", "4h", -0.08, 0.55, 0.48, 0.93, 0.30, 1.10)]
table("threeway", [[r[0], r[1]] + [sgn(v) for v in r[2:]] for r in band])   # RESEARCH_LOG.md lines 460-465
S("daFourBandMed", str(sum(1 for r in band if r[4] > r[2])), "tally of the table (log lines 460-465)")
S("daFourRegMed", str(sum(1 for r in band if r[6] > r[2])), "tally of the table (log lines 460-465)")
S("daFourBandPN", str(sum(1 for r in band if r[5] > r[3])), "tally of the table (log lines 460-465)")
S("daFourRegPN", str(sum(1 for r in band if r[7] > r[3])), "tally of the table (log lines 460-465)")
S("daFourPlainPos", str(sum(1 for r in band if r[2] > 0)), "tally: studies with a positive median, plain")
S("daFourBandPos", str(sum(1 for r in band if r[4] > 0)), "tally: studies with a positive median, band")
S("daFourRegPos", str(sum(1 for r in band if r[6] > 0)), "tally: studies with a positive median, regime")
LOG("daFourBestPlain", "0.39", "471-473")
LOG("daFourBestBand", "0.48", "471-473")
LOG("daFourBestRegime", "0.33", "471-473")
LOG("daFourTradesFrom", "93", "449-452")
LOG("daFourTradesLo", "51", "449-452")
LOG("daFourTradesHi", "65", "449-452")
LOG("daFourDDFrom", "41.5\\,\\%", "449-452")
LOG("daFourDDTo", "36\\,\\%", "449-452")

# =====================================================================================================================
# A05  vol-normalised one-parameter MAD and the Deflated Sharpe verdict   (lines 360-436)
vol = [("BTC", "1h", 59, 223, 0.134, 0.247), ("BTC", "4h", 19, 139, 0.172, 0.238), ("ETH", "1h", 40, 304, 0.129, 0.359),
       ("ETH", "4h", 45, 63, 0.229, 0.084), ("BNB", "1h", 25, 434, 0.078, 0.013), ("BNB", "4h", 18, 110, 0.142, 0.007)]
table("voldsr", [[c, t, str(lb), str(n), num(sr, 3), num(d, 3)] for c, t, lb, n, sr, d in vol])   # RESEARCH_LOG.md lines 401-412
S("daFiveMaxDSR", num(max(v[5] for v in vol), 2), "max of the DSR column (log lines 405-410)")
S("daFiveLbLo", str(min(v[2] for v in vol)), "min of the lookback column (log lines 405-410)")
S("daFiveLbHi", str(max(v[2] for v in vol)), "max of the lookback column (log lines 405-410)")
LOG("daFiveTrials", "100", "400")
LOG("daFiveInSampleLo", "0.60", "387-391")
LOG("daFiveInSampleHi", "0.78", "387-391")
LOG("daFiveVolPos", "2", "394-398 (studies with a positive median, of 6)")
LOG("daFiveBestVol", "0.32", "394-398")

# =====================================================================================================================
# A06  meta-labeling on vol-normalised MAD (run_meta.py)   (lines 308-322; results.csv)
rs = CSV("results")
S("daSixRows", str(len(rs)), "rows of results.csv")
S("daSixTrials", str(int(rs.groupby("tf").size().iloc[0])), "cells per timeframe = trial count of the DSR (results.csv)")
S("daSixBestDSR", num(rs.dsr.max()), "max dsr in results.csv")
S("daSixKeptLo", str(int(rs.n_kept.min())), "min n_kept in results.csv")
S("daSixKeptHi", str(int(rs.n_kept.max())), "max n_kept in results.csv")
g10 = rs[(rs.tf == "4h") & (rs.model == "gboost") & (rs.lookback == 10)]
b = g10[g10.thr == 0.5].iloc[0]
S("daSixHeadKurtLo", num(g10["kurt"].min(), 0), "min kurtosis of the three 4h gboost lb10 cells")
S("daSixHeadKurtHi", num(g10["kurt"].max(), 0), "max kurtosis of the three 4h gboost lb10 cells")
S("daSixHeadKept", num(100 * b.mean_kept, 1) + "\\,\\%", "mean kept-trade return of the 4h gboost lb10 thr 0.5 cell, results.csv")
S("daSixHeadAll", num(100 * b.mean_all, 1) + "\\,\\%", "mean return of all trades, same cell")
rows = []
for (tf, md), g in rs.groupby(["tf", "model"]):
    rows.append([tf, "logistic" if md == "logreg" else "boosting", str(len(g)), str(int(g.n_kept.min())) + "--" + str(int(g.n_kept.max())),
                 str(int((g.mean_kept > g.mean_all).sum())), num(g.dsr.max(), 3)])
table("meta_cells", rows)
LOG("daSixAdaptNote", "3--140", "313")

# =====================================================================================================================
# A07  pooled meta-labeling with permutation control   (lines 272-304; results_pooled.csv)
rp = CSV("results_pooled")
S("daSevenCells", str(len(rp)), "rows of results_pooled.csv")
S("daSevenSig", str(int((rp.p_perm < 0.05).sum())), "p_perm below 0.05 in results_pooled.csv")
S("daSevenExpected", num(0.05 * len(rp), 1), "0.05 times the number of cells")
S("daSevenBestDSR", num(rp.dsr.max()), "max dsr in results_pooled.csv")
t5 = rp[(rp.tf == "4h") & (rp.model == "gboost") & (rp.lb == 5) & (rp.thr == 0.5)].iloc[0]
S("daSevenKept", str(int(t5.n_kept)), "n_kept, 4h gboost lb5 thr 0.5")
S("daSevenAll", big(t5.n_all), "n_all, same cell")
S("daSevenMeanKept", num(100 * t5.mean_kept, 1) + "\\,\\%", "mean_kept, same cell")
S("daSevenMeanAll", num(100 * t5.mean_all, 2) + "\\,\\%", "mean_all, same cell")
S("daSevenP", num(t5.p_perm, 3), "p_perm, same cell")
S("daSevenDSR", num(t5.dsr), "dsr, same cell")
t10 = rp[(rp.tf == "4h") & (rp.model == "gboost") & (rp.lb == 10) & (rp.thr == 0.5)].iloc[0]
S("daSevenTenP", num(t10.p_perm, 3), "p_perm, 4h gboost lb10 thr 0.5")
S("daSevenTenDSR", num(t10.dsr), "dsr, 4h gboost lb10 thr 0.5")
S("daSevenOneHBest", num(rp[rp.tf == "1h"].dsr.max()), "max dsr over the 1h cells, results_pooled.csv")
S("daSevenOneHPMed", num(rp[rp.tf == "1h"].p_perm.median(), 2), "median p_perm over the 1h cells, results_pooled.csv")
S("daSevenSigOneH", str(int(((rp.p_perm < 0.05) & (rp.tf == "1h")).sum())), "cells with p_perm below 0.05 that are 1h (the log says all but one are 4h boosting)")
S("daSevenSigGb", str(int(((rp.p_perm < 0.05) & (rp.tf == "4h") & (rp.model == "gboost")).sum())), "cells with p_perm below 0.05 that are 4h boosting")
S("daThrLo", num(rs.thr.min()), "lowest veto threshold, results.csv"); S("daThrHi", num(rs.thr.max()), "highest veto threshold, results.csv")
LOG("daSevenTrials", "18", "272 (DSR trials per timeframe)")
LOG("daSevenDraws", "2000", "272 (random vetoes drawn)")
LOG("daSevenMedKeptA", "$-$0.9\\,\\%", "283-286")
LOG("daSevenMedKeptB", "$-$1.8\\,\\%", "283-286")
LOG("daSevenWinLo", "30\\,\\%", "283-286")
LOG("daSevenWinHi", "43\\,\\%", "283-286")
LOG("daSevenTrimLo", "+1.0\\,\\%", "287-290 (mean without the 3 best trades)")
LOG("daSevenTrimHi", "+1.5\\,\\%", "287-290 (mean without the 3 best trades)")
table("pooled", [[r.tf, r.model, str(int(r.lb)), num(r.thr, 2), str(int(r.n_kept)), pct(r.mean_all, 2), pct(r.mean_kept, 1), num(r.p_perm, 3), num(r.dsr, 2)]
                 for r in rp[(rp.model == "gboost") & (rp.tf == "4h")].itertuples()])

# =====================================================================================================================
# A08  regime filter vs ML filter on a portfolio curve (run_regime_study.py)   (lines 120-154; regime_dz_*.csv)
def reg(tf, lb): return CSV(f"regime_dz_{tf}_lb{lb}", index_col=0)
R4 = {lb: reg("4h", lb) for lb in (5, 10, 20)}
labels = {"buy&hold": "Buy and hold", "base": "All MAD trades", "adx": "ADX above 25", "rvrel": "Volatility rule", "gboost": "Boosting model",
          "gb&adx": "Boosting and ADX"}
rows = []
for k, lab in labels.items():
    rows.append([lab] + [num(R4[lb].loc[k, "sharpe"]) for lb in (5, 10, 20)] + [pct0(R4[lb].loc[k, "maxdd"]) for lb in (5, 10, 20)] +
                [pct0(R4[lb].loc[k, "in_mkt"]) for lb in (5, 10, 20)])
table("regime_ml", rows)
for lb in (5, 10, 20):
    S(f"daEightBase{LBW[lb]}", num(R4[lb].loc["base", "sharpe"]), f"regime_dz_4h_lb{lb}.csv")
    S(f"daEightGb{LBW[lb]}", num(R4[lb].loc["gboost", "sharpe"]), f"regime_dz_4h_lb{lb}.csv")
    S(f"daEightGbDD{LBW[lb]}", pct0(R4[lb].loc["gboost", "maxdd"]), f"regime_dz_4h_lb{lb}.csv")
    S(f"daEightBaseDD{LBW[lb]}", pct0(R4[lb].loc["base", "maxdd"]), f"regime_dz_4h_lb{lb}.csv")
    S(f"daEightGbMkt{LBW[lb]}", pct0(R4[lb].loc["gboost", "in_mkt"]), f"regime_dz_4h_lb{lb}.csv")
S("daEightAdxFive", num(R4[5].loc["adx", "sharpe"]), "regime_dz_4h_lb5.csv")
S("daEightRvFive", num(R4[5].loc["rvrel", "sharpe"]), "regime_dz_4h_lb5.csv")
S("daEightGbOneHFive", num(reg("1h", 5).loc["gboost", "sharpe"]), "regime_dz_1h_lb5.csv")
S("daEightGbOneHTen", num(reg("1h", 10).loc["gboost", "sharpe"]), "regime_dz_1h_lb10.csv")
S("daEightGbOneHKeep", pct0(reg("1h", 5).loc["gboost", "in_mkt"]) + "--" + pct0(reg("1h", 10).loc["gboost", "in_mkt"]), "in-market share, 1h boosting, lb5 and lb10")
S("daEightGbTrLo", str(int(min(R4[lb].loc["gboost", "n_trades"] for lb in (5, 10, 20)))), "trades kept by boosting, 4h")
S("daEightGbTrHi", str(int(max(R4[lb].loc["gboost", "n_trades"] for lb in (5, 10, 20)))), "trades kept by boosting, 4h")
S("daEightGbAdxFive", num(R4[5].loc["gb&adx", "sharpe"]), "regime_dz_4h_lb5.csv")
LOG("daEightPermLo", "68\\,\\%", "128-134 (boosting beats random vetoes on drawdown)")
LOG("daEightPermHi", "88\\,\\%", "128-134")
LOG("daEightPermSharpe", "99\\,\\%", "128-134 (on Sharpe)")
LOG("daEightAucLo", "0.59", "135-140")
LOG("daEightAucHi", "0.63", "135-140")
LOG("daEightBlockLo", "0.96", "128-134 (week-block P(Sharpe above base))")
LOG("daEightBlockHi", "0.99", "128-134")

# =====================================================================================================================
# A09  one-parameter dz rule vs ML, weekly DSR correction, replication, per asset   (lines 8-116)
DZ = [("base", "All MAD trades"), ("dz>q50", "dz above 0.50 quantile"), ("dz>q67", "dz above 0.67 quantile"), ("dz>q80", "dz above 0.80 quantile"),
      ("dz67&vol", "0.67 quantile and volume")]
rows = []
for k, lab in DZ:
    rows.append([lab] + [num(R4[lb].loc[k, "sharpe"]) for lb in (5, 10, 20)] + [pct0(R4[lb].loc[k, "maxdd"]) for lb in (5, 10, 20)] +
                [str(int(R4[lb].loc[k, "n_trades"])) for lb in (5, 10, 20)])
table("dz", rows)
for lb in (5, 10, 20):
    S(f"daNineQ{LBW[lb]}", num(R4[lb].loc["dz>q67", "sharpe"]), f"regime_dz_4h_lb{lb}.csv")
    S(f"daNineQV{LBW[lb]}", num(R4[lb].loc["dz67&vol", "sharpe"]), f"regime_dz_4h_lb{lb}.csv")
    S(f"daNineQDD{LBW[lb]}", pct0(R4[lb].loc["dz>q67", "maxdd"]), f"regime_dz_4h_lb{lb}.csv")
    S(f"daNineQVDD{LBW[lb]}", pct0(R4[lb].loc["dz67&vol", "maxdd"]), f"regime_dz_4h_lb{lb}.csv")
    S(f"daNineQMkt{LBW[lb]}", pct0(R4[lb].loc["dz>q67", "in_mkt"]), f"regime_dz_4h_lb{lb}.csv")
S("daNineTrLo", str(int(min(R4[lb].loc[k, "n_trades"] for lb in R4 for k in ("dz>q67", "dz67&vol")))), "trades, dz>q67 and dz67&vol, 4h")
S("daNineTrHi", str(int(max(R4[lb].loc[k, "n_trades"] for lb in R4 for k in ("dz>q67", "dz67&vol")))), "trades, dz>q67 and dz67&vol, 4h")
for lb in (5, 10):
    S(f"daNineOneHBase{LBW[lb]}", num(reg("1h", lb).loc["base", "sharpe"]), "regime_dz_1h file")
    S(f"daNineOneHQ{LBW[lb]}", num(reg("1h", lb).loc["dz>q67", "sharpe"]), "regime_dz_1h file")
    S(f"daNineOneHQV{LBW[lb]}", num(reg("1h", lb).loc["dz67&vol", "sharpe"]), "regime_dz_1h file")
S("daNineOneHQEighty", num(reg("1h", 5).loc["dz>q80", "sharpe"]), "regime_dz_1h_lb5.csv: the only positive 1h dz rule")
# weekly DSR recomputed from series_dev_4h_lb*.csv (equal-weight portfolio, 1 + r compounded by calendar week)
rows = []
for lb, ks in ((5, ("dz>q67", "dz67&vol")), (10, ("dz>q67", "dz67&vol")), (20, ("dz>q67", "dz67&vol"))):
    sd = CSV(f"series_dev_4h_lb{lb}", index_col=0, parse_dates=True)
    for k in ks:
        w = (1 + sd[k]).groupby(sd.index.to_period("W")).prod() - 1
        sh = w.mean() / w.std(ddof=1)
        d = [deflated_sharpe_ratio(sh, nt, len(w), skew(w), kurtosis(w, fisher=False)) for nt in (36, 100, 300)]
        rows.append([str(lb), k.replace("dz67&vol", "0.67 quantile and volume").replace("dz>q67", "0.67 quantile"), str(len(w))] + [num(x) for x in d])
        key = f"daNineW{LBW[lb]}{'V' if '&' in k else 'Q'}"
        S(key + "A", num(d[0]), f"weekly DSR, 36 trials, series_dev_4h_lb{lb}.csv")
        S(key + "B", num(d[1]), f"weekly DSR, 100 trials, series_dev_4h_lb{lb}.csv")
        S(key + "C", num(d[2]), f"weekly DSR, 300 trials, series_dev_4h_lb{lb}.csv")
        S(key + "N", str(len(w)), f"weeks, series_dev_4h_lb{lb}.csv")
table("dz_dsr", rows)
LOG("daNineTradeDSR", "0.98", "13-19 (trade-level DSR, retracted at line 39)")
LOG("daNineTrialsFirst", "36", "13-14 (2 timeframes x 3 lookbacks x 6 rules, counted by hand)")
LOG("daNineTrialsMore", "100", "46-48 (the thread had run more like 100 configurations)")
# replication on SOL / XRP / LINK, 4h rebuilt from 1h; no result file kept for this table
repl = [("5", 0.43, 0.23, -0.07, -0.37, "0.01 / 0.00"), ("10", 0.64, 0.94, 1.04, 0.76, "0.38 / 0.23"), ("20", 0.75, 1.35, 1.39, 1.06, "0.65 / 0.47")]
table("repl", [[a] + [sgn(v) for v in (b, c, d, e)] + [f] for a, b, c, d, e, f in repl])   # RESEARCH_LOG.md lines 66-70
LOG("daNineReplFive", "$-$0.07", "68 (lb5, dz and volume, new assets)")
LOG("daNineReplFiveBase", "0.43", "68")
LOG("daNineReplMaxDSR", "0.65", "70 (largest weekly DSR on the new assets, 36 trials)")
LOG("daNineGrowthBH", "0.73", "78-80 (original five, lb5, growth of $1)")
LOG("daNineGrowthAll", "0.77", "78-80")
LOG("daNineGrowthGb", "1.47", "78-80")
LOG("daNineGrowthDz", "3.11", "78-80")
LOG("daNineGrowthDzV", "3.89", "78-80")
LOG("daNineBlockLo", "0.85", "25-22 (week-block bootstrap P(Sharpe above base) at lb20)")
LOG("daNineBlockHi", "1.00", "25-22 (week-block bootstrap, lb5)")
LOG("daNinePermLo", "92\\,\\%", "25-22 (beats random vetoes on Sharpe at 4h, lb20)")
LOG("daNinePermHi", "100\\,\\%", "25-22 (lb5)")
LOG("daNineDDRandLo", "30\\,\\%", "28-26 (lb20: share of random vetoes beaten on drawdown)")
LOG("daNineDDRandHi", "78\\,\\%", "28-26 (lb5)")
# per asset
pa = CSV("per_asset")
rows = []
for a in ["BTC", "ETH", "BNB", "ADA", "DOT", "SOL", "XRP", "LINK"]:
    g = pa[pa.asset == a]
    bh = g[g.strategy == "buy&hold"].iloc[0]
    r5 = g[g.strategy == "rule lb5"].iloc[0]; r10 = g[g.strategy == "rule lb10"].iloc[0]
    star = "$^{*}$" if a in ("BNB", "ADA", "DOT") else ""
    rows.append([a + star, num(bh.final), num(bh.sharpe), num(r5.final), num(r5.sharpe), num(r10.final), num(r10.sharpe),
                 pct0(r5.in_mkt) + " / " + pct0(r10.in_mkt)])
table("per_asset", rows)
def per(lb, col):
    n = 0
    for a in pa.asset.unique():
        g = pa[pa.asset == a]
        bh = g[g.strategy == "buy&hold"].iloc[0]; r = g[g.strategy == f"rule lb{lb}"].iloc[0]
        n += r[col] > bh[col]
    return n
S("daNinePaFinFive", str(per(5, "final")), "assets where the lb5 rule ends above buy and hold, per_asset.csv")
S("daNinePaFinTen", str(per(10, "final")), "same, lb10")
S("daNinePaShFive", str(per(5, "sharpe")), "assets where the lb5 rule has a higher Sharpe, per_asset.csv")
S("daNinePaShTen", str(per(10, "sharpe")), "same, lb10")
r = pa[pa.strategy.isin(["rule lb5", "rule lb10"])]
S("daNinePaMktLo", pct0(r.in_mkt.min()), "min share of time invested, per_asset.csv")
S("daNinePaMktHi", pct0(r.in_mkt.max()), "max share of time invested, per_asset.csv")
S("daNineSolFive", num(pa[(pa.asset == "SOL") & (pa.strategy == "rule lb5")].final.iloc[0]), "per_asset.csv")
S("daNineSolTen", num(pa[(pa.asset == "SOL") & (pa.strategy == "rule lb10")].final.iloc[0]), "per_asset.csv")

# =====================================================================================================================
# A10  lookback ensemble, exposure-matched drawdown, frozen forward test   (lines 210-233)
ep = CSV("ensemble_pooled", index_col=0)
e_lab = {"buy&hold (100%)": "Buy and hold, fully invested", "buy&hold x0.19 (const)": "Buy and hold, constant 0.19 of capital",
         "vol-managed b&h (avg 0.19)": "Volatility-managed buy and hold", "all-trades ensemble": "All MAD trades, ensemble",
         "all-trades x0.41 (matched)": "All MAD trades, scaled to the same exposure", "rule ensemble": "dz and volume rule, ensemble"}
S("daTenExpo", pct0(0.19), "exposure of the rule ensemble: 0.19 is the label of ensemble_pooled.csv; log line 225")
rows = []
for k, lab in e_lab.items():
    x = ep.loc[k]
    rows.append([lab.replace("0.19", "the rule exposure"), num(x["final"]), pct(x["ann"]), num(x["sharpe"]), pct0(x["maxdd"]), num(x["weekly DSR (12 trials)"])])
table("ens_pooled", rows)
re_, bh_, vm_ = ep.loc["rule ensemble"], ep.loc["buy&hold (100%)"], ep.loc["buy&hold x0.19 (const)"]
S("daTenRuleSh", num(re_.sharpe), "ensemble_pooled.csv"); S("daTenRuleDD", pct0(re_.maxdd), "ensemble_pooled.csv")
S("daTenRuleFinal", num(re_["final"]), "ensemble_pooled.csv"); S("daTenRuleAnn", pct(re_.ann), "ensemble_pooled.csv")
S("daTenRuleDSR", num(re_["weekly DSR (12 trials)"]), "ensemble_pooled.csv")
S("daTenBhSh", num(bh_.sharpe), "ensemble_pooled.csv"); S("daTenBhDD", pct0(bh_.maxdd), "ensemble_pooled.csv")
S("daTenBhFinal", num(bh_["final"]), "ensemble_pooled.csv")
S("daTenBhScaledDD", pct0(vm_.maxdd), "ensemble_pooled.csv, buy and hold times the exposure")
S("daTenBhScaledAnn", pct(vm_.ann), "ensemble_pooled.csv")
S("daTenAllDD", pct0(ep.loc["all-trades x0.41 (matched)", "maxdd"]), "ensemble_pooled.csv, all trades scaled to the same exposure")
S("daTenVmSh", num(ep.loc["vol-managed b&h (avg 0.19)", "sharpe"]), "ensemble_pooled.csv")
S("daTenVmDD", pct0(ep.loc["vol-managed b&h (avg 0.19)", "maxdd"]), "ensemble_pooled.csv")
epa = CSV("ensemble_per_asset")
ens_ok = 0; rows = []
for a in ["BTC", "ETH", "BNB", "ADA", "DOT", "SOL", "XRP", "LINK"]:
    g = epa[epa.asset == a].set_index("strat")
    ens_ok += g.loc["rule ensemble", "sharpe"] > g.loc["buy&hold", "sharpe"]
    rows.append([a, num(g.loc["buy&hold", "sharpe"]), num(g.loc["rule ensemble", "sharpe"]), num(g.loc["buy&hold", "final"]), num(g.loc["rule ensemble", "final"]),
                 pct0(g.loc["rule ensemble", "expo"])])
table("ens_assets", rows)
S("daTenEnsWins", str(int(ens_ok)), "assets where the ensemble Sharpe beats buy and hold, ensemble_per_asset.csv")
sp = lambda s: epa[epa.strat == s].sharpe
S("daTenSpreadFive", num(sp("rule lb5").std(ddof=1)), "standard deviation of the Sharpe across the 8 assets, lb5, ensemble_per_asset.csv")
S("daTenSpreadEns", num(sp("rule ensemble").std(ddof=1)), "same, ensemble")
for lb in (5, 10, 20):
    S(f"daTenWins{LBW[lb]}", str(int(sum(epa[(epa.strat == f"rule lb{lb}") & (epa.asset == a)].sharpe.iloc[0] > epa[(epa.strat == "buy&hold") & (epa.asset == a)].sharpe.iloc[0] for a in epa.asset.unique()))),
      f"assets where the lb{lb} rule beats buy and hold on Sharpe, ensemble_per_asset.csv")
# frozen forward test
fr = json.load(open(f"{R}/frozen_rule.json"))
S("daTenFreezeDate", fr["freeze"] if "freeze" in fr else "2026-02-28", "frozen_rule.json")
S("daTenQuant", num(fr["quantile"]), "frozen_rule.json")
for lb in ("5", "10", "20"):
    S(f"daTenThr{LBW[int(lb)]}", num(fr["dz_threshold"][lb], 3), "frozen_rule.json")
fp = CSV("frozen_per_asset")
rows = []
for a in ["BTC", "ETH", "BNB", "ADA", "DOT", "SOL", "XRP", "LINK"]:
    g = fp[fp.asset == a].set_index("strat")
    rows.append([a, num(g.loc["buy&hold", "final"]), pct0(g.loc["buy&hold", "maxdd"]), num(g.loc["all-trades ensemble", "final"]),
                 num(g.loc["rule ensemble", "final"]), pct0(g.loc["rule ensemble", "maxdd"]), pct0(g.loc["rule ensemble", "expo"])])
table("frozen", rows)
S("daTenFrozenBeat", str(int(sum(fp[(fp.asset == a) & (fp.strat == "rule ensemble")].final.iloc[0] > fp[(fp.asset == a) & (fp.strat == "buy&hold")].final.iloc[0] for a in fp.asset.unique()))),
  "coins where the frozen rule ends above buy and hold, frozen_per_asset.csv")
S("daTenFrozenBeatAll", str(int(sum(fp[(fp.asset == a) & (fp.strat == "rule ensemble")].final.iloc[0] > fp[(fp.asset == a) & (fp.strat == "all-trades ensemble")].final.iloc[0] for a in fp.asset.unique()))),
  "coins where the frozen rule ends above the all-trades ensemble, frozen_per_asset.csv")
LOG("daTenFwdKeptFive", "106", "231 (trades kept by the frozen rule, lb5)")
LOG("daTenFwdKeptTen", "64", "231")
LOG("daTenFwdKeptTwenty", "33", "231")
LOG("daTenFwdMeanFive", "+0.19\\,\\%", "231")
LOG("daTenFwdMeanTen", "+0.04\\,\\%", "231")
LOG("daTenFwdMeanTwenty", "$-$0.15\\,\\%", "231")
LOG("daTenFwdAllLo", "$-$0.36\\,\\%", "231 (mean net per trade of all MAD trades, worst)")
LOG("daTenFwdAllHi", "$-$0.23\\,\\%", "231 (best)")
LOG("daTenFwdSharpe", "0.13", "232 (pooled ensemble, frozen forward window)")
LOG("daTenFwdDD", "$-$9.7\\,\\%", "232")
LOG("daTenFwdFinal", "1.006", "232")
LOG("daTenFwdBhSharpe", "0.45", "232")
LOG("daTenFwdBhDD", "$-$33.5\\,\\%", "232")
LOG("daTenFwdBhFinal", "1.068", "232")
LOG("daTenFwdAllSharpe", "$-$0.39", "233")
LOG("daTenFwdAllDD", "$-$25\\,\\%", "233")
LOG("daTenFwdAllFinal", "0.90", "233")
# check: buy and hold forward window recomputed from ensemble_series.csv (bars from 2026-02-28)
es = CSV("ensemble_series", index_col=0, parse_dates=True)
fw = es[es.index >= "2026-02-28"]["buy&hold (100%)"] if "buy&hold (100%)" in es.columns else None
if fw is not None:
    S("daTenFwdBhCheck", num((1 + fw).prod(), 3), "check: buy and hold final value recomputed from ensemble_series.csv, bars from the freeze date")

# =====================================================================================================================
# A11  MAD-Velocity paper and signal on crypto   (lines 851-860; velocity_crypto.csv)
vc = CSV("velocity_crypto")
tfn = {"1d": "1d", "4h": "4h"}
vn = {"confirmed": "Confirmed (MAD)", "velocity": "Velocity", "anticipatory": "Anticipatory"}
rows = []
for r in vc.itertuples():
    rows.append([r.tf, vn[r.variant], str(int(r.trades)), pct(r.mean_net, 1), pct0(r.win), pct0(r.cagr), num(r.sharpe), pct0(r.maxdd), pct0(r.expo),
                 num(r.bhxe_cagr * 100, 1) + "\\,\\%", num(r.dsr6)])
table("velocity", rows)
S("daElevenBhSharpe", num(vc.bh_sharpe.iloc[0]), "velocity_crypto.csv, daily buy and hold")
S("daElevenBhCagr", pct0(vc.bh_cagr.iloc[0]), "velocity_crypto.csv")
S("daElevenBestSharpe", num(vc.sharpe.max()), "max Sharpe over the 6 rows")
S("daElevenBestDSR", num(vc.dsr6.max()), "max dsr6 over the 6 rows")
S("daElevenWorstDD", pct0(vc.maxdd.min()), "worst max drawdown over the 6 rows")
S("daElevenBestDD", pct0(vc.maxdd.max()), "best (smallest) drawdown over the 6 rows")
S("daElevenYearsPos", str(int(vc.years_pos.iloc[0])), "years with a positive return, velocity_crypto.csv")
S("daElevenYears", str(int(vc.years.iloc[0])), "years in the sample, velocity_crypto.csv")
S("daElevenBeatBh", str(int((vc.sharpe > vc.bh_sharpe).sum())), "rows whose Sharpe is above the buy-and-hold Sharpe of the same bar size")
S("daElevenMeanNetLo", pct(vc.mean_net.min(), 1), "min net mean per trade, velocity_crypto.csv")
S("daElevenMeanNetHi", pct(vc.mean_net.max(), 1), "max net mean per trade, velocity_crypto.csv")
S("daElevenConfTrades", str(int(vc[(vc.tf == "1d") & (vc.variant == "confirmed")].trades.iloc[0])), "velocity_crypto.csv")
LOG("daElevenMcnemar", "0.021", "851-853 (paper: McNemar p among about 7 variants, no correction)")
LOG("daElevenHeadline", "13.4\\,\\%", "851-853 (paper: headline index CAGR)")
LOG("daElevenHeadlineBase", "10.9\\,\\%", "851-853")

# =====================================================================================================================
# A12  MAD on other asset classes (run_otherassets.py)   (lines 907-914; otherassets_*.csv)
oa = CSV("otherassets_summary")
lo = oa[oa.side == "long"]
S("daTwelveRows", str(len(lo)), "long-only rows of otherassets_summary.csv")
S("daTwelveClasses", str(lo.group.nunique()), "groups in otherassets_summary.csv (14 asset classes plus ETF all, FUT all)" )
S("daTwelveSigLow", str(int((lo.p_perm < 0.05).sum())), "long-only rows with p_perm below 0.05")
S("daTwelveSigHigh", str(int((lo.p_perm > 0.95).sum())), "long-only rows with p_perm above 0.95")
S("daTwelveSharpeSig", str(int((lo.p_sharpe < 0.05).sum())), "long-only rows with p_sharpe below 0.05")
S("daTwelveChance", num(0.05 * len(lo), 1), "0.05 times the number of long-only rows")
pp = CSV("otherassets_peras")
S("daTwelvePerAsset", str(pp.asset.nunique()), "assets in otherassets_peras.csv")
S("daTwelvePerLTwenty", str(int((pp[pp.spec == "L20"].p_perm < 0.05).sum())), "assets with p_perm below 0.05, L20")
S("daTwelvePerEns", str(int((pp[pp.spec == "ens"].p_perm < 0.05).sum())), "assets with p_perm below 0.05, ensemble")
S("daTwelvePerChance", num(0.05 * pp.asset.nunique(), 1), "0.05 times the number of assets")
e20 = lo[(lo.group == "ETF all") & (lo.spec == "L20")].iloc[0]
S("daTwelveEtfSh", num(e20.sharpe), "otherassets_summary.csv, ETF all, L20, long")
S("daTwelveEtfBhSh", num(e20.bh_sharpe), "same")
S("daTwelveEtfExpo", pct0(e20.expo), "same")
S("daTwelveEtfDD", pct0(e20.dd), "same"); S("daTwelveEtfBhDD", pct0(e20.bh_dd), "same")
S("daTwelveEtfGross", pct(e20.gross, 1), "same (mean gross annual return of the rule)")
S("daTwelveEtfNull", pct(e20["null"], 1), "same (mean of the circular-shift null)")
S("daTwelveEtfPMean", num(e20.p_perm, 2), "same"); S("daTwelveEtfPSharpe", num(e20.p_sharpe, 2), "same")
S("daTwelveEtfDSR", num(e20.dsr), "same (weekly DSR, 10 trials)")
ls_ = oa[(oa.side == "long/short") & (oa.spec == "L20")].set_index("group")
S("daTwelveLsEtf", num(ls_.loc["ETF all", "sharpe"]), "long/short, ETF all, L20"); S("daTwelveLsFut", num(ls_.loc["FUT all", "sharpe"]), "long/short, FUT all, L20")
f20 = lo[(lo.group == "FUT all") & (lo.spec == "L20")].iloc[0]
S("daTwelveFutSh", num(f20.sharpe), "long, FUT all, L20"); S("daTwelveFutBhSh", num(f20.bh_sharpe), "same")
S("daTwelveFutPMean", num(f20.p_perm, 2), "same")
rows = []
for g in ["ETF equity", "ETF bonds", "ETF commodities", "ETF currencies", "FUT equity index", "FUT rates", "FUT currencies", "FUT energy", "FUT metals", "FUT grains", "FUT softs",
          "FUT livestock", "ETF all", "FUT all"]:
    x = lo[(lo.group == g) & (lo.spec == "L20")].iloc[0]
    rows.append([g, str(int(x.n_assets)), num(x.sharpe), num(x.bh_sharpe), pct0(x.dd), pct0(x.bh_dd), num(x.p_perm, 2), num(x.p_sharpe, 2)])
table("oa_groups", rows)
oc = CSV("otherassets_costs"); oc = oc[(oc.group == "ETF all") & (oc.side == "long")]
ocf = CSV("otherassets_costs"); ocf = ocf[(ocf.group == "FUT all") & (ocf.side == "long")]
table("oa_costs", [[num(100 * a.fee, 2) + "\\,\\%", num(a.sharpe), pct0(a.dd), num(b.sharpe), pct0(b.dd)] for a, b in zip(oc.itertuples(), ocf.itertuples())])
S("daTwelveCostZero", num(oc.sharpe.iloc[0]), "otherassets_costs.csv"); S("daTwelveCostTen", num(oc.sharpe.iloc[-1]), "otherassets_costs.csv")
sig = lo[lo.p_sharpe < 0.05]
S("daTwelveSigFutEq", str(int((sig.group == "FUT equity index").sum())), "of the p_sharpe rows below 0.05, how many are FUT equity index")
LOG("daTwelveEtfCount", "35", "907-908 (the docstring of run_otherassets.py says 36)")
LOG("daTwelveFutCount", "40", "907-908")

# =====================================================================================================================
# A13  literature review and long-horizon trend with volatility targeting (run_tsmom.py)   (lines 916-922; tsmom_summary.csv)
ts = CSV("tsmom_summary")
tl = ts[ts.side == "long"]
t75 = ts[(ts.group == "ALL 75")]
SIG = {"ts252": "Twelve months", "ts126": "Six months", "mad63": "MAD, 63 days", "ens": "Average of three"}
rows = []
for k, lab in SIG.items():
    x = t75[(t75.sig == k) & (t75.side == "long")].iloc[0]
    rows.append([lab, num(x.sharpe), num(x.bench_sharpe), pct0(x.dd), pct0(x.bench_dd), pct(x.vol, 1), num(x.p_mean, 3), num(x.p_sharpe, 3), num(x.dsr, 3)])
table("tsmom", rows)
x = t75[(t75.sig == "ts252") & (t75.side == "long")].iloc[0]
S("daThirteenSh", num(x.sharpe), "tsmom_summary.csv, ALL 75, ts252, long"); S("daThirteenBh", num(x.bench_sharpe), "same")
S("daThirteenDD", pct0(x.dd), "same"); S("daThirteenBhDD", pct0(x.bench_dd), "same"); S("daThirteenVol", pct(x.vol, 1), "same")
S("daThirteenPMean", num(x.p_mean, 3), "same"); S("daThirteenPSharpe", num(x.p_sharpe, 3), "same"); S("daThirteenDSR", num(x.dsr, 3), "same")
S("daThirteenMadSh", num(t75[(t75.sig == "mad63") & (t75.side == "long")].sharpe.iloc[0]), "same, mad63")
S("daThirteenMadP", num(t75[(t75.sig == "mad63") & (t75.side == "long")].p_sharpe.iloc[0], 2), "same, mad63")
cls = tl[~tl.group.isin(["ETF all", "FUT all", "ALL 75"])]
S("daThirteenRows", str(len(tl)), "long-only rows of tsmom_summary.csv (15 groups x 4 signals)")
S("daThirteenPMeanSig", str(int((tl.p_mean < 0.05).sum())), "long-only rows with p_mean below 0.05")
S("daThirteenPSharpeSig", str(int((tl.p_sharpe < 0.05).sum())), "long-only rows with p_sharpe below 0.05")
S("daThirteenChance", num(0.05 * len(tl), 0), "0.05 times the number of long-only rows")
t2 = cls[cls.sig == "ts252"]
S("daThirteenClasses", str(len(t2)), "asset classes (groups other than ETF all, FUT all, ALL 75)")
S("daThirteenShWins", str(int((t2.sharpe > t2.bench_sharpe).sum())), "classes where the 12-month Sharpe is above the benchmark")
S("daThirteenDDWins", str(int((t2.dd > t2.bench_dd).sum())), "classes where the 12-month drawdown is smaller than the benchmark")
fa = ts[(ts.group == "FUT all") & (ts.sig == "ts252") & (ts.side == "long")].iloc[0]
S("daThirteenFutSh", num(fa.sharpe), "FUT all, ts252, long"); S("daThirteenFutBh", num(fa.bench_sharpe), "same")
S("daThirteenFutPM", num(fa.p_mean, 3), "same"); S("daThirteenFutPS", num(fa.p_sharpe, 3), "same")
lsa = ts[(ts.group == "ALL 75") & (ts.sig == "ts252") & (ts.side == "long/short")].iloc[0]
S("daThirteenLsSh", num(lsa.sharpe), "ALL 75, ts252, long/short"); S("daThirteenLsP", num(lsa.p_mean, 3), "same")
S("daThirteenFee", num(x.sharpe_fee10), "ALL 75, ts252, long, Sharpe at 0.1 % per side (main run: 0.05 %, FEE in run_tsmom.py)")
LOG("daThirteenAvramov", "21 / 200", "916-919 (days of the short and long average in the 2023 equity paper)")

# =====================================================================================================================
# A14  12-month signal on crypto (run_tsmom_crypto.py)   (lines 924-929; tsmom_crypto_summary.csv)
tc = CSV("tsmom_crypto_summary")
tcl = tc[tc.side == "long"]
rows = []
for g, gl in (("BTC", "Bitcoin"), ("8 coins", "8 coins"), ("50 perps", "50 perpetuals")):
    for k, lab in (("ts252", "12 months"), ("ts126", "6 months"), ("mad63", "MAD, 63 days"), ("ens", "Average")):
        x = tcl[(tcl.group == g) & (tcl.sig == k)].iloc[0]
        rows.append([gl if k == "ts252" else "", lab, num(x.sharpe), num(x.bench_sharpe), pct0(x.dd), pct0(x.bench_dd), num(x.p_mean, 2), num(x.p_sharpe, 2)])
table("tsmom_crypto", rows)
for g, key in (("BTC", "Btc"), ("8 coins", "Eight"), ("50 perps", "Fifty")):
    x = tcl[(tcl.group == g) & (tcl.sig == "ts252")].iloc[0]
    S(f"daFourteen{key}Sh", num(x.sharpe), f"tsmom_crypto_summary.csv, {g}, ts252, long"); S(f"daFourteen{key}Bh", num(x.bench_sharpe), "same")
    S(f"daFourteen{key}DD", pct0(x.dd), "same"); S(f"daFourteen{key}BhDD", pct0(x.bench_dd), "same")
    S(f"daFourteen{key}P", num(x.p_mean, 2), "same"); S(f"daFourteen{key}PS", num(x.p_sharpe, 2), "same")
x = tcl[(tcl.group == "8 coins") & (tcl.sig == "ts252")].iloc[0]
S("daFourteenEightRet", pct(x.ret, 1), "8 coins, ts252, long (annual return)"); S("daFourteenEightBhRet", pct(x.bench_ret, 1), "same (benchmark)")
S("daFourteenEightDSR", num(x.dsr), "same"); S("daFourteenEightTurn", num(x.turnover, 1), "same (turnover, times the capital per year)")
S("daFourteenEightFee", num(x.sharpe_fee05, 2), "same, Sharpe at 0.05 % per side ")
S("daFourteenEightFeeTen", num(x.sharpe, 2), "same, main run at 0.1 % per side (FEE = 0.001 in run_tsmom_crypto.py)")
x = tcl[(tcl.group == "50 perps") & (tcl.sig == "ts252")].iloc[0]
S("daFourteenFiftyHalfA", num(x.sh_h1, 2), "50 perps, first half"); S("daFourteenFiftyHalfB", num(x.sh_h2, 2), "50 perps, second half")
S("daFourteenFiftySix", num(tcl[(tcl.group == "50 perps") & (tcl.sig == "ts126")].sharpe.iloc[0]), "50 perps, ts126")
S("daFourteenFiftyMad", num(tcl[(tcl.group == "50 perps") & (tcl.sig == "mad63")].sharpe.iloc[0]), "50 perps, mad63")
S("daFourteenRows", str(len(tcl)), "long-only rows of tsmom_crypto_summary.csv")
S("daFourteenSig", str(int(((tcl.p_mean < 0.05) | (tcl.p_sharpe < 0.05)).sum())), "long-only rows with p_mean or p_sharpe below 0.05")
S("daFourteenPMin", num(tcl.p_mean.min(), 2), "smallest p_mean of the long-only rows")
tcs = tc[tc.side == "long/short"]
S("daFourteenLsEight", num(tcs[(tcs.group == "8 coins") & (tcs.sig == "ts252")].sharpe.iloc[0]), "8 coins, ts252, long/short")

# =====================================================================================================================
# write the macros file (sorted, with the comment of each macro)
resolve_log_lines()
with open(f"{OUT}/detail_A_macros.tex", "w") as f:
    f.write("% Generated by build_detail_A.py from src/meta_labeling/results/*, study/* (if present) and RESEARCH_LOG.md. Do not edit.\n")
    for k in sorted(mac):
        assert k.replace("da", "", 1).isalpha() and k.startswith("da"), k
        f.write(f"\\newcommand{{\\{k}}}{{{mac[k]}}}% {note.get(k, '')}\n")
print(f"{len(mac)} macros, tables:", ", ".join(sorted(os.path.basename(p) for p in glob.glob(f'{TAB}/A_*.tex'))))
