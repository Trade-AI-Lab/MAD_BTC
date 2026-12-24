"""Numbers script of chapter D ("Survivorship-free universe") of Part II of the 2026-12-24 detailed report.
Reads (read-only): src/meta_labeling/results/pit_universe.json, results/pit_universe_trades.csv, data/perp_pit/manifest.csv, data/perp_pit/exchange_info.csv.
Computes: counts of the universe (manifest, exchangeInfo), group / year summaries from the trade file (checked against pit_universe.json), and the
post-hoc OLD-minus-NEW difference with a week-block bootstrap (fixed seed). Nothing is downloaded or refitted.
Writes report/2026-12-24/detail_D_macros.tex (prefix dd, letters only) and report/2026-12-24/tables_detail/D_*.tex (rows only).
Only macros used in part_D.tex are written; names used but not defined are listed.
Run from the repository root:  .venv/bin/python report/2026-12-24/build_detail_D.py
"""
import json, os, re
import numpy as np, pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
R = f"{ROOT}/src/meta_labeling/results"
PIT = f"{ROOT}/data/perp_pit"
OUT = f"{ROOT}/report/2026-12-24"
TAB = f"{OUT}/tables_detail"
os.makedirs(TAB, exist_ok=True)
mac = {}
MIN = "$-$"; PLUS = "$+$"


def num(x, d=2): return f"{x:.{d}f}".replace("-", MIN)
def sgn(x, d=2): return (PLUS if x >= 0 else MIN) + f"{abs(x):.{d}f}"
def pctv(x, d=1): return f"{x:.{d}f}".replace("-", MIN) + "\\,\\%"              # x already in percent
def spctv(x, d=2): return (PLUS if x >= 0 else MIN) + f"{abs(x):.{d}f}\\,\\%"
def big(n): return f"{int(n):,}".replace(",", "\\,")
def S(name, val): mac[name] = val


def table(name, rows):
    open(f"{TAB}/D_{name}.tex", "w").write("".join(" & ".join(map(str, r)) + "\\\\\n" for r in rows))


J = json.load(open(f"{R}/pit_universe.json"))
T = pd.read_csv(f"{R}/pit_universe_trades.csv", parse_dates=["t_in"])
M = pd.read_csv(f"{PIT}/manifest.csv"); E = pd.read_csv(f"{PIT}/exchange_info.csv")

# =====================================================================================================================
# universe: listed, excluded, kept (manifest.csv, exchange_info.csv; same exclusion rule as run_pit_universe.py / fetch_universe.py)
tradifi = set(E[E.contractType == "TRADIFI_PERPETUAL"].symbol)
other_excl = {x + "USDT" for x in "XAU XAG PAXG XPT XPD USDC BUSD TUSD FDUSD USDP EUR GBP".split()}
listed = set(M.symbol); kept = sorted(listed - tradifi - other_excl); kS = set(kept)
Mk = M[M.symbol.isin(kS)]
S("ddListed", big(len(listed)))
S("ddTradifi", big(len(listed & tradifi)))
S("ddOtherExcl", big(len((listed & other_excl) - tradifi)))
S("ddKept", big(len(kept)))
S("ddFilesAll", big(len(M)))
S("ddFiles", big(len(Mk)))
S("ddMB", f"{Mk['size'].sum() / 1e6:.0f}")
S("ddFirstMonth", M.month.min()); S("ddLastMonth", M.month.max())
S("ddFilesPerCoinMedian", f"{Mk.groupby('symbol').size().median():.0f}")
S("ddFilesPerCoinMax", f"{Mk.groupby('symbol').size().max():.0f}")
nonascii = [s for s in kept if not s.isascii()]
S("ddNonAsciiFiles", big(Mk[Mk.symbol.isin(nonascii)].shape[0])); S("ddNonAsciiSymbols", str(len(nonascii)))
ei = E.set_index("symbol")
absent = [s for s in kept if s not in ei.index]
settling = [s for s in kept if s in ei.index and ei.loc[s, "status"] == "SETTLING"]
trading = [s for s in kept if s in ei.index and ei.loc[s, "status"] == "TRADING"]
S("ddAbsent", str(len(absent))); S("ddSettling", str(len(settling))); S("ddTrading", str(len(trading)))
S("ddDead", str(J["dead"])); S("ddAlive", str(J["coins"] - J["dead"])); S("ddDataEnd", J["data_end"][:10])
assert J["coins"] == len(kept), (J["coins"], len(kept))
assert J["dead"] == len(absent) + len(settling), (J["dead"], len(absent), len(settling))
S("ddEverEligible", str(T.asset.nunique()))
S("ddOldCoins", str(T[~T.new].asset.nunique())); S("ddNewCoins", str(T[T.new].asset.nunique()))
S("ddDeadCoinsTraded", str(T[T.grp == "DEAD"].asset.nunique()))
S("ddTopN", "50"); S("ddBars", "180")       # TOPN and NB of run_pit_universe.py (constants of the script)
S("ddMonths", str(len(pd.period_range("2020-02", J["data_end"][:7], freq="M"))))

# =====================================================================================================================
# groups: recomputed from the trade file and checked against pit_universe.json (written by run_pit_universe.py)
sel = {"ALL": T, "ALIVE": T[T.grp == "ALIVE"], "DEAD": T[T.grp == "DEAD"], "NEW coins": T[T.new], "NEW alive": T[T.new & (T.grp == "ALIVE")],
       "NEW dead": T[T.new & (T.grp == "DEAD")], "OLD coins": T[~T.new], "ALL 2022+": T[T.t_in >= "2022-01-01"], "NEW 2022+": T[T.new & (T.t_in >= "2022-01-01")]}
G = {g["group"]: g for g in J["groups"]}
K = {"ALL": "All", "ALIVE": "Alive", "DEAD": "Dead", "NEW coins": "New", "NEW alive": "NewAlive", "NEW dead": "NewDead", "OLD coins": "Old", "ALL 2022+": "AllLate", "NEW 2022+": "NewLate"}
rows = []
lab = {"ALL": "All eligible (criterion C1)", "ALIVE": "Alive today", "DEAD": "Delisted or settling", "NEW coins": "NEW: never used before (criterion C2)", "NEW alive": "NEW, alive today",
       "NEW dead": "NEW, delisted or settling", "OLD coins": "OLD: coins of the earlier studies", "ALL 2022+": "All eligible, entries from 2022", "NEW 2022+": "NEW, entries from 2022"}
for name, e in sel.items():
    g = G[name]
    assert len(e) == g["n"] and e.asset.nunique() == g["coins"], name
    assert abs(100 * e.ret.mean() - g["mean_pct"]) < 1e-6 and abs((e.ret > 0).mean() - g["win"]) < 1e-9, name
    k = K[name]
    S(f"ddG{k}N", big(g["n"])); S(f"ddG{k}Coins", big(g["coins"])); S(f"ddG{k}Mean", spctv(g["mean_pct"])); S(f"ddG{k}Boot", spctv(g["boot5"]))
    S(f"ddG{k}BootHigh", spctv(g["boot95"])); S(f"ddG{k}Win", pctv(100 * g["win"], 0)); S(f"ddG{k}MeanPlain", pctv(g["mean_pct"], 2)); S(f"ddG{k}MeanOne", spctv(g["mean_pct"], 1))
    rows.append([lab[name], big(g["n"]), big(g["coins"]), sgn(g["mean_pct"]), pctv(100 * g["win"], 0), sgn(g["boot5"]), sgn(g["boot95"])])
table("groups", rows)
S("ddNewMedian", spctv(100 * T[T.new].ret.median(), 1))
S("ddMinTrades", "1\\,500"); S("ddMaterial", "0.5")        # C1 minimum number of trades and C3 materiality threshold, run_pit_universe.py header
assert J["C1"] and not J["C2"] and J["verdict"] == "weakened"

# C3 and C4 (from pit_universe.json)
b = J["bias"]; S("ddBias", sgn(b["pts"])); S("ddBiasLo", sgn(b["lo"])); S("ddBiasHi", sgn(b["hi"]))
g4 = J["gate"]
S("ddGateKept", spctv(g4["kept"])); S("ddGateBlocked", spctv(g4["blocked"])); S("ddGateKeptN", big(g4["n_kept"])); S("ddGateBlockedN", big(g4["n_blocked"]))
S("ddGateDiffLo", sgn(g4["diff5"])); S("ddGateDiffHi", sgn(g4["diff95"])); S("ddGateP", num(g4["p"], 2))
gk, gb = T[T.btc50 == 1], T[T.btc50 == 0]
assert len(T) == g4["n_kept"] + g4["n_blocked"] and len(gk) == g4["n_kept"] and abs(100 * gk.ret.mean() - g4["kept"]) < 1e-6 and abs(100 * gb.ret.mean() - g4["blocked"]) < 1e-6
S("ddGateDiffPoint", sgn(100 * (gk.ret.mean() - gb.ret.mean())))
S("ddSharpe", num(J["portfolio"]["sharpe"])); S("ddSharpeLate", num(J["portfolio"]["sharpe22"]))
# portfolio figures printed by the script but not stored in a result file: from RESEARCH_LOG.md line 1040
S("ddPortAnn", "13\\,\\%")            # from RESEARCH_LOG.md line 1040 (annualised, no result file kept)
S("ddPortDD", "$-$23\\,\\%")          # from RESEARCH_LOG.md line 1040 (maximum drawdown, no result file kept)
S("ddAliveLo", "82\\,\\%"); S("ddAliveHi", "97\\,\\%")   # from RESEARCH_LOG.md line 1040: share of the point-in-time top 50 still alive, by year (range, no result file kept)

# variants
V = {v["variant"]: v for v in J["variants"]}
vrows = [["Baseline (top 50, 0.1\\,\\% per side)", big(G["ALL"]["n"]), sgn(G["ALL"]["mean_pct"]), sgn(G["ALL"]["boot5"]), sgn(sel["NEW coins"].ret.mean() * 100), sgn(sel["DEAD"].ret.mean() * 100)]]
for key, labv in (("top100", "Top 100 instead of top 50"), ("fee0.2%/side", "Cost 0.2\\,\\% per side"), ("top10", "Top 10 instead of top 50")):
    v = V[key]; vrows.append([labv, big(v["n"]), sgn(v["mean_pct"]), sgn(v["boot5"]), sgn(v["new_mean_pct"]), sgn(v["dead_mean_pct"])])
    kk = {"top100": "Hundred", "fee0.2%/side": "Fee", "top10": "Ten"}[key]
    S(f"ddV{kk}N", big(v["n"])); S(f"ddV{kk}Mean", spctv(v["mean_pct"])); S(f"ddV{kk}Boot", spctv(v["boot5"])); S(f"ddV{kk}New", spctv(v["new_mean_pct"], 1)); S(f"ddV{kk}Dead", spctv(v["dead_mean_pct"]))
table("variants", vrows)
S("ddFeeGap", num(G["ALL"]["mean_pct"] - V["fee0.2%/side"]["mean_pct"]))

# by year (trade file, checked against pit_universe.json by_year)
T["y"] = T.t_in.dt.year
yrows = []
JY = {int(r["y"]): r for r in J["by_year"]}
YN = {2020: "TwentyTwenty", 2021: "TwentyOne", 2022: "TwentyTwo", 2023: "TwentyThree", 2024: "TwentyFour", 2025: "TwentyFive", 2026: "TwentySix"}
for y in sorted(T.y.unique()):
    a, o, n, d = T[T.y == y], T[(T.y == y) & ~T.new], T[(T.y == y) & T.new], T[(T.y == y) & (T.grp == "DEAD")]
    assert len(a) == JY[y]["n"] and abs(100 * a.ret.mean() - JY[y]["mean_pct"]) < 1e-6 and len(d) == JY[y]["n_dead"], y
    yrows.append([y, big(len(a)), sgn(100 * a.ret.mean(), 1), big(len(o)), sgn(100 * o.ret.mean(), 1), big(len(n)), sgn(100 * n.ret.mean(), 1), big(len(d)), sgn(100 * d.ret.mean(), 1) if len(d) else "--"])
    S(f"ddY{YN[y]}New", spctv(100 * n.ret.mean(), 1)); S(f"ddY{YN[y]}Old", spctv(100 * o.ret.mean(), 1)); S(f"ddY{YN[y]}All", spctv(100 * a.ret.mean(), 1))
    S(f"ddY{YN[y]}DeadN", str(len(d))); S(f"ddY{YN[y]}Dead", spctv(100 * d.ret.mean(), 1))
table("years", yrows)
S("ddYearsNewNeg", str(sum(T[(T.y == y) & T.new].ret.mean() < 0 for y in T.y.unique())))
S("ddYearsOldNeg", str(sum(T[(T.y == y) & ~T.new].ret.mean() < 0 for y in T.y.unique())))
S("ddYearsAllNeg", str(sum(T[T.y == y].ret.mean() < 0 for y in T.y.unique())))

# =====================================================================================================================
# D02 post hoc: OLD minus NEW, week-block bootstrap (same design as boot_diff of run_pit_universe.py: weeks resampled, per-week sum and count,
# weeks absent from one group count as zero). Fixed seed, 20000 draws. One-sided p = share of draws with difference <= 0.
SEED, B = 20261226, 20000


def wk(e): return e.assign(w=e.t_in.dt.to_period("W")).groupby("w").ret.agg(["sum", "count"])


def boot_diff(a_, b_, B=B, seed=SEED):
    rng = np.random.default_rng(seed)
    a, b = wk(a_), wk(b_); w = a.index.union(b.index); a = a.reindex(w, fill_value=0); b = b.reindex(w, fill_value=0)
    n = len(w); s = rng.integers(0, n, (B, n))
    ac, bc = a["count"].values[s].sum(1), b["count"].values[s].sum(1); ok = (ac > 0) & (bc > 0)
    d = a["sum"].values[s].sum(1)[ok] / ac[ok] - b["sum"].values[s].sum(1)[ok] / bc[ok]
    q = 100 * np.percentile(d, [5, 95])
    return 100 * (a_.ret.mean() - b_.ret.mean()), q[0], q[1], float((d <= 0).mean()), n


O, N = T[~T.new], T[T.new]
pt, lo, hi, p, nw = boot_diff(O, N)
S("ddPhDiff", sgn(pt)); S("ddPhLo", sgn(lo)); S("ddPhHi", sgn(hi)); S("ddPhP", num(p, 3)); S("ddPhWeeks", str(nw)); S("ddPhDraws", big(B)); S("ddPhSeed", str(SEED))
# stability over other seeds (same data, 5 seeds)
rs = [boot_diff(O, N, B=B, seed=s) for s in (1, 2, 3, 4, 5)]
S("ddPhSeedLoMin", sgn(min(r[1] for r in rs))); S("ddPhSeedLoMax", sgn(max(r[1] for r in rs))); S("ddPhSeedHiMin", sgn(min(r[2] for r in rs))); S("ddPhSeedHiMax", sgn(max(r[2] for r in rs)))
S("ddPhPMax", num(max(r[3] for r in rs), 3))
# control: same difference on entries from 2022 only (does the period explain it? OLD coins trade more in 2020-2021)
O2, N2 = O[O.t_in >= "2022-01-01"], N[N.t_in >= "2022-01-01"]
pt2, lo2, hi2, p2, _ = boot_diff(O2, N2)
S("ddPhLateDiff", sgn(pt2)); S("ddPhLateLo", sgn(lo2)); S("ddPhLateHi", sgn(hi2)); S("ddPhLateP", num(p2, 3))
S("ddPhLateOld", spctv(100 * O2.ret.mean())); S("ddPhLateOldN", big(len(O2))); S("ddPhLateNew", spctv(100 * N2.ret.mean())); S("ddPhLateNewN", big(len(N2)))
# share of trades before 2022
S("ddOldShareEarly", pctv(100 * (O.t_in < "2022-01-01").mean(), 0)); S("ddNewShareEarly", pctv(100 * (N.t_in < "2022-01-01").mean(), 0))
# alive / dead inside OLD and NEW
cells = {}
for nm_, e in (("OldAlive", O[O.grp == "ALIVE"]), ("OldDead", O[O.grp == "DEAD"]), ("NewAlive", N[N.grp == "ALIVE"]), ("NewDead", N[N.grp == "DEAD"])):
    S(f"ddPh{nm_}N", big(len(e))); S(f"ddPh{nm_}Mean", spctv(100 * e.ret.mean())); S(f"ddPh{nm_}Coins", str(e.asset.nunique())); cells[nm_] = e
ph = [["OLD coins (earlier studies)", big(len(O)), sgn(100 * O.ret.mean()), "", ""],
      ["NEW coins", big(len(N)), sgn(100 * N.ret.mean()), "", ""],
      ["OLD $-$ NEW, all entries", "", sgn(pt), f"[{sgn(lo)}, {sgn(hi)}]", num(p, 3)],
      ["OLD coins, entries from 2022", big(len(O2)), sgn(100 * O2.ret.mean()), "", ""],
      ["NEW coins, entries from 2022", big(len(N2)), sgn(100 * N2.ret.mean()), "", ""],
      ["OLD $-$ NEW, entries from 2022", "", sgn(pt2), f"[{sgn(lo2)}, {sgn(hi2)}]", num(p2, 3)],
      ["OLD, alive today", big(len(cells["OldAlive"])), sgn(100 * cells["OldAlive"].ret.mean()), "", ""],
      ["OLD, delisted or settling", big(len(cells["OldDead"])), sgn(100 * cells["OldDead"].ret.mean()), "", ""],
      ["NEW, alive today", big(len(cells["NewAlive"])), sgn(100 * cells["NewAlive"].ret.mean()), "", ""],
      ["NEW, delisted or settling", big(len(cells["NewDead"])), sgn(100 * cells["NewDead"].ret.mean()), "", ""]]
table("posthoc", ph)
# the figures of the research log, for the record (written before this recomputation)
S("ddLogDiff", "$+$3.18"); S("ddLogLo", "$+$1.15"); S("ddLogHi", "$+$4.91"); S("ddLogP", "0.008")   # from RESEARCH_LOG.md line 1041


# =====================================================================================================================
# D03 volume-weighted portfolio: pit_volweight.json (written by run_pit_volweight.py) and pit_volweight_series.csv (4h portfolio returns)
VWJ = json.load(open(f"{R}/pit_volweight.json")); SER = pd.read_csv(f"{R}/pit_volweight_series.csv", index_col=0, parse_dates=True)
BPY = 6 * 365                                     # bars per year (4h), core.py


def sharpe(r): return r.mean() / r.std() * np.sqrt(BPY)


WN = {"EW": "Ew", "VW": "Vw", "SQRT": "Sqrt"}
for k, kk in WN.items():
    w = VWJ["weightings"][k]; r = SER[k]
    assert len(r) == w["n_bars"] and abs(sharpe(r) - w["sharpe"]) < 1e-9 and abs(sharpe(r[r.index >= "2022-01-01"]) - w["sharpe22"]) < 1e-9, k
    assert abs((1 + r).prod() ** (BPY / len(r)) - 1 - w["cagr"]) < 1e-9, k
    S(f"ddVol{kk}Sharpe", num(w["sharpe"])); S(f"ddVol{kk}SharpeLate", num(w["sharpe22"])); S(f"ddVol{kk}Cagr", pctv(100 * w["cagr"], 1)); S(f"ddVol{kk}DD", pctv(100 * w["maxdd"], 0))
    S(f"ddVol{kk}Top", pctv(100 * w["top2_share"], 0)); S(f"ddVol{kk}Dead", pctv(100 * w["dead_weight"], 1))
S("ddVolBars", big(VWJ["weightings"]["EW"]["n_bars"]))
for k, kk in (("VW", "Vw"), ("SQRT", "Sqrt")):
    w = VWJ["weightings"][k]; S(f"ddVol{kk}Diff", sgn(w["diff"])); S(f"ddVol{kk}Lo", sgn(w["diff_boot"][0])); S(f"ddVol{kk}Hi", sgn(w["diff_boot"][2]))
    assert abs(w["diff"] - (sharpe(SER[k]) - sharpe(SER["EW"]))) < 1e-9
sp = VWJ["spearman"]; S("ddVolRho", sgn(sp["rho"], 3)); S("ddVolRhoP", num(sp["p"], 2)); S("ddVolN", big(sp["n"]))
tl = VWJ["trade_level"]; S("ddVolTradePlain", pctv(tl["plain_pct"], 2)); S("ddVolTradeVw", pctv(tl["vw_pct"], 2)); S("ddVolTradeLo", sgn(tl["diff5"])); S("ddVolTradeHi", sgn(tl["diff95"]))
assert abs(tl["plain_pct"] - 100 * T.ret.mean()) < 0.01 and VWJ["verdict"] == "no gain" and VWJ["info"] is False
S("ddVolBaseN", big(len(T)))      # trades of D01; V2 has two more (trades before the BTC gate warm-up are kept there)
# paired week-block bootstrap of Sharpe(VW) - Sharpe(EW), recomputed from the series (fixed seed, same design as run_pit_volweight.paired_boot)


def paired(a, b, B=20000, seed=SEED):
    rng = np.random.default_rng(seed); df = pd.concat([a, b], axis=1, keys=["a", "b"]).dropna(); w = df.index.to_period("W")
    g = df.assign(a2=df.a ** 2, b2=df.b ** 2, n=1.0).groupby(w).sum(); M = g[["n", "a", "a2", "b", "b2"]].values
    s = rng.integers(0, len(M), (B, len(M))); t = M[s].sum(axis=1); n = t[:, 0]
    sa = (t[:, 1] / n) / np.sqrt(t[:, 2] / n - (t[:, 1] / n) ** 2); sb = (t[:, 3] / n) / np.sqrt(t[:, 4] / n - (t[:, 3] / n) ** 2)
    return np.percentile((sa - sb) * np.sqrt(BPY), [5, 95])


for k, kk in (("VW", "Vw"), ("SQRT", "Sqrt")):
    lo_, hi_ = paired(SER[k], SER["EW"]); S(f"ddVol{kk}RecLo", sgn(lo_)); S(f"ddVol{kk}RecHi", sgn(hi_))
# Sharpe by calendar year (from the series)
yr = SER.groupby(SER.index.year).apply(lambda d: d.apply(sharpe))
table("volyears", [[y] + [num(yr.loc[y, k]) for k in ("EW", "VW", "SQRT")] for y in yr.index])
S("ddVolYearsVwBetter", str(int((yr.VW > yr.EW).sum()))); S("ddVolYearsAll", str(len(yr))); S("ddVolYearWorse", str(int(yr.index[(yr.VW <= yr.EW)][0])))
S("ddVolYearsEwNeg", str(int((yr.EW < 0).sum()))); S("ddVolYearsVwNeg", str(int((yr.VW < 0).sum())))
table("volsummary", [[lab_, num(VWJ["weightings"][k]["sharpe"]), num(VWJ["weightings"][k]["sharpe22"]), pctv(100 * VWJ["weightings"][k]["cagr"], 1), pctv(100 * VWJ["weightings"][k]["maxdd"], 0),
                      pctv(100 * VWJ["weightings"][k]["top2_share"], 0), pctv(100 * VWJ["weightings"][k]["dead_weight"], 1)] for lab_, k in (("Equal weight (EW)", "EW"), ("Volume weight (VW)", "VW"), ("Square-root volume (SQRT)", "SQRT"))])
S("ddVolSeed", "20261227")                    # rng seed of run_pit_volweight.py
S("ddVolEwGap", num(VWJ["weightings"]["EW"]["sharpe"] - J["portfolio"]["sharpe"]))

# =====================================================================================================================
# constants written in the script header or in RESEARCH_LOG.md (parameters, not results)
S("ddAlpha", "5\\,\\%")
S("ddCI", "90\\,\\%")           # level of the two-sided bootstrap intervals (5th to 95th percentile)
S("ddBoot", "2\\,000")                # draws of the bootstrap of run_pit_universe.py (B=2000 in boot_mean / boot_diff)
S("ddSeedRun", "20261226")            # rng seed of run_pit_universe.py
S("ddThreads", "3"); S("ddPause", "0.25"); S("ddRateErrors", "0")   # from RESEARCH_LOG.md line 1038 (download log, no result file kept); threads and pause also in fetch_universe.py
S("ddFeeSide", "0.1\\,\\%")

# =====================================================================================================================
# write only the macros used in part_D.tex
txt = open(f"{OUT}/part_D.tex").read() if os.path.exists(f"{OUT}/part_D.tex") else ""
used = set(re.findall(r"\\(dd[A-Za-z]+)", txt))
bad = [k for k in mac if not re.fullmatch(r"dd[A-Za-z]+", k)]
assert not bad, bad
undefined = sorted(used - set(mac))
unused = sorted(set(mac) - used)
with open(f"{OUT}/detail_D_macros.tex", "w") as f:
    f.write("% written by build_detail_D.py: do not edit\n")
    for k in sorted(used & set(mac)): f.write(f"\\newcommand{{\\{k}}}{{{mac[k]}}}\n")
print(f"macros written: {len(used & set(mac))}; defined but unused (not written): {len(unused)}; used but undefined: {len(undefined)}")
if undefined: print("UNDEFINED:", " ".join(undefined))
if os.environ.get("DD_DUMP"):
    with open(os.environ["DD_DUMP"], "w") as f:
        for k in sorted(mac): f.write(f"{k} = {mac[k]}\n")
