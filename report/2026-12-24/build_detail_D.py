"""Numbers script of chapter D ("Survivorship-free universe") of Part II of the 2026-12-24 detailed report.
Reads (read-only): src/meta_labeling/results/pit_universe.json, results/pit_universe_trades.csv, data/perp_pit/manifest.csv, data/perp_pit/exchange_info.csv.
Computes: counts of the universe (manifest, exchangeInfo), group / year summaries from the trade file (checked against pit_universe.json), and the
post-hoc OLD-minus-NEW difference with a week-block bootstrap (fixed seed). Nothing is downloaded or refitted.
Also (D06, D07): forward_summary.csv, frozen_*.json, frozen_*_history.csv, curves_vs_btc.csv/json, perp_pit_live/exchange_info.csv, ended_done.csv, perp4h/flat_extended.csv; writes figures/fig_d07.pdf.
Also (D08, idea 03): old_venues.json, old_venues_trades.csv, old_venues_posthoc.json, spot_old.json, data/old_venues, data/spot_old (read-only; imports run_old_venues.py for the random control); writes figures/fig_d08.pdf and tables_detail/D_ov_*.tex (prefix df).
Also (D09, idea 08): forward_power.json; (D10, idea 04): short_breakdown.json, short_breakdown_trades.csv; writes figures/fig_d09.pdf, fig_d10.pdf, tables_detail/D_pw_*.tex, D_sh_*.tex (prefixes di, dj).
Also (D11, idea 09): forward_power2.json (and sd of forward_power.json); writes figures/fig_d11.pdf, tables_detail/D_pz_*.tex (prefix dk).
Also (D12, idea 10): size_pit.json, size_pit_trades.csv, size_pit_years.csv, size_pit_curves.csv (checks made after the result are recomputed from the trade file); writes figures/fig_d12.pdf, tables_detail/D_sp_*.tex (prefix dl).
Also (D13, idea 11): size_old.json, size_old_trades.csv, size_old_curves.csv (and size_pit_trades.csv for the Spearman reference of idea 10); writes figures/fig_d13.pdf, tables_detail/D_so_*.tex (prefix dm).
Also (D14): herc_bo8.json, herc_bo8_curves.csv, herc_bo8_ema.json, herc_bo8_ema.csv; writes figures/fig_d14.pdf, figures/fig_d14b.pdf, tables_detail/D_hb_blocks.tex, D_hb_ema_years.tex (prefix dn).
Writes report/2026-12-24/detail_D_macros.tex (prefixes dd, de, dg, dh, df, di, dj, dk, dl, dm, dn; letters only) and report/2026-12-24/tables_detail/D_*.tex (rows only).
Only macros used in part_D.tex are written; names used but not defined are listed.
Run from the repository root:  .venv/bin/python report/2026-12-24/build_detail_D.py
"""
import json, os, re, glob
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
# D04 funding: pit_funding.json (written by run_pit_funding.py) and pit_funding_trades.csv (one row per trade; fund = funding paid, constant notional,
# fundp = funding paid with the notional following the price; both are return fractions; miss = no funding data for the trade, funding counted as 0)
FJ = json.load(open(f"{R}/pit_funding.json")); FT = pd.read_csv(f"{R}/pit_funding_trades.csv", parse_dates=["t_in"])
FT["yr"] = FT.t_in.dt.year; FT["retn"] = FT.ret - FT.fund                       # net of funding, constant notional (the pre-registered measure)
FOK = FT[~FT.miss]; ff = FOK.fund; fp_ = FOK.fundp
assert len(FT) == FJ["n"] == len(T) and int(FT.miss.sum()) == FJ["missing"]
assert np.allclose(FT.retf, FT.retn, atol=1e-9)
fj = FJ["fund"]
# funding statistics, recomputed from the trade file on the trades with funding data (as in run_pit_funding.py) and checked against the json
q01, q99 = ff.quantile(.01), ff.quantile(.99)
chk = dict(mean=100 * ff.mean(), median=100 * ff.median(), p5=100 * ff.quantile(.05), p95=100 * ff.quantile(.95), trim=100 * ff[(ff > q01) & (ff < q99)].mean(), pos=float((ff > 0).mean()),
           pf_mean=100 * fp_.mean(), pf_median=100 * fp_.median(), pf_net=100 * (FT.ret - FT.fundp).mean())
for k_, v_ in chk.items(): assert abs(v_ - fj[k_]) < 1e-6, (k_, v_, fj[k_])
S("ddFnN", big(FJ["n"])); S("ddFnMissing", str(FJ["missing"])); S("ddFnMissingPct", pctv(100 * FJ["missing"] / FJ["n"], 1)); S("ddFnCoins", str(FJ["coins"]))
S("ddFnMean", sgn(chk["mean"], 3)); S("ddFnMedian", sgn(chk["median"], 3)); S("ddFnTrim", sgn(chk["trim"], 3)); S("ddFnPFive", sgn(chk["p5"])); S("ddFnPNinetyFive", sgn(chk["p95"]))
S("ddFnPos", pctv(100 * chk["pos"], 0)); S("ddFnUncond", sgn(fj["uncond"], 3)); S("ddFnMax", pctv(100 * ff.max(), 0)); S("ddFnMin", pctv(100 * ff.min(), 0))
S("ddFnThreshold", "0.5")                        # point; criterion F2 (script header)


def boot_mean_wk(r_, B=B, seed=SEED):
    a = r_.groupby(FT.t_in.dt.to_period("W")).agg(["sum", "count"]); rng = np.random.default_rng(seed); s = rng.integers(0, len(a), (B, len(a)))
    d = a["sum"].values[s].sum(1) / a["count"].values[s].sum(1); return 100 * np.percentile(d, [5, 95])


FG = {g["group"]: g for g in FJ["groups"]}
allg = FG["ALL"]; assert abs(allg["mean_pct"] - 100 * FT.retn.mean()) < 1e-9 and allg["n"] == len(FT)
rb = boot_mean_wk(FT.retn); assert abs(rb[0] - allg["boot5"]) < 0.1, (rb, allg["boot5"])
S("ddFnAll", spctv(allg["mean_pct"])); S("ddFnAllBoot", sgn(allg["boot5"])); S("ddFnAllBootRec", sgn(rb[0])); S("ddFnBefore", spctv(FJ["before"]["all"]))
assert abs(FJ["before"]["all"] - 100 * FT.ret.mean()) < 1e-9
S("ddFnRatio", str(int(round(allg["mean_pct"] / chk["median"]))))
S("ddFnPfMean", sgn(chk["pf_mean"])); S("ddFnPfMedian", sgn(chk["pf_median"], 3)); S("ddFnPfNet", spctv(chk["pf_net"])); S("ddFnPfBoot", sgn(fj["pf_boot5"]))
S("ddFnPfPOne", sgn(100 * fp_.quantile(.01), 1)); S("ddFnPfPNinetyNine", sgn(100 * fp_.quantile(.99), 1))   # log: -7.8 / +2.5
rbp = boot_mean_wk(FT.ret - FT.fundp); assert abs(rbp[0] - fj["pf_boot5"]) < 0.1, (rbp, fj["pf_boot5"])
EXT = FT[FT.fund < -0.20].sort_values("fund"); nx = len(EXT)
S("ddFnExtN", str(nx)); S("ddFnExtMin", pctv(100 * EXT.fund.min(), 0)); S("ddFnExtMax", pctv(100 * EXT.fund.max(), 0))
coins_ext = [a_[:-4] for a_ in EXT.asset]
assert all(a_.endswith("USDT") for a_ in EXT.asset) and set(coins_ext[:5]) == {"LAB", "MYX", "ENSO", "AIA", "PIPPIN"}   # the five named in RESEARCH_LOG.md line 1062
S("ddFnExtCoins", ", ".join(coins_ext)); S("ddFnExtLog", ", ".join(coins_ext[:5])); S("ddFnExtOther", ", ".join(coins_ext[5:]))
S("ddFnExtLate", str(int((EXT.t_in >= "2025-01-01").sum())))
oth = FOK[FOK.fund >= -0.20]
S("ddFnMeanEx", sgn(100 * oth.fund.mean(), 3))
S("ddFnExtContrib", sgn(100 * FOK[FOK.fund < -0.20].fund.sum() / len(FOK), 3))
myx = FT.loc[FT.fundp.idxmin()]; assert myx.asset == "MYXUSDT"
assert FT.ret.idxmax() == myx.name      # the same trade has the largest gross return of the file
S("ddFnMyxRet", spctv(100 * myx.ret, 0)); S("ddFnMyxFundp", spctv(100 * myx.fundp, 0)); S("ddFnMyxFund", spctv(100 * myx.fund, 0)); S("ddFnMyxDate", myx.t_in.strftime("%Y-%m-%d"))
S("ddFnPfMeanExMyx", sgn(100 * FOK.drop(myx.name).fundp.mean(), 3))
S("ddFnNetExMyx", spctv(100 * FT.drop(myx.name).retn.mean()))
masks = {"ALL": FT.t_in.notna(), "ALIVE": FT.grp == "ALIVE", "DEAD": FT.grp == "DEAD", "NEW coins": FT.new.astype(bool), "OLD coins": ~FT.new.astype(bool),
         "ALL 2022+": FT.t_in >= "2022-01-01", "NEW 2022+": FT.new.astype(bool) & (FT.t_in >= "2022-01-01")}
rows_ = []
for name_, m_ in masks.items():
    g = FG[name_]; assert g["n"] == int(m_.sum()) and abs(g["mean_pct"] - 100 * FT.retn[m_].mean()) < 1e-9, name_
    rows_.append([name_, big(g["n"]), sgn(100 * FT.ret[m_].mean()), sgn(g["mean_pct"]), sgn(100 * FT.fund[m_].mean(), 3), sgn(g["boot5"])])
table("fundgroups", rows_)
S("ddFnOldAfter", spctv(FG["OLD coins"]["mean_pct"])); S("ddFnNewAfter", spctv(FG["NEW coins"]["mean_pct"])); S("ddFnNewBoot", sgn(FG["NEW coins"]["boot5"]))
S("ddFnNewBefore", spctv(FJ["before"]["new"])); S("ddFnOldBefore", spctv(FJ["before"]["old"]))
assert abs(FJ["before"]["new"] - 100 * FT.ret[masks["NEW coins"]].mean()) < 1e-9 and abs(FJ["before"]["old"] - 100 * FT.ret[masks["OLD coins"]].mean()) < 1e-9
S("ddFnDeadAfter", spctv(FG["DEAD"]["mean_pct"])); S("ddFnDeadBoot", sgn(FG["DEAD"]["boot5"])); S("ddFnAliveAfter", spctv(FG["ALIVE"]["mean_pct"]))
S("ddFnLateAll", spctv(FG["ALL 2022+"]["mean_pct"])); S("ddFnLateAllBoot", sgn(FG["ALL 2022+"]["boot5"]))
S("ddFnLateNew", spctv(FG["NEW 2022+"]["mean_pct"])); S("ddFnLateNewBoot", sgn(FG["NEW 2022+"]["boot5"]))
yrows = []
for y_ in FJ["by_year"]:
    m_ = FT.yr == y_["y"]
    assert int(m_.sum()) == int(y_["n"]) and abs(y_["before"] - 100 * FT.ret[m_].mean()) < 1e-9 and abs(y_["after"] - 100 * FT.retn[m_].mean()) < 1e-9 and abs(y_["fund"] - 100 * FT.fund[m_].mean()) < 1e-9, y_["y"]
    yrows.append([y_["y"], big(y_["n"]), sgn(y_["before"]), sgn(y_["after"]), sgn(y_["fund"], 3), sgn(100 * FT.fund[m_ & (FT.fund >= -0.20)].mean(), 3)])
table("fundyears", yrows)
yy = {y_["y"]: y_ for y_ in FJ["by_year"]}
S("ddFnYTwentyFiveFund", sgn(yy[2025]["fund"])); S("ddFnYTwentySixFund", sgn(yy[2026]["fund"]))
S("ddFnYTwentyFiveEx", sgn(100 * FT.fund[(FT.yr == 2025) & (FT.fund >= -0.20)].mean())); S("ddFnYTwentySixEx", sgn(100 * FT.fund[(FT.yr == 2026) & (FT.fund >= -0.20)].mean()))
S("ddFnYearsHigher", str(sum(y_["after"] > y_["before"] for y_ in FJ["by_year"]))); S("ddFnYearsAll", str(len(FJ["by_year"])))
dist = [["Mean funding paid per trade (points)", sgn(chk["mean"], 3), sgn(chk["pf_mean"], 3)],
        ["Median", sgn(chk["median"], 3), sgn(chk["pf_median"], 3)],
        ["5th and 95th percentile", f"{sgn(chk['p5'])}, {sgn(chk['p95'])}", f"{sgn(100 * fp_.quantile(.05))}, {sgn(100 * fp_.quantile(.95))}"],
        ["1st and 99th percentile", f"{sgn(100 * ff.quantile(.01))}, {sgn(100 * ff.quantile(.99))}", f"{sgn(100 * fp_.quantile(.01))}, {sgn(100 * fp_.quantile(.99))}"],
        ["Share of trades that pay funding", pctv(100 * chk["pos"], 0), pctv(100 * (fp_ > 0).mean(), 0)],
        ["Mean net return after funding (\\%)", sgn(allg["mean_pct"]), sgn(chk["pf_net"])],
        ["Week-block 5th percentile of the net mean (\\%)", sgn(allg["boot5"]), sgn(fj["pf_boot5"])]]
table("funddist", dist)
PF = FJ["portfolio"]; assert abs(PF["sharpe_before"] - J["portfolio"]["sharpe"]) < 1e-9
S("ddFnSharpeBefore", num(PF["sharpe_before"])); S("ddFnSharpeAfter", num(PF["sharpe_after"])); S("ddFnSharpeLateBefore", num(PF["sharpe22_before"])); S("ddFnSharpeLateAfter", num(PF["sharpe22_after"]))
S("ddFnAnn", pctv(100 * PF["ann_after"], 0)); S("ddFnDD", pctv(100 * PF["maxdd_after"], 0))
assert FJ["F1"] is True and FJ["F2"] is False and FJ["verdict"] == "holds"
S("ddFnTrimLo", "1\\,\\%"); S("ddFnTrimHi", "99\\,\\%"); S("ddFnExtThr", "$-$20\\,\\%")      # trimming limits of run_pit_funding.py; threshold used here to define the heavy tail
S("ddFnFilesAsked", "895"); S("ddFnFilesGot", "886"); S("ddFnFilesAbsent", "7")      # from RESEARCH_LOG.md line 1061 (no result file keeps these counts)

# =====================================================================================================================
# D05 spot 2018-2019: spot_old.json (written by run_spot_old.py), spot_old_trades.csv, data/spot_old (manifest, 4h pickles: not committed, read-only)
# macro prefix "de" followed by a capital letter (letters only)
SJ = json.load(open(f"{R}/spot_old.json")); SD_ = pd.read_csv(f"{R}/spot_old_trades.csv", parse_dates=["t_in"]); SP = f"{ROOT}/data/spot_old"
FEE = 0.001; TOPN_S, NB_S, H_S = 20, 180, 24
SM = pd.read_csv(f"{SP}/manifest.csv"); SMw = SM[SM.month <= "2019-08"]
S("deSymbolsAll", big(SM.symbol.nunique())); S("deFiles", big(len(SMw))); S("deSymbols", str(SMw.symbol.nunique())); S("deSizeMB", num(SMw["size"].sum() / 1e6, 1))
assert len(glob.glob(f"{SP}/zips/*")) == len(SMw)
SB = {}
for f_ in sorted(glob.glob(f"{SP}/spot-*-4h.pkl")):
    s_ = os.path.basename(f_).split("-")[1]; d_ = pd.read_pickle(f_).sort_values("open_date").reset_index(drop=True); d_ = d_[d_.open_date < "2019-09-01"].reset_index(drop=True)
    if len(d_) > 300: SB[s_] = d_
assert len(SB) == SJ["coins"]
S("deLoaded", str(len(SB))); S("deTopN", str(TOPN_S)); S("deNeed", "200"); S("deNeedShort", str(200 - len(SD_)))
# eligibility per month (same rule as run_spot_old.eligibility)
qv = pd.DataFrame({s_: d_.set_index("open_date").qvol for s_, d_ in SB.items()}).sort_index(); rows_el = {}
SMONTHS = pd.period_range("2018-01", "2019-08", freq="M")
for m_ in SMONTHS:
    hist = qv[qv.index < m_.start_time].tail(NB_S); okk = hist.notna().sum() >= NB_S - 6; rows_el[m_] = (hist.mean().where(okk)).rank(ascending=False) <= TOPN_S
EL = pd.DataFrame(rows_el).T.fillna(False); ne = EL.sum(axis=1)
assert (ne.min(), int(ne.median()), ne.max()) == (SJ["elig"]["min"], SJ["elig"]["median"], SJ["elig"]["max"])
S("deEligMin", str(int(ne.min()))); S("deEligMedian", str(int(ne.median()))); S("deEligMax", str(int(ne.max()))); S("deMonths", str(len(SMONTHS)))
S("deEligFirst", str(int(ne.iloc[0]))); S("deEligEmpty", str(int((ne == 0).sum()))); S("deEmptyMonth", str(ne.index[ne == 0][0]))
emp = ne.index[ne == 0][0]; hist0 = qv[qv.index < emp.start_time].tail(NB_S)
S("deEmptyBarsMax", str(int(hist0.notna().sum().max()))); S("deEmptyBarsNeed", str(NB_S - 6))      # no coin has the 174 bars required in the 180 bars before the month
assert int((SD_.t_in.dt.to_period("M") == emp).sum()) == 0
# trade-level statistics, recomputed from the trade file
SD_["half"] = np.where(SD_.t_in < "2018-07-01", "2018 H1", np.where(SD_.t_in < "2019-01-01", "2018 H2", "2019 Jan-Aug"))
rngS = np.random.default_rng(SEED)


def wk_s(e): return e.assign(w=e.t_in.dt.to_period("W")).groupby("w").ret.agg(["sum", "count"])


def boot_s(e, B=B):
    a = wk_s(e); s = rngS.integers(0, len(a), (B, len(a))); c = a["count"].values[s].sum(1); ok = c > 0
    return 100 * np.percentile(a["sum"].values[s].sum(1)[ok] / c[ok], [5, 95])


SG = {g["group"]: g for g in SJ["groups"]}
S("deN", str(len(SD_))); S("deCoins", str(SD_.asset.nunique())); assert len(SD_) == SG["ALL"]["n"] and SD_.asset.nunique() == SG["ALL"]["coins"]
assert abs(100 * SD_.ret.mean() - SG["ALL"]["mean_pct"]) < 1e-9 and abs((SD_.ret > 0).mean() - SG["ALL"]["win"]) < 1e-9
S("deMean", spctv(SG["ALL"]["mean_pct"])); S("deWin", pctv(100 * SG["ALL"]["win"], 0)); S("deBootLo", sgn(SG["ALL"]["boot5"])); S("deBootHi", sgn(SG["ALL"]["boot95"]))
rbs = boot_s(SD_); assert abs(rbs[0] - SG["ALL"]["boot5"]) < 0.3 and abs(rbs[1] - SG["ALL"]["boot95"]) < 0.3, (rbs, SG["ALL"])
S("deBootRecLo", sgn(rbs[0])); S("deBootRecHi", sgn(rbs[1]))
prow = []
for g_ in ("ALL", "2018 H1", "2018 H2", "2019 Jan-Aug"):
    e_ = SD_ if g_ == "ALL" else SD_[SD_.half == g_]; g = SG[g_]
    assert len(e_) == g["n"] and e_.asset.nunique() == g["coins"] and abs(100 * e_.ret.mean() - g["mean_pct"]) < 1e-9, g_
    prow.append([g_, str(g["n"]), str(g["coins"]), sgn(g["mean_pct"]), pctv(100 * g["win"], 0), sgn(g["boot5"]) if not np.isnan(g["boot5"]) else f"not computed ({g['n']} trades)"])
table("spotperiods", prow)
for k_, g_ in (("HOne", "2018 H1"), ("HTwo", "2018 H2"), ("Late", "2019 Jan-Aug")):
    S(f"de{k_}N", str(SG[g_]["n"])); S(f"de{k_}Mean", spctv(SG[g_]["mean_pct"])); S(f"de{k_}Coins", str(SG[g_]["coins"]))
S("deHTwoLo", sgn(SG["2018 H2"]["boot5"], 1)); S("deLateLo", sgn(SG["2019 Jan-Aug"]["boot5"], 1)); S("deLateShare", pctv(100 * SG["2019 Jan-Aug"]["n"] / len(SD_), 0))
# S2: random entries on the same coins and counts (own recomputation, 2000 draws as in the script, other random numbers)
def random_ctl(ev, draws=2000, seed=SEED):
    rg = np.random.default_rng(seed); pools = {}
    for s_, e_ in ev.groupby("asset"):
        d_ = SB[s_]; o_ = d_.open.values; n_ = len(d_); t_ = pd.DatetimeIndex(d_.open_date); inw = (t_ >= "2018-01-01") & (t_ < "2019-09-01")
        okm = np.array([bool(EL.loc[p_, s_]) if p_ in EL.index else False for p_ in t_.to_period("M")]); idx = np.flatnonzero(inw & okm & (np.arange(n_) + H_S < n_))
        if len(idx) < len(e_): continue
        pools[s_] = ((o_[idx + H_S] / o_[idx]) * (1 - FEE) ** 2 - 1, len(e_))
    tot = sum(k for _, k in pools.values())
    return np.array([sum(rg.choice(r, k, replace=False).sum() for r, k in pools.values()) / tot for _ in range(draws)]), tot


rnd, rtot = random_ctl(SD_); RJ = SJ["random"]; assert abs(RJ["obs"] - 100 * SD_.ret.mean()) < 1e-9      # json values of the random control are in percent
assert abs(100 * rnd.mean() - RJ["mean"]) < 0.1 and abs(100 * np.percentile(rnd, 95) - RJ["p95"]) < 0.15 and abs((rnd >= SD_.ret.mean()).mean() - RJ["p"]) < 0.03, (rnd.mean(), np.percentile(rnd, 95), (rnd >= SD_.ret.mean()).mean(), RJ)
S("deRndMean", spctv(RJ["mean"])); S("deRndNinetyFive", spctv(RJ["p95"])); S("deRndP", num(RJ["p"], 2)); S("deRndGap", sgn(RJ["obs"] - RJ["mean"], 1))
S("deRndRecMean", spctv(100 * rnd.mean())); S("deRndRecP", num(float((rnd >= SD_.ret.mean()).mean()), 2))
# S3: BTC gate, kept against blocked
GJ = SJ["gate"]; k_, v_ = SD_[SD_.btc50 == 1], SD_[SD_.btc50 == 0]
assert len(k_) == GJ["n_kept"] and len(v_) == GJ["n_blocked"] and abs(100 * k_.ret.mean() - GJ["kept"]) < 1e-9 and abs(100 * v_.ret.mean() - GJ["blocked"]) < 1e-9


def boot_gate(a_, b_, B=B, seed=SEED):
    rg = np.random.default_rng(seed); a, b = wk_s(a_), wk_s(b_); w = a.index.union(b.index); a = a.reindex(w, fill_value=0); b = b.reindex(w, fill_value=0); s = rg.integers(0, len(w), (B, len(w)))
    ac, bc = a["count"].values[s].sum(1), b["count"].values[s].sum(1); ok = (ac > 0) & (bc > 0); d = a["sum"].values[s].sum(1)[ok] / ac[ok] - b["sum"].values[s].sum(1)[ok] / bc[ok]
    return 100 * np.percentile(d, [5, 95]), float((d <= 0).mean())


(gl, gh), gp = boot_gate(k_, v_); assert abs(gl - GJ["diff5"]) < 0.5 and abs(gh - GJ["diff95"]) < 0.8 and abs(gp - GJ["p"]) < 0.03, (gl, gh, gp, GJ)
S("deGateKept", spctv(GJ["kept"])); S("deGateKeptN", str(GJ["n_kept"])); S("deGateBlocked", spctv(GJ["blocked"])); S("deGateBlockedN", str(GJ["n_blocked"]))
S("deGateLo", sgn(GJ["diff5"])); S("deGateHi", sgn(GJ["diff95"])); S("deGateP", num(GJ["p"], 2)); S("deGateRecP", num(gp, 2)); S("deGateRecLo", sgn(gl)); S("deGateRecHi", sgn(gh))
# equal-weight portfolio against equal-weight hold of the eligible coins (same construction as run_spot_old.portfolios)
ret_, hold_ = {}, {}
for s_, d_ in SB.items():
    o_ = d_.open.values; ix = pd.DatetimeIndex(d_.open_date); hold_[s_] = pd.Series(np.r_[o_[1:] / o_[:-1] - 1, 0.0], index=ix); r_ = np.zeros(len(d_))
    for i0, i1 in zip(SD_[SD_.asset == s_].i_in, SD_[SD_.asset == s_].i_out):
        r_[i0:i1] = o_[i0 + 1:i1 + 1] / o_[i0:i1] - 1; r_[i0] -= FEE; r_[i1 - 1] -= FEE
    ret_[s_] = pd.Series(r_, index=ix)
Rr, Hh = pd.DataFrame(ret_).sort_index(), pd.DataFrame(hold_).sort_index(); Rr = Rr[(Rr.index >= "2018-01-01") & (Rr.index < "2019-09-01")]; Hh = Hh.reindex(Rr.index)
mk = pd.DataFrame({s_: [bool(EL.loc[p_, s_]) if p_ in EL.index else False for p_ in Rr.index.to_period("M")] for s_ in SB}, index=Rr.index); den = mk.sum(axis=1).replace(0, np.nan)
ps_ = (Rr.where(mk, 0.0).sum(axis=1) / den).dropna(); ph_ = (Hh.where(mk & Hh.notna(), 0.0).sum(axis=1) / den).dropna()
PJ = SJ["portfolio"]; eqs = (1 + ps_).cumprod(); eqh = (1 + ph_).cumprod()
for nm_, got, ref in (("sharpe", sharpe(ps_), PJ["sharpe"]), ("hold_sharpe", sharpe(ph_), PJ["hold_sharpe"]), ("maxdd", (eqs / eqs.cummax() - 1).min(), PJ["maxdd"]), ("hold_maxdd", (eqh / eqh.cummax() - 1).min(), PJ["hold_maxdd"]),
                      ("total", eqs.iloc[-1] - 1, PJ["total"]), ("hold_total", eqh.iloc[-1] - 1, PJ["hold_total"])):
    assert abs(got - ref) < 1e-9, (nm_, got, ref)
S("deSharpe", num(PJ["sharpe"])); S("deHoldSharpe", num(PJ["hold_sharpe"])); S("deDD", pctv(100 * PJ["maxdd"], 0)); S("deHoldDD", pctv(100 * PJ["hold_maxdd"], 0))
S("deTotal", spctv(100 * PJ["total"], 1)); S("deHoldTotal", spctv(100 * PJ["hold_total"], 0))
# busiest coins and pairs that end early
vc = SD_.asset.value_counts(); assert abs(vc.head(3).sum() / len(SD_) - SJ["top3_share"]) < 1e-12
S("deTopShare", pctv(100 * SJ["top3_share"], 0)); S("deTopNames", ", ".join(f"{a_[:-4]} {n_}" for a_, n_ in vc.head(3).items()))
endd = {s_: d_.open_date.max() for s_, d_ in SB.items()}; early = sorted((t_, s_) for s_, t_ in endd.items() if t_ < pd.Timestamp("2019-08-31"))
S("deEarlyN", str(len(early))); S("deEarlyList", ", ".join(f"{s_[:-4]} (last bar {t_:%Y-%m-%d})" for t_, s_ in early))
# comparison with the perpetual result of D01 (ddGAllMean): is the perpetual mean inside the 90 % interval?
assert SG["ALL"]["boot5"] < G["ALL"]["mean_pct"] < SG["ALL"]["boot95"]
# figures of the research log, no result file keeps them (RESEARCH_LOG.md line 1056): pairs listed, symbols, timing
S("deListedPairs", "723"); S("deListedSymbols", "3\\,788"); S("deListMinutes", "10"); S("deDownMinutes", "3")

# =====================================================================================================================
# D06: forward tests and forward procedure (read-only: frozen_*.json, forward_summary.csv, *_history.csv, exchange_info.csv, ended_done.csv)
import datetime, math
FSUM = pd.read_csv(f"{R}/forward_summary.csv"); LAST_RUN = FSUM.run.max()
LR = FSUM[FSUM.run == LAST_RUN].drop_duplicates("rule", keep="last").set_index("rule")
JF = {k: json.load(open(f"{R}/frozen_{k}.json")) for k in ("breakout", "gate", "size", "size_vol", "size_oi", "pit")}
FILE = {"breakout": "frozen_breakout.py", "gate": "frozen_gate.py", "size": "frozen_size.py", "size_vol": "frozen_size_vol.py", "size_oi": "frozen_size_oi.py", "pit": "frozen_pit.py"}
NAME = {"breakout": "Breakout, 8 spot coins", "gate": "Breakout with BTC 50-day gate", "size": "Size by logistic model", "size_vol": "Size by model and volatility",
        "size_oi": "Size by model, volatility and open interest", "pit": "Breakout, point-in-time top 50"}
UNIV = {"breakout": "8 spot coins", "gate": "8 spot coins", "size": "50 perpetuals", "size_vol": "50 perpetuals", "size_oi": "50 perpetuals", "pit": "top 50 by volume, delisted coins included"}


def fwd_n(rule):
    m = re.search(r"\((\d+)/(\d+) forward", LR.loc[FILE[rule], "verdict"]); assert m, rule; return int(m.group(1)), int(m.group(2))


def tex_rule(s):
    s = s.replace("&", "\\&").replace("%", "\\%").replace("_", "\\_").replace(">=", "$\\ge$").replace("<=", "$\\le$").replace(">", "$>$").replace("<", "$<$")
    return s


S("dgRunStamp", LAST_RUN.replace("T", " at ")); S("dgRunDate", LAST_RUN[:10])
need, nowf = {}, {}
for k in JF:
    nowf[k], need[k] = fwd_n(k)
    pv = JF[k]["preregistered_verdict"]; nd = pv.get("min_forward_trades", pv.get("min_forward_gated_trades")); assert nd == need[k], (k, nd, need[k])
HIST = {k: pd.read_csv(f"{R}/frozen_{k}_history.csv") for k in JF}
assert int(HIST["breakout"].iloc[-1, 0]) == nowf["breakout"] == 1 and all(int(HIST[k].iloc[-1, 0]) == 0 for k in ("size", "size_vol", "size_oi", "pit")), "history files disagree with forward_summary.csv"
sc_b = LR.loc[FILE["breakout"], "score"]; sc_g = LR.loc[FILE["gate"], "score"]
S("dgBoN", str(nowf["breakout"])); S("dgBoNeed", str(need["breakout"])); S("dgBoMean", spctv(100 * float(re.search(r"'mean_net': np\.float64\((-?[\d.]+)\)", sc_b).group(1))))
S("dgGaNeed", str(need["gate"])); S_GA = re.search(r"'n_kept': (\d+)", sc_g).group(1); S("dgGaKept", S_GA); S("dgGaVetoed", re.search(r"'n_vetoed': (\d+)", sc_g).group(1)); S("dgGaAll", re.search(r"'n_all': (\d+)", sc_g).group(1))
S("dgSizeNeed", str(need["size"])); assert need["size"] == need["size_vol"] == need["size_oi"] == need["pit"] == 200
S("dgPitNeed", str(need["pit"])); assert nowf["gate"] == 0
mk = LR.loc["market", "score"]; m_ = re.search(r"BTC ([+-][\d.]+)% since (\S+ \S+); above SMA50d on (\d+)% of the last 30 days; last bar (\S+) (\S+)", mk); assert m_
S("dgBtcSince", pctv(float(m_.group(1)), 1)); S("dgBtcAbove", pctv(float(m_.group(3)), 0)); S("dgLastBar", m_.group(4) + " " + m_.group(5)[:5])
FZ0 = pd.Timestamp(JF["breakout"]["freeze_ts"]); DAYS = (pd.Timestamp(m_.group(4)) - FZ0.normalize()).days; S("dgDays", str(DAYS)); S("dgFreezeFirst", str(FZ0)[:16])
S("dgFreezeGate", JF["gate"]["freeze_ts"][:16]); S("dgFreezeSize", JF["size"]["freeze_ts"][:16]); S("dgFreezePit", JF["pit"]["freeze_ts"][:16])
S("dgLinkEntry", "2026-12-18 16:00")      # entry bar of the one forward trade: from the research log (the history file keeps the count and the mean only)
# table 1: the six rules
NOW = {k: (nowf[k] if k != "gate" else int(S_GA)) for k in JF}
table("frozen", [[NAME[k], UNIV[k], JF[k]["freeze_ts"][:16], f"{need[k]}" + (" kept" if k == "gate" else ""), f"{NOW[k]}" + (" kept" if k == "gate" else "")] for k in JF])
table("accept", [[NAME[k], tex_rule(JF[k]["preregistered_verdict"]["accept_if"]), tex_rule(JF[k]["preregistered_verdict"]["reject_if"])] for k in JF])
# baselines measured before each freeze
BP = JF["pit"]["baselines"]; pb, pl, ps = BP["pit_study_2020-02_to_2026-11"], BP["since_2022"], BP["seen_2026-12-01_to_freeze"]
bd, bs = JF["breakout"]["baselines"]["dev_before_2026-02-28"], JF["breakout"]["baselines"]["seen_2026-02-28_to_freeze"]
gi, g21 = JF["gate"]["baselines"]["in_sample_2018-11-04_to_freeze"], JF["gate"]["baselines"]["since_2021"]
zs = JF["size"]["baselines"]["walk_forward_2022_2026_logit_prop"]; zv = JF["size_vol"]["baselines"]["walk_forward_2022_2026"]; zo = JF["size_oi"]["baselines"]["walk_forward_2023_2026_events_with_open_interest"]
p2 = lambda x: spctv(100 * x); pt = lambda x: sgn(100 * x)
table("baselines", [
    [NAME["breakout"], f"before 2026-02-28: {bd['n']} trades, mean {p2(bd['mean_net'])}, 5th pct {p2(bd['boot5'])}. Seen window 2026-02-28 to freeze: {bs['n']} trades, mean {p2(bs['mean_net'])}, 5th pct {p2(bs['boot5'])}"],
    [NAME["gate"], f"since 2021: {g21['n_kept']} kept trades, mean {p2(g21['mean_kept'])}; {g21['n_vetoed']} vetoed, mean {p2(g21['mean_vetoed'])}"],
    [NAME["size"], f"walk-forward 2022 to 2026, {zs['n']} trades: Sharpe {num(zs['sharpe_all'])} equal, {num(zs['sharpe_size'])} sized; gain per trade {pt(zs['gain_per_trade'])} point, week-block $p={num(zs['p_week'], 3)}$"],
    [NAME["size_vol"], f"{zv['n']} trades: Sharpe {num(zv['sharpe_equal'])} equal, {num(zv['sharpe_both'])} with volatility; gain {pt(zv['gain_both'])} point (model alone {pt(zv['gain_model'])}), 5th pct {pt(zv['boot5_both'])}, $p={num(zv['p_week_both'], 3)}$"],
    [NAME["size_oi"], f"walk-forward 2023 to 2026, {zo['n']} trades: Sharpe {num(zo['sharpe_equal'])} equal, {num(zo['sharpe_oi_walkforward_cuts'])} with the tilt; gain {pt(zo['gain_oi_walkforward_cuts'])} point (volatility rule {pt(zo['gain_vol'])}), 5th pct {pt(zo['boot5_oi'])}, $p={num(zo['p_week_oi'], 3)}$"],
    [NAME["pit"], f"2020-02 to 2026-11: {pb['n']} trades on {pb['coins']} coins, mean {p2(pb['mean_net'])}, 5th pct {p2(pb['boot5'])}, random $p={num(pb['p_random'], 2)}$. Since 2022: {pl['n']} trades, mean {p2(pl['mean_net'])}, 5th pct {p2(pl['boot5'])}, $p={num(pl['p_random'], 3)}$"],
])
S("dgPitN", big(pb["n"])); S("dgPitCoins", str(pb["coins"])); S("dgPitMean", spctv(100 * pb["mean_net"])); S("dgPitBoot", spctv(100 * pb["boot5"])); S("dgPitP", num(pb["p_random"], 2))
S("dgPitKeptN", big(pb["n_kept"])); S("dgPitKeptMean", spctv(100 * pb["mean_kept"])); S("dgPitVetoMean", spctv(100 * pb["mean_vetoed"]))
S("dgPitLateN", big(pl["n"])); S("dgPitLateMean", spctv(100 * pl["mean_net"])); S("dgPitLateBoot", spctv(100 * pl["boot5"])); S("dgPitLateP", num(pl["p_random"], 3))
S("dgPitSeenN", str(ps["n"])); S("dgPitSeenMean", spctv(100 * ps["mean_net"])); assert ps["n_kept"] == 0
# power: what mean a forward sample of 200 trades would need for a 5th percentile above zero (normal approximation, trades independent)
x22 = T[T.t_in >= "2022-01-01"].ret; sd22 = float(x22.std()); S("dgSdLate", num(100 * sd22, 1) + "\\,\\%"); S("dgNeedMean", num(100 * 1.645 * sd22 / math.sqrt(200), 2) + "\\,\\%")
S("dgNeedMeanNum", num(100 * 1.645 * sd22 / math.sqrt(200), 2))
# overlap of the universes
sz_ = set(JF["size"]["universe"]); pit_ = set(JF["pit"]["eligible_at_freeze"]); sp_ = set(JF["breakout"]["assets"])
S("dgOverSize", str(len(sz_ & pit_))); S("dgSizeN", str(len(sz_))); S("dgPitElig", str(len(pit_))); S("dgSpotInPit", str(len(sp_ & pit_))); S("dgSpotInSize", str(len(sp_ & sz_)))
S("dgSpotMissing", ", ".join(sorted(s[:-4] for s in sp_ - pit_)))
# time needed at the historical rate (rates from the baseline counts; window ends read from the freeze files, window starts from the names of the baseline keys)
TIM = [("breakout", gi["n_all"], "2018-11-04", JF["gate"]["freeze_ts"], need["breakout"], "trades"), ("gate", gi["n_kept"], "2018-11-04", JF["gate"]["freeze_ts"], need["gate"], "kept trades"),
       ("size", zs["n"], "2022-01-01", JF["size"]["freeze_ts"], need["size"], "trades"), ("size_vol", zv["n"], "2022-01-01", JF["size"]["freeze_ts"], need["size_vol"], "trades"),
       ("size_oi", zo["n"], "2023-01-01", JF["size"]["freeze_ts"], need["size_oi"], "trades"), ("pit", pb["n"], "2020-02-01", "2026-11-30", need["pit"], "trades")]
rows_t = []; TM = {}
for k, n_, a_, b_, nd_, u_ in TIM:
    yrs = (pd.Timestamp(b_) - pd.Timestamp(a_)).days / 365.25; rate = n_ / yrs; mo = nd_ / rate * 12; TM[k] = (rate, mo)
    rows_t.append([NAME[k], f"{big(n_)} {u_}", f"{a_[:7]} to {b_[:7]}", f"{rate:.0f}", f"{nd_}", f"{mo:.1f}"])
table("time", rows_t)
S("dgRateEight", f"{TM['breakout'][0]:.0f}"); S("dgMonthsEight", f"{TM['breakout'][1]:.0f}"); S("dgMonthsPit", f"{TM['pit'][1]:.1f}"); S("dgMonthsSizeLo", f"{min(TM['size'][1], TM['size_vol'][1], TM['size_oi'][1]):.1f}")
S("dgMonthsSizeHi", f"{max(TM['size'][1], TM['size_vol'][1], TM['size_oi'][1]):.1f}"); S("dgMonthsGate", f"{TM['gate'][1]:.0f}"); S("dgRateKept", f"{TM['gate'][0]:.0f}")
S("dgExpectedEight", f"{TM['breakout'][0] * DAYS / 365.25:.1f}")
# delisting facts (exchange_info.csv, ended_done.csv, flat_extended.csv)
EI = pd.read_csv(f"{ROOT}/data/perp_pit_live/exchange_info.csv"); st_ = EI[(EI.status == "SETTLING") & (EI.contractType == "PERPETUAL")]
S("dgSettling", str(len(st_))); assert len(st_) == 143
S("dgEnded", str(len(pd.read_csv(f"{ROOT}/data/perp_pit_live/ended_done.csv")))); assert len(pd.read_csv(f"{ROOT}/data/perp_pit_live/ended_done.csv")) == 29
S("dgFlatNow", str(len(pd.read_csv(f"{ROOT}/data/perp4h/flat_extended.csv"))))
S("dgOldThreads", "12"); S("dgLinkTest", "$+$1.2508\\,\\%")                     # from RESEARCH_LOG.md (2026-12-24 evening): test result, no result file kept
S("dgFourBars", "4\\,011"); S("dgRefreezeTime", "16:57")                          # OMG flat bars and refreeze time: RESEARCH_LOG.md; frozen_at in the json is local time 17:57
S("dgFrozenAt", JF["pit"]["frozen_at"][11:16])

# =====================================================================================================================
# D07: cumulative return of the frozen strategies against Bitcoin (curves_vs_btc.csv / .json)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
V = pd.read_csv(f"{R}/curves_vs_btc.csv", index_col=0, parse_dates=True); VJ = json.load(open(f"{R}/curves_vs_btc.json"))
VF = pd.Timestamp(JF["breakout"]["freeze_ts"]).ceil("D"); assert str(VF.date()) == VJ["forward_from"][:10]
SER = [("btc", "Btc", "BTC buy-and-hold", "2019-01-01"), ("bo8", "Bo", "Breakout, 8 coins", "2019-01-01"), ("bo8_btc50", "BoG", "Breakout, 8 coins, BTC 50-day gate", "2019-01-01"),
       ("pit50", "Pit", "Breakout, top 50", "2020-02-01"), ("pit50_gate", "PitG", "Breakout, top 50, BTC 300-bar gate", "2020-02-01")]


def vstats(r):
    eq = (1 + r).cumprod(); yrs = len(r) / 365
    return dict(total=float(eq.iloc[-1] - 1), cagr=float(eq.iloc[-1] ** (1 / yrs) - 1), sharpe=float(r.mean() / r.std() * np.sqrt(365)) if r.std() > 0 else float("nan"), maxdd=float((eq / eq.cummax() - 1).min()))


def vwin(k, w, start):
    r = V[k].dropna(); r = r[r.index >= start]
    return r if w == "full" else (r[r.index >= "2022-01-01"] if w == "since2022" else r[r.index >= VF])


def bigpct(x, d=0): return ("" if x == 0 else (PLUS if x > 0 else MIN)) + f"{100 * abs(x):,.{d}f}".replace(",", "\\,") + "\\,\\%"


VS = {}
for k, tag, lab, start in SER:
    for w, wt in (("full", "Full"), ("since2022", "Late"), ("forward", "Fwd")):
        r = vwin(k, "full" if w == "full" else ("since2022" if w == "since2022" else "fwd"), start); st = vstats(r); js = VJ[k][w]
        for m in ("total", "cagr", "maxdd"): assert abs(st[m] - js[m]) < 1e-9, (k, w, m, st[m], js[m])
        assert (np.isnan(st["sharpe"]) and np.isnan(js["sharpe"])) or abs(st["sharpe"] - js["sharpe"]) < 1e-9, (k, w)
        VS[(k, w)] = dict(st, start=js["start"], end=js["end"], n=len(r), active=int((r != 0).sum()))
        S(f"dh{tag}{wt}Cagr", spctv(100 * st["cagr"], 1)); S(f"dh{tag}{wt}Sharpe", "n/a" if np.isnan(st["sharpe"]) else num(st["sharpe"]))
        S(f"dh{tag}{wt}DD", pctv(100 * st["maxdd"], 0)); S(f"dh{tag}{wt}Total", bigpct(st["total"], 1 if w == "forward" else 0))
        S(f"dh{tag}{wt}Cagrx", pctv(100 * st["cagr"], 1))
rb2 = V.btc[V.index >= "2020-02-01"]; sb2 = vstats(rb2); assert abs(sb2["cagr"] - VJ["btc_2020"]["full"]["cagr"]) < 1e-9 and abs(sb2["sharpe"] - VJ["btc_2020"]["full"]["sharpe"]) < 1e-9
S("dhBtcTwoCagr", spctv(100 * sb2["cagr"], 1)); S("dhBtcTwoSharpe", num(sb2["sharpe"])); S("dhBtcTwoDD", pctv(100 * sb2["maxdd"], 0)); S("dhBtcTwoTotal", bigpct(sb2["total"]))
S("dhLastDay", VJ["last_day"]); S("dhFwdFrom", VJ["forward_from"][:10]); S("dhFwdDays", str(VS[("btc", "forward")]["n"]))
S("dhBoFwdActive", str(VS[("bo8", "forward")]["active"])); S("dhPitFwdActive", str(VS[("pit50", "forward")]["active"]))
S("dhBoInMkt", pctv(100 * VS[("bo8", "full")]["active"] / VS[("bo8", "full")]["n"], 0)); S("dhPitInMkt", pctv(100 * VS[("pit50", "full")]["active"] / VS[("pit50", "full")]["n"], 0))
S("dhBoFullDays", big(VS[("bo8", "full")]["n"]))
SLAB = {"btc": "BTC buy-and-hold", "bo8": "Breakout, 8 coins", "bo8_btc50": "Breakout, 8 coins, 50-day gate", "pit50": "Breakout, top 50", "pit50_gate": "Breakout, top 50, 300-bar gate"}
rows_a = []
for k, tag, lab, start in SER:
    for w, wl in (("full", "all data"), ("since2022", "since 2022")):
        s_ = VS[(k, w)]; rows_a.append([SLAB[k], f"{wl} (from {s_['start'][:7]})", spctv(100 * s_["cagr"], 1), num(s_["sharpe"]), pctv(100 * s_["maxdd"], 0), bigpct(s_["total"])])
    if k == "btc":
        rows_a.append([SLAB[k], "from 2020-02 (window of the top 50)", spctv(100 * sb2["cagr"], 1), num(sb2["sharpe"]), pctv(100 * sb2["maxdd"], 0), bigpct(sb2["total"])])
table("curves", rows_a)
table("curvesfwd", [[SLAB[k], str(VS[(k, "forward")]["n"]), str(VS[(k, "forward")]["active"]), bigpct(VS[(k, "forward")]["total"], 1), pctv(100 * VS[(k, "forward")]["maxdd"], 1),
                     "n/a" if np.isnan(VS[(k, "forward")]["sharpe"]) else num(VS[(k, "forward")]["sharpe"])] for k, *_ in SER])
# figure: growth of 1 (log) and fall from the peak, each series from its own start
COLV = {"btc": "#85857f", "bo8": "#2a6fdb", "bo8_btc50": "#1b9e77", "pit50": "#e8643a", "pit50_gate": "#d6609a"}
with plt.rc_context({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#e6e6e1", "grid.linewidth": 0.5, "axes.edgecolor": "#888", "figure.dpi": 150, "legend.frameon": False}):
    fig, ax = plt.subplots(2, 1, figsize=(6.5, 4.9), sharex=True, gridspec_kw={"height_ratios": [1.6, 1], "hspace": 0.12})
    for k, tag, lab, start in SER:
        r = V[k].dropna(); r = r[r.index >= start]; eq = (1 + r).cumprod(); kw = dict(color=COLV[k], lw=1.1 if k == "btc" else 1.5, ls="--" if k == "btc" else "-")
        ax[0].plot(eq.index, eq, label=lab, **kw); ax[1].plot(eq.index, eq / eq.cummax() - 1, **kw)
    for a in ax: a.axvspan(VF, V.index[-1], color="#f0efe9", zorder=0)
    ax[0].set_yscale("log"); ax[0].set_ylabel("growth of 1 (log)"); ax[0].yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, _: f"{v:g}")); ax[0].set_yticks([0.5, 1, 2, 5, 10, 20])
    ax[0].legend(loc="lower left", bbox_to_anchor=(0, 1.02), ncol=2, fontsize=7); ax[1].set_ylabel("fall from the peak"); ax[1].yaxis.set_major_formatter(matplotlib.ticker.PercentFormatter(1, decimals=0))
    ax[0].text(VF - pd.Timedelta(days=20), ax[0].get_ylim()[0] * 1.1, "forward period", fontsize=7, color="#555", ha="right", va="bottom")
    fig.savefig(f"{OUT}/figures/fig_d07.pdf", bbox_inches="tight"); plt.close(fig)

# =====================================================================================================================
# D08 old venues 2017-2019 (idea 03): old_venues.json (run_old_venues.py), old_venues_trades.csv, old_venues_posthoc.json (run_old_venues_posthoc.py, POST HOC),
# data/old_venues (raw json and 4h pickles, not committed, read-only), spot_old.json (D05 comparison). Macro prefix "df" followed by a capital letter.
OVD = f"{ROOT}/data/old_venues"
OJ = json.load(open(f"{R}/old_venues.json")); OP = json.load(open(f"{R}/old_venues_posthoc.json")); OT = pd.read_csv(f"{R}/old_venues_trades.csv", parse_dates=["t_in"])
OG = {g["group"]: g for g in OJ["groups"]}
FF = 0.001
# --- download counts: recomputed from the raw files where possible
rawn = {v: [json.load(open(f)) for f in glob.glob(f"{OVD}/raw/{v}-*.json")] for v in ("bitfinex", "coinbase", "bitstamp")}
rawbars = {v: sum(1 for r in x if len(r) > 0) for v, x in rawn.items()}
serv = {v: len(glob.glob(f"{OVD}/{v}-*-4h.pkl")) for v in rawn}
assert sum(serv.values()) == OJ["series"] == 125
assert (rawbars["bitfinex"], rawbars["coinbase"], rawbars["bitstamp"]) == (119, 14, 5)       # agree with RESEARCH_LOG.md
S("dfSeries", str(OJ["series"])); S("dfSerBfx", str(serv["bitfinex"])); S("dfSerCb", str(serv["coinbase"])); S("dfSerBs", str(serv["bitstamp"]))
S("dfBfxBars", str(rawbars["bitfinex"])); S("dfCbBars", str(rawbars["coinbase"])); S("dfBsBars", str(rawbars["bitstamp"]))
S("dfBfxCand", "195"); S("dfCbProbed", "486"); S("dfBsPairs", "118")          # from RESEARCH_LOG.md (candidate and probe counts are not stored in a file)
S("dfThreads", "3"); S("dfPauseBfx", "3.0"); S("dfPauseCb", "0.35"); S("dfPauseBs", "0.5"); S("dfHttpErrors", "0")   # fetch_old_venues.py header; zero HTTP 403/418/429 from the log
S("dfFeeHigh", "0.2\\,\\%"); S("dfNeed", "200"); S("dfTopN", "20"); S("dfBtcFall", "73\\,\\%"); S("dfSpotLoss", "2.46")       # pre-registration header (BTC 2018 fall, Binance spot 2018 H2 mean)
# --- pre-registered result
S("dfN", str(len(OT))); S("dfCoins", str(OT.coin.nunique())); assert len(OT) == OG["ALL"]["n"] and OT.coin.nunique() == OG["ALL"]["coins"]
assert abs(100 * OT.ret.mean() - OG["ALL"]["mean_pct"]) < 1e-9 and abs((OT.ret > 0).mean() - OG["ALL"]["win"]) < 1e-9
S("dfMean", spctv(OG["ALL"]["mean_pct"])); S("dfWin", pctv(100 * OG["ALL"]["win"], 0)); S("dfBootLo", sgn(OG["ALL"]["boot5"])); S("dfBootHi", sgn(OG["ALL"]["boot95"]))
rgO = np.random.default_rng(SEED)
def wk_o(e): return e.assign(w=e.t_in.dt.to_period("W")).groupby("w").ret.agg(["sum", "count"])
def boot_o(e, B=B):
    a = wk_o(e); s = rgO.integers(0, len(a), (B, len(a))); c = a["count"].values[s].sum(1); ok = c > 0
    return 100 * np.percentile(a["sum"].values[s].sum(1)[ok] / c[ok], [5, 95])
rbo = boot_o(OT); assert abs(rbo[0] - OG["ALL"]["boot5"]) < 0.4 and abs(rbo[1] - OG["ALL"]["boot95"]) < 0.5, (rbo, OG["ALL"])
S("dfBootRecLo", sgn(rbo[0])); S("dfBootRecHi", sgn(rbo[1]))
assert OJ["N"] and OJ["S1"] and OJ["S2"] and not OJ["S3"] and OJ["verdict"] == "confirmed"
def pv(x, d=2):
    return "<0.001" if x < 0.001 else "=" + num(x, d)
RO = OJ["random"]; S("dfRndMean", spctv(RO["mean"])); S("dfRndNinetyFive", spctv(RO["p95"])); S("dfRndP", pv(RO["p"])); S("dfRndGap", sgn(RO["obs"] - RO["mean"], 1))
GO = OJ["gate"]; ko, vo = OT[OT.btc50 == 1], OT[OT.btc50 == 0]
assert len(ko) == GO["n_kept"] and len(vo) == GO["n_blocked"] and abs(100 * ko.ret.mean() - GO["kept"]) < 1e-9 and abs(100 * vo.ret.mean() - GO["blocked"]) < 1e-9
S("dfGateKept", spctv(GO["kept"])); S("dfGateKeptN", str(GO["n_kept"])); S("dfGateBlocked", spctv(GO["blocked"])); S("dfGateBlockedN", str(GO["n_blocked"]))
S("dfGateLo", sgn(GO["diff5"])); S("dfGateHi", sgn(GO["diff95"])); S("dfGateP", num(GO["p"], 2))
PO = OJ["portfolio"]; S("dfSharpe", num(PO["sharpe"])); S("dfHoldSharpe", num(PO["hold_sharpe"])); S("dfDD", pctv(100 * PO["maxdd"], 0)); S("dfHoldDD", pctv(100 * PO["hold_maxdd"], 0))
S("dfTotal", spctv(100 * PO["total"], 0)); S("dfHoldTotal", spctv(100 * PO["hold_total"], 0))
vco = OT.coin.value_counts(); assert abs(vco.head(3).sum() / len(OT) - OJ["top3_share"]) < 1e-12
S("dfTopShare", pctv(100 * OJ["top3_share"], 0)); S("dfTopNames", ", ".join(f"{a_} {n_}" for a_, n_ in vco.head(3).items()))
S("dfEligMin", str(OJ["elig"]["min"])); S("dfEligMedian", str(OJ["elig"]["median"])); S("dfEligMax", str(OJ["elig"]["max"]))
S("dfFeeHighMean", spctv(OG["ALL at 0.2 %/side"]["mean_pct"])); S("dfFeeHighLo", sgn(OG["ALL at 0.2 %/side"]["boot5"]))
assert abs(100 * (OT.ret - 2 * FF).mean() - OG["ALL at 0.2 %/side"]["mean_pct"]) < 1e-9
S("dfPooledN", str(OJ["pooled_binance"]["n"])); S("dfPooledMean", spctv(OJ["pooled_binance"]["mean_pct"])); S("dfPooledLo", sgn(OJ["pooled_binance"]["boot5"])); S("dfPooledHi", sgn(OJ["pooled_binance"]["boot95"]))
# --- subsets (reported, not criteria); every row checked against the trade file
OT["half"] = np.where(OT.t_in < "2017-07-01", "2017 H1", np.where(OT.t_in < "2018-01-01", "2017 H2", np.where(OT.t_in < "2018-07-01", "2018 H1", np.where(OT.t_in < "2019-01-01", "2018 H2", "2019 Jan-Aug"))))
bin_coins = {os.path.basename(f).split("-")[1][:-4] for f in glob.glob(f"{ROOT}/data/spot_old/spot-*-4h.pkl")}
ovl = OT.coin.isin(bin_coins) & (OT.t_in >= "2018-01-01"); assert abs(ovl.mean() - OJ["overlap_share"]) < 1e-12
subs = {"2017 H1": OT[OT.half == "2017 H1"], "2017 H2": OT[OT.half == "2017 H2"], "2018 H1": OT[OT.half == "2018 H1"], "2018 H2": OT[OT.half == "2018 H2"], "2019 Jan-Aug": OT[OT.half == "2019 Jan-Aug"],
        "overlap with Binance test": OT[ovl], "no overlap": OT[~ovl], "coins without a Binance USDT pair": OT[~OT.coin.isin(bin_coins)],
        "venue bitfinex": OT[OT.venue == "bitfinex"], "venue coinbase": OT[OT.venue == "coinbase"], "venue bitstamp": OT[OT.venue == "bitstamp"]}
for k_, e_ in subs.items():
    g = OG[k_]; assert len(e_) == g["n"] and e_.coin.nunique() == g["coins"] and abs(100 * e_.ret.mean() - g["mean_pct"]) < 1e-9, k_
def cell(g): return sgn(g["boot5"]) if not np.isnan(g["boot5"]) else "not computed"
labs = {"2017 H1": "2017 first half", "2017 H2": "2017 second half", "2018 H1": "2018 first half", "2018 H2": "2018 second half", "2019 Jan-Aug": "2019 January to August",
        "overlap with Binance test": "Coins and dates of the Binance spot test (D05)", "no overlap": "All other trades", "coins without a Binance USDT pair": "Coins with no Binance USDT pair before September 2019",
        "venue bitfinex": "Bitfinex", "venue coinbase": "Coinbase", "venue bitstamp": "Bitstamp"}
S("dfHalfAN", str(OG["2017 H1"]["n"])); S("dfHalfAMean", spctv(OG["2017 H1"]["mean_pct"], 1)); S("dfHalfBN", str(OG["2017 H2"]["n"])); S("dfHalfBMean", spctv(OG["2017 H2"]["mean_pct"], 1))
S("dfHalfCN", str(OG["2018 H1"]["n"])); S("dfHalfCMean", spctv(OG["2018 H1"]["mean_pct"], 1)); S("dfHalfDN", str(OG["2018 H2"]["n"])); S("dfHalfDMean", spctv(OG["2018 H2"]["mean_pct"], 1))
S("dfHalfEN", str(OG["2019 Jan-Aug"]["n"])); S("dfHalfEMean", spctv(OG["2019 Jan-Aug"]["mean_pct"], 1)); S("dfHalfELo", sgn(OG["2019 Jan-Aug"]["boot5"], 1))
S("dfHalfCLo", sgn(OG["2018 H1"]["boot5"], 1)); S("dfHalfDLo", sgn(OG["2018 H2"]["boot5"], 1))
S("dfOvlN", str(OG["overlap with Binance test"]["n"])); S("dfOvlMean", spctv(OG["overlap with Binance test"]["mean_pct"])); S("dfOvlLo", sgn(OG["overlap with Binance test"]["boot5"])); S("dfOvlHi", sgn(OG["overlap with Binance test"]["boot95"]))
S("dfOvlShare", pctv(100 * OJ["overlap_share"], 0)); S("dfOvlCoins", str(OG["overlap with Binance test"]["coins"]))
S("dfNoOvlN", str(OG["no overlap"]["n"])); S("dfNoOvlMean", spctv(OG["no overlap"]["mean_pct"])); S("dfNoOvlLo", sgn(OG["no overlap"]["boot5"])); S("dfNoOvlCoins", str(OG["no overlap"]["coins"]))
S("dfNoBinN", str(OG["coins without a Binance USDT pair"]["n"])); S("dfNoBinMean", spctv(OG["coins without a Binance USDT pair"]["mean_pct"])); S("dfNoBinLo", sgn(OG["coins without a Binance USDT pair"]["boot5"])); S("dfNoBinHi", sgn(OG["coins without a Binance USDT pair"]["boot95"])); S("dfNoBinCoins", str(OG["coins without a Binance USDT pair"]["coins"]))
for k_, tag in (("venue bitfinex", "Bfx"), ("venue coinbase", "Cb"), ("venue bitstamp", "Bs")):
    S(f"df{tag}N", str(OG[k_]["n"])); S(f"df{tag}Mean", spctv(OG[k_]["mean_pct"], 1)); S(f"df{tag}Coins", str(OG[k_]["coins"]))
bsT = OT[OT.venue == "bitstamp"]; S("dfBsXrpN", str((bsT.coin == "XRP").sum())); S("dfBsBchN", str((bsT.coin == "BCH").sum()))
S("dfBsMeanNoTwo", spctv(100 * bsT.sort_values("ret").ret.iloc[:-2].mean(), 1))
subrows = [[labs[k_], str(OG[k_]["n"]), str(OG[k_]["coins"]), sgn(OG[k_]["mean_pct"]), pctv(100 * OG[k_]["win"], 0), cell(OG[k_]), sgn(OG[k_]["boot95"]) if not np.isnan(OG[k_]["boot95"]) else "not computed"] for k_ in labs]
table("ov_subsets", subrows)
# --- POST HOC part: median, mean without the 5 largest, 2017 against 2018-2019 (run_old_venues_posthoc.py); recomputed from the trade file
srt = OT.sort_values("ret")
assert abs(100 * OT.ret.median() - OP["median_pct"]) < 1e-9 and abs(100 * srt.ret.iloc[:-5].mean() - OP["mean_wo_top5_pct"]) < 1e-9
S("dfMedian", spctv(OP["median_pct"])); S("dfMeanNoTop", spctv(OP["mean_wo_top5_pct"]))
S("dfTopFiveShare", pctv(100 * srt.ret.iloc[-5:].sum() / OT.ret.sum(), 0))
S("dfNoTopTwoMean", spctv(100 * srt.ret.iloc[:-2].mean(), 1))
pt = {"2017": OT[OT.t_in < "2018-01-01"], "2018-2019": OT[OT.t_in >= "2018-01-01"]}; PP = OP["parts"]
for k_, e_ in pt.items():
    p = PP[k_]; assert len(e_) == p["n"] and e_.coin.nunique() == p["coins"] and abs(100 * e_.ret.mean() - p["mean_pct"]) < 1e-9, k_
    kk_, vv_ = e_[e_.btc50 == 1], e_[e_.btc50 == 0]; assert len(kk_) == p["n_kept"] and len(vv_) == p["n_blocked"] and abs(100 * kk_.ret.mean() - p["kept"]) < 1e-9 and abs(100 * vv_.ret.mean() - p["blocked"]) < 1e-9
    rb_ = boot_o(e_); assert abs(rb_[0] - p["boot5"]) < 0.6 and abs(rb_[1] - p["boot95"]) < 0.8, (k_, rb_, p)
    t_ = "Y" if k_ == "2017" else "L"
    S(f"dfP{t_}N", str(p["n"])); S(f"dfP{t_}Coins", str(p["coins"])); S(f"dfP{t_}Mean", spctv(p["mean_pct"])); S(f"dfP{t_}Lo", sgn(p["boot5"])); S(f"dfP{t_}Hi", sgn(p["boot95"]))
    S(f"dfP{t_}RndMean", spctv(p["rand_mean"])); S(f"dfP{t_}RndP", pv(p["rand_p"])); S(f"dfP{t_}Kept", spctv(p["kept"])); S(f"dfP{t_}Blocked", spctv(p["blocked"]))
    S(f"dfP{t_}KeptN", str(p["n_kept"])); S(f"dfP{t_}BlockedN", str(p["n_blocked"]))
S("dfPYShare", pctv(100 * PP["2017"]["n"] / len(OT), 0))
S("dfPYSumShare", pctv(100 * pt["2017"].ret.sum() / OT.ret.sum(), 0))
S("dfPLFee", spctv(100 * (pt["2018-2019"].ret - 2 * FF).mean()))
# 2018-2019 random-control p: recomputed with the code of run_old_venues.py (imported, read-only)
import sys; sys.path.insert(0, f"{ROOT}/src/meta_labeling")
import warnings; warnings.filterwarnings("ignore")
import run_old_venues as RV
SV = RV.load_venues(); chv, _ = RV.choice(SV)
rnd_l, _ = RV.random_control(SV, chv, pt["2018-2019"].reset_index(drop=True)); pl_ = float((rnd_l >= pt["2018-2019"].ret.mean()).mean())
assert abs(pl_ - PP["2018-2019"]["rand_p"]) < 0.04, (pl_, PP["2018-2019"]["rand_p"])
S("dfPLRndRecP", pv(pl_)); S("dfPLRndRecMean", spctv(100 * rnd_l.mean()))
# comparison with D05 (Binance spot, spot_old.json) on the same period
cmp_ = [["Venue", "Binance spot (D05)", "Bitfinex, Coinbase, Bitstamp"],
        ["Trades, coins", f"{SG['ALL']['n']}, {SG['ALL']['coins']}", f"{PP['2018-2019']['n']}, {PP['2018-2019']['coins']}"],
        ["Mean net per trade (\\%)", sgn(SG["ALL"]["mean_pct"]), sgn(PP["2018-2019"]["mean_pct"])],
        ["Interval, 5th to 95th percentile", f"[{sgn(SG['ALL']['boot5'])}, {sgn(SG['ALL']['boot95'])}]", f"[{sgn(PP['2018-2019']['boot5'])}, {sgn(PP['2018-2019']['boot95'])}]"],
        ["Random entries: mean (\\%), $p$", f"{sgn(SJ['random']['mean'])}, {num(SJ['random']['p'], 2)}", f"{sgn(PP['2018-2019']['rand_mean'])}, {num(PP['2018-2019']['rand_p'], 2)}"],
        ["BTC gate: kept (\\%) / blocked (\\%)", f"{sgn(SJ['gate']['kept'])} / {sgn(SJ['gate']['blocked'])}", f"{sgn(PP['2018-2019']['kept'])} / {sgn(PP['2018-2019']['blocked'])}"]]
table("ov_vs_d05", cmp_[1:])
# --- five largest trades: from the trade file; return checked against the prices of the stored bars
top = OT.sort_values("ret", ascending=False).head(5); rows_t = []
for _, r in top.iterrows():
    d_ = pd.read_pickle(f"{OVD}/{r.venue}-{r.coin}-4h.pkl"); o_ = d_.open.values; i0, i1 = int(r.i_in), int(r.i_out)
    assert abs((o_[i1] / o_[i0]) * (1 - FF) ** 2 - 1 - r.ret) < 1e-9, (r.asset, o_[i1] / o_[i0], r.ret)
    assert pd.Timestamp(d_.open_date.iloc[i0]) == r.t_in
    rows_t.append([str(r.t_in)[:16], f"{r.coin} on {r.venue.capitalize()}", f"{o_[i0]:.4g}", f"{o_[i1]:.4g}", sgn(100 * r.ret, 0), f"{d_.qvol.iloc[max(0, i0 - 12):i0].mean() / 1e6:.2f}"])
table("ov_top", rows_t)
S("dfTopOneRet", spctv(100 * top.ret.iloc[0], 0)); S("dfTopOneCoin", f"{top.coin.iloc[0]} on {top.venue.iloc[0].capitalize()}"); S("dfTopOneDate", str(top.t_in.iloc[0])[:10])
S("dfNegWorst", spctv(100 * OT.ret.min(), 0))
# thin markets: median quote volume of the 12 bars before entry, over all trades, in thousands of dollars
vol_ = []
for (v_, c_), e_ in OT.groupby(["venue", "coin"]):
    d_ = pd.read_pickle(f"{OVD}/{v_}-{c_}-4h.pkl")
    for i0 in e_.i_in.astype(int): vol_.append(d_.qvol.iloc[max(0, i0 - 12):i0].mean())
vol_ = np.array(vol_); S("dfVolMedK", f"{np.median(vol_) / 1e3:,.0f}".replace(",", "\\,")); S("dfVolLowQK", f"{np.percentile(vol_, 10) / 1e3:,.0f}".replace(",", "\\,"))
# --- figure: mean per trade by half-year with 90 % interval, and cumulative sum of trade returns
with plt.rc_context({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#e6e6e1", "grid.linewidth": 0.5, "axes.edgecolor": "#888", "figure.dpi": 150, "legend.frameon": False}):
    fig, ax = plt.subplots(2, 1, figsize=(6.5, 5.2), gridspec_kw={"height_ratios": [1, 1], "hspace": 0.55})
    ks = ["2017 H1", "2017 H2", "2018 H1", "2018 H2", "2019 Jan-Aug"]; xs = np.arange(len(ks))
    mu = np.array([OG[k]["mean_pct"] for k in ks]); lo = np.array([OG[k]["boot5"] for k in ks]); hi = np.array([OG[k]["boot95"] for k in ks])
    ax[0].axhline(0, color="#555", lw=0.8); ax[0].errorbar(xs, mu, yerr=[mu - lo, hi - mu], fmt="o", color="#2a6fdb", ecolor="#2a6fdb", capsize=3, lw=1.3, ms=5)
    for x_, k in zip(xs, ks): ax[0].text(x_ + 0.14, OG[k]["mean_pct"], f"  n={OG[k]['n']}", fontsize=7, va="center", color="#444")
    ax[0].set_xticks(xs); ax[0].set_xticklabels(["2017 H1", "2017 H2", "2018 H1", "2018 H2", "2019 Jan-Aug"]); ax[0].set_xlim(-0.4, len(ks) - 0.4)
    ax[0].set_ylabel("mean net return per trade (%)"); ax[0].set_title("Mean per trade by half-year, with the 90 % interval (week blocks)", fontsize=8, loc="left")
    s_ = OT.sort_values("t_in"); cs = 100 * s_.ret.cumsum().values; no5 = s_[~s_.index.isin(top.index)]; cs2 = 100 * no5.ret.cumsum().values
    ax[1].plot(s_.t_in, cs, color="#2a6fdb", lw=1.5, label="all trades"); ax[1].plot(no5.t_in, cs2, color="#e8643a", lw=1.3, ls="--", label="without the 5 largest trades")
    ax[1].axvline(pd.Timestamp("2018-01-01"), color="#555", lw=0.8, ls=":"); ax[1].text(pd.Timestamp("2018-01-20"), ax[1].get_ylim()[1] * 0.08, "2018-01-01", fontsize=7, color="#555")
    ax[1].set_ylabel("sum of trade returns (points)"); ax[1].set_xlabel("entry date"); ax[1].legend(loc="lower right"); ax[1].set_title("Cumulative sum of the net returns of the trades, by entry date", fontsize=8, loc="left")
    fig.savefig(f"{OUT}/figures/fig_d08.pdf", bbox_inches="tight"); plt.close(fig)
S("dfCumEnd", sgn(cs[-1], 0)); S("dfCumYear", sgn(100 * pt["2017"].ret.sum(), 0)); S("dfCumLate", sgn(100 * pt["2018-2019"].ret.sum(), 0))
S("dfCumNoTopEnd", sgn(cs2[-1], 0))

# =====================================================================================================================
# D09 power of the frozen forward tests (idea 08): forward_power.json (run_forward_power.py; header = pre-registration, commit 3efd3d4), pit_universe_trades.csv, pit_universe.json.
# Macro prefix "di" followed by a capital letter. Suffixes of the sample sizes: A = 100, B = 200, C = 400, E = 800.
from scipy.stats import norm
PJ = json.load(open(f"{R}/forward_power.json")); PNS = [100, 200, 400, 800]; PTAG = {100: "A", 200: "B", 400: "C", 800: "E"}
PDS = [0, 0.25, 0.5, 1.0, 1.5, 2.0, 3.0]; PC = {(c["n"], c["D"]): c for c in PJ["cells"]}
assert len(PC) == 28 and PJ["n_trades_source"] == len(T) == 2502
wkp = T.t_in.dt.to_period("W"); assert wkp.nunique() == PJ["weeks_source"]
sd_ = 100 * T.ret.std(ddof=0); assert abs(sd_ - PJ["sd_trade_pts"]) < 1e-9
rate_ = len(T) / ((T.t_in.max() - T.t_in.min()).days / 30.44); assert abs(rate_ - PJ["rate_pit_per_month"]) < 1e-9
S("diSrcN", big(len(T))); S("diWeeks", str(PJ["weeks_source"])); S("diSd", num(sd_, 1)); S("diRate", num(rate_, 1)); S("diRateEight", num(PJ["rate_8coins_per_month"], 0))
assert J["groups"][0]["group"] == "ALL"; S("diMeanPit", spctv(J["groups"][0]["mean_pct"])); S("diEffAll", sgn(J["groups"][0]["mean_pct"])); S("diEffOld", num(3.2, 1)); S("diEffOther", sgn(1.66)); S("diEffNew", sgn(0.06))
# constants of the script header (design, not results)
S("diSamples", "1\\,000"); S("diBootDraws", "500"); S("diSeed", "20261225"); S("diGridMax", "5"); S("diFineStep", "0.1"); S("diNeedBo", "100"); S("diNeedPit", "200")
S("diLenient", "0.10"); S("diAcceptLevel", "0.8"); S("diAlphaPct", "5\\,\\%")
# table P(accept) and P(reject): rows = D, columns = n
table("pw_power", [[num(D_, 2)] + [num(PC[(n_, D_)]["p_accept"], 3) for n_ in PNS] + [num(PC[(n_, D_)]["p_reject"], 3) for n_ in PNS] for D_ in PDS])
for n_ in PNS:
    t_ = PTAG[n_]
    S(f"diAccZero{t_}", num(PC[(n_, 0)]["p_accept"], 3)); S(f"diRejZero{t_}", num(PC[(n_, 0)]["p_reject"], 2)); S(f"diAccOne{t_}", num(PC[(n_, 1.0)]["p_accept"], 3))
    S(f"diAccThree{t_}", num(PC[(n_, 3.0)]["p_accept"], 3)); S(f"diSe{t_}", num(PJ["se_mean_pts"][str(n_)], 2))
    rp = PJ["ref_power"][str(n_)]; S(f"diRefAll{t_}", num(rp["ALL point-in-time"], 3)); S(f"diRefOld{t_}", num(rp["OLD coin list"], 3)); S(f"diRefOth{t_}", num(rp["other exchanges 2018-2019"], 3))
    S(f"diMonths{t_}", num(n_ / rate_, 1)); S(f"diMonthsEight{t_}", num(n_ / PJ["rate_8coins_per_month"], 0)); S(f"diYearsEight{t_}", num(n_ / PJ["rate_8coins_per_month"] / 12, 1))
S("diMdeC", num(PJ["mde80"]["400"], 1)); S("diMdeE", num(PJ["mde80"]["800"], 1)); assert PJ["mde80"]["100"] is None and PJ["mde80"]["200"] is None
# reference effects of the header (values of earlier result files, rounded in the header)
REFP = [("NEW coins (D01)", "NEW coins", 0.06), ("Binance spot 2018-2019 (D05)", "Binance spot 2018-2019", 0.50), ("Other exchanges 2018-2019 (D08)", "other exchanges 2018-2019", 1.66),
        ("All point-in-time coins (D01)", "ALL point-in-time", 1.94), ("Earlier coin list, OLD (D02)", "OLD coin list", 3.2)]
table("pw_ref", [[lab_, sgn(v_)] + [num(PJ["ref_power"][str(n_)][k_], 3) for n_ in PNS] for lab_, k_, v_ in REFP])
# MDE80 and standard error by n; history check and normal approximation (POST HOC: computed after the result)
se_hist = (J["groups"][0]["boot95"] - J["groups"][0]["boot5"]) / (2 * norm.ppf(0.95)); z80 = norm.ppf(0.95) + norm.ppf(0.80)
S("diSeHist", num(se_hist, 2)); S("diSeHistN", big(len(T))); S("diZEight", num(z80, 2))
rows_m = []
for n_ in PNS:
    sh_ = se_hist * np.sqrt(len(T) / n_); S(f"diSeHist{PTAG[n_]}", num(sh_, 2)); mde_ = PJ["mde80"][str(n_)]
    rows_m.append([str(n_), num(PJ["se_mean_pts"][str(n_)], 2), num(sh_, 2), f"above {num(5, 0)}" if mde_ is None else num(mde_, 1), num(z80 * PJ["se_mean_pts"][str(n_)], 1), num(n_ / rate_, 1), num(n_ / PJ["rate_8coins_per_month"], 0)])
    S(f"diMdeNorm{PTAG[n_]}", num(z80 * PJ["se_mean_pts"][str(n_)], 1))
table("pw_mde", rows_m)
# P4 extrapolation by sqrt(n) scaling of the standard error, ESTIMATE (not simulated)
se8 = PJ["se_mean_pts"]["800"]; n_need = 800 * (se8 * z80 / 1.0) ** 2; mo_need = n_need / rate_
S("diExtN", big(round(n_need, -2))); S("diExtMonths", big(round(mo_need, 0))); S("diExtYears", num(mo_need / 12, 0)); S("diExtSe", num(1.0 / z80, 2))
# decisions
P2 = PC[(200, 0)]["p_accept"] > 0.10; P3 = PC[(200, 1.0)]["p_accept"] < 0.8; mde200 = PJ["mde80"]["200"]; P4 = (mde200 is None) or mde200 > 1.0
ext_ = [n_ for n_ in PNS if PC[(n_, 1.0)]["p_accept"] >= 0.8]
assert (P2, P3, P4, bool(ext_)) == (PJ["P2_too_lenient"], PJ["P3_must_state_mde"], PJ["P4_extension"], PJ["P4_extension_n"] is not None) == (False, True, True, False)
# figure: P(accept) against D, one line per n
with plt.rc_context({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#e6e6e1", "grid.linewidth": 0.5, "axes.edgecolor": "#888", "figure.dpi": 150, "legend.frameon": False}):
    fig, ax = plt.subplots(figsize=(6.5, 3.9)); colp = {100: "#85857f", 200: "#2a6fdb", 400: "#1b9e77", 800: "#e8643a"}
    for n_ in PNS: ax.plot(PDS, [PC[(n_, D_)]["p_accept"] for D_ in PDS], marker="o", ms=3.5, lw=1.5, color=colp[n_], label=f"n = {n_}")
    ax.axhline(0.8, color="#555", lw=0.8, ls="--"); ax.text(3.38, 0.815, "0.8", fontsize=7, color="#555", ha="right")
    for i_, (lab_, k_, v_) in enumerate(REFP):
        ax.axvline(v_, color="#bbb", lw=0.8, ls=":"); ax.text(v_ - 0.03 if i_ == 4 else v_ + 0.03, 0.99 - 0.07 * (i_ % 2), lab_.split(" (")[0], fontsize=6.3, color="#666", va="top", ha="right" if i_ == 4 else "left")
    ax.set_xlim(0, 3.4); ax.set_ylim(0, 1.0); ax.set_xlabel("true mean edge D (points per trade)"); ax.set_ylabel("probability of ACCEPT"); ax.legend(loc="center left", bbox_to_anchor=(0.0, 0.55))
    fig.savefig(f"{OUT}/figures/fig_d09.pdf", bbox_inches="tight"); plt.close(fig)

# =====================================================================================================================
# D10 mirror short rule (idea 04): short_breakdown.json, short_breakdown_trades.csv (run_short_breakdown.py; header = pre-registration, commit 3efd3d4), pit_universe_trades.csv, pit_funding.json.
# Macro prefix "dj" followed by a capital letter.
HJ = json.load(open(f"{R}/short_breakdown.json")); HT = pd.read_csv(f"{R}/short_breakdown_trades.csv", parse_dates=["t_in"]); HG = {g["group"]: g for g in HJ["groups"]}
assert len(HT) == HJ["n"] and HT.asset.nunique() == HJ["coins"] and int(HT.miss.sum()) == HJ["missing_funding"] and np.allclose(HT.retf, HT.ret + HT.fund)
assert abs(100 * HT.retf.mean() - HG["ALL"]["mean_pct"]) < 1e-9 and abs(100 * HT.ret.mean() - HG["ALL before funding"]["mean_pct"]) < 1e-9 and abs(100 * HT.fund.mean() - HJ["fund_mean_pct"]) < 1e-9
assert abs((HT.retf > 0).mean() - HG["ALL"]["win"]) < 1e-12
rgH = np.random.default_rng(SEED)
def boot_h(r_, t_, B=B):
    a = r_.groupby(t_.dt.to_period("W")).agg(["sum", "count"]); s = rgH.integers(0, len(a), (B, len(a))); return 100 * np.percentile(a["sum"].values[s].sum(1) / a["count"].values[s].sum(1), [5, 95])
rbh = boot_h(HT.retf, HT.t_in); assert abs(rbh[0] - HG["ALL"]["boot5"]) < 0.4 and abs(rbh[1] - HG["ALL"]["boot95"]) < 0.4, (rbh, HG["ALL"])
# subset rows checked against the trade file
subs_h = {"ALL": HT, "ALL before funding": HT, "NEW coins": HT[HT.new], "OLD coins": HT[~HT.new], "ALIVE": HT[HT.grp == "ALIVE"], "DEAD": HT[HT.grp == "DEAD"], "ALL 2022+": HT[HT.t_in >= "2022-01-01"],
          "BTC above SMA50d": HT[HT.btc50 == 1], "BTC below SMA50d": HT[HT.btc50 == 0]}
for k_, e_ in subs_h.items():
    g = HG[k_]; col_ = "ret" if k_ == "ALL before funding" else "retf"
    assert len(e_) == g["n"] and e_.asset.nunique() == g["coins"] and abs(100 * e_[col_].mean() - g["mean_pct"]) < 1e-9, k_
e02 = HT.retf - 0.002; assert abs(100 * e02.mean() - HJ["fee02"]["mean_pct"]) < 1e-9
def cellh(g, k): return sgn(g[k])
S("djN", big(HJ["n"])); S("djCoins", str(HJ["coins"])); S("djMiss", str(HJ["missing_funding"])); S("djMean", spctv(HG["ALL"]["mean_pct"])); S("djBefore", spctv(HG["ALL before funding"]["mean_pct"]))
S("djFund", sgn(HJ["fund_mean_pct"])); S("djWin", pctv(100 * HG["ALL"]["win"], 0)); S("djLo", sgn(HG["ALL"]["boot5"])); S("djHi", sgn(HG["ALL"]["boot95"])); S("djLoRec", sgn(rbh[0])); S("djHiRec", sgn(rbh[1]))
S("djBeforeLo", sgn(HG["ALL before funding"]["boot5"])); S("djBeforeHi", sgn(HG["ALL before funding"]["boot95"]))
S("djFundNeg", pctv(100 * (HT.fund[~HT.miss] < 0).mean(), 0)); S("djFundPos", pctv(100 * (HT.fund[~HT.miss] > 0).mean(), 0))
RH = HJ["random"]; assert abs(RH["obs"] - HG["ALL"]["mean_pct"]) < 1e-9
S("djRndMean", spctv(RH["mean"])); S("djRndNinetyFive", spctv(RH["p95"])); S("djRndP", pv(RH["p"], 3)); S("djRndGap", num(abs(RH["obs"] - RH["mean"]))); S("djRndShare", pctv(100 * RH["p"], 1))
S("djNewN", str(HG["NEW coins"]["n"])); S("djNewCoins", str(HG["NEW coins"]["coins"])); S("djNewMean", spctv(HG["NEW coins"]["mean_pct"])); S("djNewLo", sgn(HG["NEW coins"]["boot5"])); S("djNewHi", sgn(HG["NEW coins"]["boot95"]))
S("djOldMean", spctv(HG["OLD coins"]["mean_pct"])); S("djOldN", str(HG["OLD coins"]["n"])); S("djOldCoins", str(HG["OLD coins"]["coins"]))
S("djAliveMean", spctv(HG["ALIVE"]["mean_pct"])); S("djDeadMean", spctv(HG["DEAD"]["mean_pct"])); S("djDeadN", str(HG["DEAD"]["n"]))
S("djLateN", str(HG["ALL 2022+"]["n"])); S("djLateMean", spctv(HG["ALL 2022+"]["mean_pct"])); S("djLateLo", sgn(HG["ALL 2022+"]["boot5"])); S("djLateHi", sgn(HG["ALL 2022+"]["boot95"]))
S("djAboveN", str(HG["BTC above SMA50d"]["n"])); S("djAboveMean", spctv(HG["BTC above SMA50d"]["mean_pct"])); S("djBelowN", str(HG["BTC below SMA50d"]["n"])); S("djBelowMean", spctv(HG["BTC below SMA50d"]["mean_pct"]))
S("djAboveHi", sgn(HG["BTC above SMA50d"]["boot95"])); S("djGateLo", sgn(HJ["gate_diff"]["lo"])); S("djGateHi", sgn(HJ["gate_diff"]["hi"])); S("djGateP", num(HJ["gate_diff"]["p"], 2))
S("djGateDiff", sgn(HG["BTC below SMA50d"]["mean_pct"] - HG["BTC above SMA50d"]["mean_pct"]))
S("djFeeHigh", "0.2\\,\\%"); S("djFeeMean", spctv(HJ["fee02"]["mean_pct"])); S("djFeeLo", sgn(HJ["fee02"]["boot5"])); S("djFeeHi", sgn(HJ["fee02"]["boot95"]))
S("djNeed", "500"); S("djAlpha", "5\\,\\%"); S("djSeed", "20261225"); S("djBootDraws", "2\\,000"); S("djRndDraws", "1\\,000"); S("djFeeSide", "0.1\\,\\%")
S("djNoTradeFrom", "2026-10-25"); S("djNoTradeTo", "2026-12-14"); S("djFallLo", "37\\,\\%"); S("djFallHi", "46\\,\\%")   # header of run_short_breakdown.py
S("djZb", "2.0"); S("djSpike", "1.5"); S("djHold", "24"); S("djK", "12")
# weekly correlation with the long trades (same definition as the script: weekly sums of returns, 0 for a missing week), recomputed
wl_ = T.assign(w=T.t_in.dt.to_period("W")).groupby("w").ret.sum(); ws_ = HT.assign(w=HT.t_in.dt.to_period("W")).groupby("w").retf.sum(); wi_ = wl_.index.union(ws_.index)
corr_ = float(np.corrcoef(wl_.reindex(wi_, fill_value=0), ws_.reindex(wi_, fill_value=0))[0, 1]); assert abs(corr_ - HJ["corr_weekly_long"]) < 1e-9
S("djCorr", sgn(corr_)); PH = HJ["portfolio"]; assert abs(PH["long"] - J["portfolio"]["sharpe"]) < 1e-9
S("djSharpeShort", num(PH["short"])); S("djSharpeLong", num(PH["long"])); S("djSharpeBoth", num(PH["long_plus_short"])); S("djShortDD", pctv(100 * PH["short_maxdd"], 0))
# download facts: the counts of files asked, received, absent and lost come from RESEARCH_LOG.md (the download log is not kept); the new files are counted here
nfs = len(glob.glob(f"{PIT}/fundshort-*.pkl")); assert nfs == 291
S("djAsked", "526"); S("djGot", "517"); S("djAbsent", "7"); S("djLost", "2"); assert 517 + 7 + 2 == 526
S("djNewFiles", str(nfs)); S("djThreads", "3"); S("djPause", "0.25")
# comparison long / short on the same universe (long: pit_universe.json and pit_funding.json, D01 and D04)
LG = {g["group"]: g for g in FJ["groups"]}; LB = {g["group"]: g for g in J["groups"]}
S("djLongN", big(FJ["n"])); S("djLongBefore", spctv(FJ["before"]["all"])); S("djLongAfter", spctv(LG["ALL"]["mean_pct"])); S("djLongFund", sgn(LG["ALL"]["mean_pct"] - FJ["before"]["all"], 3))
S("djLongLo", sgn(LG["ALL"]["boot5"])); S("djLongHi", sgn(LG["ALL"]["boot95"])); S("djLongNewAfter", spctv(LG["NEW coins"]["mean_pct"])); S("djLongWin", pctv(100 * LG["ALL"]["win"], 0))
cmp_h = [["Trades (coins)", f"{FJ['n']:,} ({LB['ALL']['coins']})".replace(",", "\\,"), f"{HJ['n']:,} ({HJ['coins']})".replace(",", "\\,")],
         ["Mean before funding (\\%)", sgn(FJ["before"]["all"]), sgn(HG["ALL before funding"]["mean_pct"])],
         ["Funding effect per trade (points)", sgn(LG["ALL"]["mean_pct"] - FJ["before"]["all"], 3), sgn(HJ["fund_mean_pct"], 3)],
         ["Mean after funding (\\%)", sgn(LG["ALL"]["mean_pct"]), sgn(HG["ALL"]["mean_pct"])],
         ["Interval, 5th to 95th percentile", f"[{sgn(LG['ALL']['boot5'])}, {sgn(LG['ALL']['boot95'])}]", f"[{sgn(HG['ALL']['boot5'])}, {sgn(HG['ALL']['boot95'])}]"],
         ["Win rate", pctv(100 * LG["ALL"]["win"], 0), pctv(100 * HG["ALL"]["win"], 0)],
         ["NEW coins, after funding (\\%)", sgn(LG["NEW coins"]["mean_pct"]), sgn(HG["NEW coins"]["mean_pct"])],
         ["Random entries, $p$", "not computed", num(RH["p"], 3)],
         ["Portfolio Sharpe ratio", num(PH["long"]), num(PH["short"])]]
table("sh_cmp", cmp_h)
lab_h = {"ALL": "All trades, after funding", "ALL before funding": "All trades, before funding", "NEW coins": "NEW coins (never used before)", "OLD coins": "OLD coins", "ALIVE": "Coins still listed", "DEAD": "Delisted coins",
         "ALL 2022+": "Entries from 2022-01", "BTC above SMA50d": "BTC above its 50-day average", "BTC below SMA50d": "BTC below its 50-day average"}
rows_h = [[lab_h[k_], str(HG[k_]["n"]), str(HG[k_]["coins"]), sgn(HG[k_]["mean_pct"]), pctv(100 * HG[k_]["win"], 0), sgn(HG[k_]["boot5"]), sgn(HG[k_]["boot95"])] for k_ in lab_h]
f2 = HJ["fee02"]; rows_h.append(["Cost of 0.2 \\% per side, after funding", str(f2["n"]), str(f2["coins"]), sgn(f2["mean_pct"]), pctv(100 * f2["win"], 0), sgn(f2["boot5"]), sgn(f2["boot95"])])
table("sh_sub", rows_h)
# by year: short (file) against long (pit_funding.json, after funding); share of short trades with BTC below its 50-day average (POST HOC, from the trade file)
LY = {int(r["y"]): r for r in FJ["by_year"]}; rows_y = []; HT["yr"] = HT.t_in.dt.year
for r in HJ["by_year"]:
    y_ = int(r["y"]); e_ = HT[HT.yr == y_]; assert len(e_) == r["n"] and abs(100 * e_.retf.mean() - r["mean_pct"]) < 1e-9 and abs(100 * e_.fund.mean() - r["fund"]) < 1e-9
    rows_y.append([str(y_), str(int(r["n"])), sgn(r["before_fund"]), sgn(r["fund"], 3), sgn(r["mean_pct"]), str(int(LY[y_]["n"])), sgn(LY[y_]["after"]), pctv(100 * (e_.btc50 == 0).mean(), 0)])
    yt_ = "ABCDEFG"[y_ - 2020]; S(f"djY{yt_}", spctv(r["mean_pct"])); S(f"djY{yt_}N", str(int(r["n"]))); S(f"djY{yt_}Fund", sgn(r["fund"], 2)); S(f"djY{yt_}Long", spctv(LY[y_]["after"])); S(f"djY{yt_}Below", pctv(100 * (e_.btc50 == 0).mean(), 0))
table("sh_year", rows_y); S("djYearsPos", "2"); assert [int(r["y"]) for r in HJ["by_year"] if r["mean_pct"] > 0] == [2022, 2026]
S("djCumEnd", sgn(100 * HT.retf.sum(), 0)); S("djCumBeforeEnd", sgn(100 * HT.ret.sum(), 0))
# figure: mean per trade by year, short against long (top); cumulative sum of the short trades (bottom)
with plt.rc_context({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#e6e6e1", "grid.linewidth": 0.5, "axes.edgecolor": "#888", "figure.dpi": 150, "legend.frameon": False}):
    fig, ax = plt.subplots(2, 1, figsize=(6.5, 5.2), gridspec_kw={"height_ratios": [1, 1], "hspace": 0.5})
    ys = [int(r["y"]) for r in HJ["by_year"]]; xs = np.arange(len(ys)); w_ = 0.38
    ax[0].bar(xs - w_ / 2, [r["mean_pct"] for r in HJ["by_year"]], w_, color="#e8643a", label="short (mirror rule)"); ax[0].bar(xs + w_ / 2, [LY[y_]["after"] for y_ in ys], w_, color="#2a6fdb", label="long (frozen rule)")
    ax[0].axhline(0, color="#555", lw=0.8); ax[0].set_xticks(xs); ax[0].set_xticklabels([str(y_) for y_ in ys]); ax[0].set_ylabel("mean per trade after funding (%)"); ax[0].legend(loc="upper left", ncol=2)
    ax[0].set_title("Mean net return per trade by year of entry", fontsize=8, loc="left")
    s_ = HT.sort_values("t_in"); ax[1].plot(s_.t_in, 100 * s_.retf.cumsum().values, color="#e8643a", lw=1.5, label="after funding"); ax[1].plot(s_.t_in, 100 * s_.ret.cumsum().values, color="#85857f", lw=1.2, ls="--", label="before funding")
    ax[1].axhline(0, color="#555", lw=0.8); ax[1].set_ylabel("sum of trade returns (points)"); ax[1].set_xlabel("entry date"); ax[1].legend(loc="lower left")
    ax[1].set_title("Cumulative sum of the net returns of the short trades, by entry date", fontsize=8, loc="left")
    fig.savefig(f"{OUT}/figures/fig_d10.pdf", bbox_inches="tight"); plt.close(fig)

# =====================================================================================================================
# D11 power of two other forward measures (idea 09): forward_power2.json (run_forward_power2.py; header = pre-registration, commit 1dc5219; code 3dcb967; result 44b00b9), forward_power.json (raw sd).
# Macro prefix "dk" followed by a capital letter.
KJ = json.load(open(f"{R}/forward_power2.json")); K1, KR, K2 = KJ["M1"], KJ["RAW"], KJ["M2"]
assert KJ["n_trades"] == len(T) == 2502 and abs(KJ["rate_per_month"] - rate_) < 1e-9
rk = KJ["rate_per_month"]; sd_raw = PJ["sd_trade_pts"]
HOR = 24; NH = 750; assert abs(NH / rk - HOR) < 1 and str(NH) in K1["power"]            # 24 months at the measured rate = about 750 trades
S("dkN", big(KJ["n_trades"])); S("dkRate", num(rk, 1)); S("dkHorizon", str(HOR)); S("dkNH", str(NH)); S("dkMonthsNH", num(NH / rk, 1))
S("dkSamples", "1\\,000"); S("dkBootDraws", "500"); S("dkSeed", "20261225"); S("dkLevel", "0.8"); S("dkPzMax", "0.10"); S("dkCut", "2022-01-01")
S("dkSizeLo", "50"); S("dkSizeHi", big(3000)); S("dkSizeStep", "50"); S("dkTLo", "3"); S("dkTHi", "120"); S("dkTStep", "3"); S("dkMonthDays", "30.44")
S("dkMoneAll", num(K1["ref"]["all"], 3)); S("dkMoneLate", num(K1["ref"]["since2022"], 3)); S("dkMoneSd", num(K1["sd"], 2)); S("dkMoneSdLate", num(K1["sd2022"], 2))
S("dkRatioMone", num(K1["ref"]["all"] / K1["sd"], 2)); S("dkRatioRaw", num(KR["ref"]["all"] / sd_raw, 2)); S("dkRawSd", num(sd_raw, 1))
assert abs(KR["ref"]["all"] - J["groups"][0]["mean_pct"]) < 0.01
S("dkRawAll", sgn(KR["ref"]["all"])); S("dkRawLate", sgn(KR["ref"]["since2022"]))
S("dkMoneNAll", big(K1["n80_all"])); S("dkMoneNLate", big(K1["n80_since2022"])); S("dkMoneMoAll", num(K1["months80_all"], 0)); S("dkMoneMoLate", num(K1["months80_since2022"], 0))
S("dkMonePzAll", num(K1["p0_at_n80_all"], 3)); S("dkMonePzLate", num(K1["p0_at_n80_since2022"], 3))
S("dkMonePowH", num(K1["power"][str(NH)]["since2022"], 2)); S("dkMonePowHAll", num(K1["power"][str(NH)]["all"], 2))
S("dkRawNAll", big(KR["n80_all"])); S("dkRawMoAll", num(KR["months80_all"], 0)); S("dkRawPzAll", num(KR["p0_at_n80_all"], 3)); assert KR["n80_since2022"] is None
S("dkRawPowEnd", num(KR["power"]["3000"]["since2022"], 2)); S("dkRawPowEndAll", num(KR["power"]["3000"]["all"], 2)); S("dkRawPowH", num(KR["power"][str(NH)]["since2022"], 2))
S("dkRawMoEnd", num(3000 / rk, 0))
def zr(P_): return [P_[k]["zero"] for k in P_]
S("dkZeroLo", num(min(zr(K1["power"]) + zr(KR["power"]) + zr(K2["power"])), 2)); S("dkZeroHi", num(max(zr(K1["power"]) + zr(KR["power"]) + zr(K2["power"])), 2))
S("dkMoneZeroHi", num(max(zr(K1["power"])), 3)); S("dkMoneZeroLo", num(min(zr(K1["power"])), 3))
S("dkMtwoShAll", num(K2["ref_sharpe_daily"]["all"])); S("dkMtwoShLate", num(K2["ref_sharpe_daily"]["since2022"])); S("dkMtwoShFourAll", num(K2["sharpe_4h"])); S("dkMtwoShFourLate", num(K2["sharpe_4h_2022"]))
S("dkMtwoDays", big(K2["days"])); S("dkMtwoTAll", str(K2["n80_all"])); S("dkMtwoPzAll", num(K2["p0_at_n80_all"], 3)); assert K2["n80_since2022"] is None
S("dkMtwoPowEnd", num(K2["power"]["120"]["since2022"], 2)); S("dkMtwoPowEndAll", num(K2["power"]["120"]["all"], 2)); S("dkMtwoPowH", num(K2["power"][str(HOR)]["since2022"], 2)); S("dkMtwoPowHAll", num(K2["power"][str(HOR)]["all"], 2))
S("dkMtwoShHdr", "0.38"); S("dkMtwoNormal", big(round(((norm.ppf(0.95) + norm.ppf(0.80)) / 0.38) ** 2, 0)))     # header estimate with the rounded 4h Sharpe 0.38, years
assert (K1["Q2_usable"], KR["Q2_usable"], K2["Q2_usable"], K1["Q3_qualifies"], KR["Q3_qualifies"], K2["Q3_qualifies"]) == (True, False, False, False, False, False)
assert all(PCT is not None for PCT in [K1["n80_all"]]) and KJ["Q3_decision"].startswith("none qualifies")
# tables: power by size (M1 and RAW, one row per size) and by months (M2)
SIZES = [100, 250, 500, 750, 1000, 1500, 2000, 2500, 3000]
rows_k = []
for n_ in SIZES:
    a_, r_ = K1["power"][str(n_)], KR["power"][str(n_)]
    rows_k.append([str(n_), num(n_ / rk, 0), num(a_["zero"], 3), num(a_["all"], 3), num(a_["since2022"], 3), num(r_["zero"], 3), num(r_["all"], 3), num(r_["since2022"], 3)])
table("pz_trade", rows_k)
rows_m2 = []
for t_ in [6, 12, 24, 36, 48, 60, 72, 96, 120]:
    a_ = K2["power"][str(t_)]; rows_m2.append([str(t_), num(a_["zero"], 3), num(a_["all"], 3), num(a_["since2022"], 3)])
table("pz_m2", rows_m2)
def nz(v, f): return "none within the grid" if v is None else f(v)
rows_n80 = [["M1 scaled return", sgn(K1["ref"]["all"], 3), big(K1["n80_all"]) + " trades", num(K1["months80_all"], 0), num(K1["p0_at_n80_all"], 3), sgn(K1["ref"]["since2022"], 3), big(K1["n80_since2022"]) + " trades", num(K1["months80_since2022"], 0), num(K1["p0_at_n80_since2022"], 3)],
            ["Raw trade return (points)", sgn(KR["ref"]["all"]), big(KR["n80_all"]) + " trades", num(KR["months80_all"], 0), num(KR["p0_at_n80_all"], 3), sgn(KR["ref"]["since2022"]), "none up to " + big(3000), "none", "none"],
            ["M2 daily portfolio (Sharpe)", num(K2["ref_sharpe_daily"]["all"]), str(K2["n80_all"]) + " months", str(K2["months80_all"].__int__()), num(K2["p0_at_n80_all"], 3), num(K2["ref_sharpe_daily"]["since2022"]), "none up to 120 months", "none", "none"]]
table("pz_n80", rows_n80)
# figure: power against months at the 2022+ effect, with the level and the 24-month horizon
with plt.rc_context({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#e6e6e1", "grid.linewidth": 0.5, "axes.edgecolor": "#888", "figure.dpi": 150, "legend.frameon": False}):
    fig, ax = plt.subplots(figsize=(6.5, 3.9))
    nsx = sorted(int(k) for k in K1["power"]); tsx = sorted(int(k) for k in K2["power"])
    ax.plot([n_ / rk for n_ in nsx], [K1["power"][str(n_)]["since2022"] for n_ in nsx], color="#2a6fdb", lw=1.6, label="M1 scaled trade return")
    ax.plot([n_ / rk for n_ in nsx], [KR["power"][str(n_)]["since2022"] for n_ in nsx], color="#85857f", lw=1.6, label="raw trade return")
    ax.plot(tsx, [K2["power"][str(t_)]["since2022"] for t_ in tsx], color="#e8643a", lw=1.6, label="M2 daily portfolio")
    ax.axhline(0.8, color="#555", lw=0.8, ls="--"); ax.text(119, 0.815, "0.8", fontsize=7, color="#555", ha="right")
    ax.axvline(HOR, color="#555", lw=0.8, ls=":"); ax.text(HOR + 1.2, 0.02, f"{HOR} months", fontsize=7, color="#555")
    ax.set_xlim(0, 120); ax.set_ylim(0, 1.0); ax.set_xlabel("months of forward data"); ax.set_ylabel("probability of ACCEPT at the 2022+ effect"); ax.legend(loc="upper left", bbox_to_anchor=(0.0, 0.92))
    fig.savefig(f"{OUT}/figures/fig_d11.pdf", bbox_inches="tight"); plt.close(fig)

# =====================================================================================================================
# D12 frozen sizing rules on coins never used (idea 10): size_pit.json, size_pit_trades.csv, size_pit_years.csv, size_pit_curves.csv (run_size_pit.py; header = pre-registration, commit 86cb2f4; code 4357e72; result bbac3e0; curves_size_pit.py).
# Macro prefix "dl" followed by a capital letter. The checks "after the result" are recomputed here from size_pit_trades.csv (not pre-registered).
from scipy.stats import spearmanr
LJ = json.load(open(f"{R}/size_pit.json")); LG = LJ["groups"]; LN, LA, LO = LG["NEW"], LG["ALL"], LG["OLD"]
LT = pd.read_csv(f"{R}/size_pit_trades.csv", parse_dates=["t_in"]); LC = pd.read_csv(f"{R}/size_pit_curves.csv", parse_dates=["time"], index_col="time")
LY = pd.read_csv(f"{R}/size_pit_years.csv")
assert LJ["n_trades"] == len(LT) == len(T) == 2502 and LN["n"] == int(LT.new.sum()) == 1017 and LO["n"] == 1485 and LA["n"] == 2502 and LJ["excluded"]["all"] == 0
assert LJ["verdict"] == {"R1_rule1": "confirmed", "R2_rule2": "inconclusive", "vol_factor": "not shown"}
LNw = LT[LT.new].reset_index(drop=True)
def gpt(w_, r_): return float(((w_ - w_.mean()) * r_).sum() / len(r_) * 100)                  # points per trade
assert abs(gpt(LNw.w1, LNw.ret) - LN["g_w1"]) < 1e-9 and abs(gpt(LNw.w2, LNw.ret) - LN["g_w2"]) < 1e-9
LSEED = LJ["seed"]; LDRAW = 2000
S("dlN", big(LA["n"])); S("dlNNew", big(LN["n"])); S("dlNOld", big(LO["n"])); S("dlSeed", str(LSEED)); S("dlDraws", big(LDRAW)); S("dlExcl", str(LJ["excluded"]["all"]))
S("dlNCoinsNew", "254"); S("dlTrain", big(1657)); S("dlFeat", "11"); S("dlCut", "2022-01-01"); S("dlFitDate", "2026-12-23")
S("dlCorrData", num(LJ["data_check"]["corr"], 6)); S("dlDataN", big(LJ["data_check"]["n"]))
S("dlSdPre", "0.15"); S("dlSdPreHi", "0.25"); S("dlPwLo", "0.37"); S("dlPdLo", "0.37"); S("dlPdHi", "0.70"); S("dlAlpha", "0.05")
for tag_, G_ in (("New", LN), ("All", LA), ("Old", LO)):
    S(f"dlMean{tag_}", spctv(G_["mean_pct"])); S(f"dlGOne{tag_}", sgn(G_["g_w1"])); S(f"dlGTwo{tag_}", sgn(G_["g_w2"]))
    S(f"dlLoOne{tag_}", sgn(G_["boot5_w1"])); S(f"dlHiOne{tag_}", sgn(G_["boot95_w1"])); S(f"dlLoTwo{tag_}", sgn(G_["boot5_w2"])); S(f"dlHiTwo{tag_}", sgn(G_["boot95_w2"]))
    S(f"dlPOne{tag_}", num(G_["p_shuffle_w1"], 3)); S(f"dlPTwo{tag_}", num(G_["p_shuffle_w2"], 3))
    S(f"dlWkOne{tag_}", sgn(G_["g_within_week_w1"])); S(f"dlWkTwo{tag_}", sgn(G_["g_within_week_w2"]))
S("dlSdWNew", num(LN["sd_w1"], 3)); S("dlSdWTwoNew", num(LN["sd_w2"], 3)); S("dlMeanWOne", num(LN["mean_w1"], 2)); S("dlMeanWTwo", num(LN["mean_w2"], 2))
S("dlCorrNew", num(LN["corr_p_ret"], 3)); S("dlDiff", sgn(LN["g_diff"])); S("dlDiffLo", sgn(LN["boot5_diff"]))
LP = LJ["portfolio"]
for k_, nm_ in (("ALL_eq", "AllEq"), ("ALL_w1", "AllOne"), ("ALL_w2", "AllTwo"), ("NEW_eq", "NewEq"), ("NEW_w1", "NewOne"), ("NEW_w2", "NewTwo")):
    S(f"dlSh{nm_}", num(LP[k_]["sharpe"])); S(f"dlShL{nm_}", num(LP[k_]["sharpe22"]))
# checks made after the result: recomputed from the trade file
lo_, hi_ = LNw.ret.quantile([.01, .99]); rw_ = LNw.ret.clip(lo_, hi_)
S("dlWinOne", sgn(gpt(LNw.w1, rw_))); S("dlWinTwo", sgn(gpt(LNw.w2, rw_)))
m25 = LNw[LNw.t_in.dt.year != 2025]; S("dlNoYOne", sgn(gpt(m25.w1, m25.ret))); S("dlNoYTwo", sgn(gpt(m25.w2, m25.ret)))
S("dlSpear", num(float(spearmanr(LNw.p, LNw.ret)[0]), 3))
qi_ = pd.qcut(LNw.p, 5, labels=False); QT = LNw.groupby(qi_).ret.agg(win=lambda x: (x > 0).mean(), mean=lambda x: x.mean() * 100, n="size", p="size")
QT["p"] = LNw.groupby(qi_).p.mean()
contr = (LNw.w1 - LNw.w1.mean()) * LNw.ret / len(LNw) * 100; gs_ = float(contr.sum()); assert abs(gs_ - LN["g_w1"]) < 1e-9
by_coin = contr.groupby(LNw.asset).sum().nlargest(5)
S("dlTopCoinShare", f"{100 * by_coin.sum() / gs_:.0f}\\,\\%"); S("dlTopCoins", ", ".join(c_.replace("USDT", "") for c_ in by_coin.index))
S("dlNoTen", sgn(gs_ - float(contr.nlargest(10).sum())))
S("dlWinLo", num(QT["win"].iloc[0])); S("dlWinHi", num(QT["win"].iloc[-1]))
S("dlNewMeanP", sgn(LNw.p.mean(), 2).replace(PLUS, ""))
rows_lg = []
for nm_, G_ in (("NEW (main)", LN), ("ALL", LA), ("OLD", LO)):
    rows_lg.append([nm_, big(G_["n"]), spctv(G_["mean_pct"]), sgn(G_["g_w1"]), f"{sgn(G_['boot5_w1'])} / {sgn(G_['boot95_w1'])}", num(G_["p_shuffle_w1"], 3), sgn(G_["g_within_week_w1"]),
                    sgn(G_["g_w2"]), f"{sgn(G_['boot5_w2'])} / {sgn(G_['boot95_w2'])}", num(G_["p_shuffle_w2"], 3), sgn(G_["g_within_week_w2"])])
table("sp_groups", rows_lg)
rows_ly = []
for y_ in range(2020, 2027):
    a_ = LY[(LY.group == "NEW") & (LY.year == y_)].iloc[0]; b_ = LY[(LY.group == "ALL") & (LY.year == y_)].iloc[0]
    rows_ly.append([str(y_), big(a_.n), spctv(a_.mean_pct), sgn(a_.g_w1), sgn(a_.g_w2), big(b_.n), sgn(b_.g_w1), sgn(b_.g_w2)])
table("sp_years", rows_ly)
table("sp_port", [[nm_, num(LP[f"ALL_{k_}"]["sharpe"]), num(LP[f"ALL_{k_}"]["sharpe22"]), num(LP[f"NEW_{k_}"]["sharpe"]), num(LP[f"NEW_{k_}"]["sharpe22"])] for nm_, k_ in (("Equal weight", "eq"), ("Rule 1", "w1"), ("Rule 2", "w2"))])
table("sp_quint", [[str(i_ + 1), big(QT["n"].iloc[i_]), num(QT["p"].iloc[i_], 3), num(QT["win"].iloc[i_]), spctv(QT["mean"].iloc[i_])] for i_ in range(5)])
# figure: cumulative growth of 1 (log), each weighted series divided by its mean weight in the group, so the mean exposure is the same
LMW = {"ALL": (LT.w1.mean(), LT.w2.mean()), "NEW": (LNw.w1.mean(), LNw.w2.mean())}
LCOL = {"eq": "#85857f", "w1": "#2a6fdb", "w2": "#e8643a"}; LLAB = {"eq": "equal weight", "w1": "rule 1", "w2": "rule 2"}
with plt.rc_context({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#e6e6e1", "grid.linewidth": 0.5, "axes.edgecolor": "#888", "figure.dpi": 150, "legend.frameon": False}):
    fig = plt.figure(figsize=(7.2, 7.0)); gs = fig.add_gridspec(2, 2, height_ratios=[1.35, 1], hspace=0.38, wspace=0.28)
    axs = [fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1])]
    for ax_, grp_, ttl_ in zip(axs, ["ALL", "NEW"], ["All coins (2 502 trades)", "New coins only (1 017 trades)"]):
        ends = []
        for k_, wm_ in (("eq", 1.0), ("w1", LMW[grp_][0]), ("w2", LMW[grp_][1])):
            r_ = LC[f"{grp_}_{k_}"] / wm_; eq_ = (1 + r_).cumprod(); sh_ = LP[f"{grp_}_{k_}"]["sharpe"]
            ax_.plot(eq_.index, eq_.values, color=LCOL[k_], lw=1.5, label=f"{LLAB[k_]} (Sharpe {sh_:.2f})"); ends.append([k_, float(eq_.iloc[-1])])
        ax_.set_yscale("log"); ax_.yaxis.set_major_formatter(plt.matplotlib.ticker.FuncFormatter(lambda v_, _: f"{v_:g}")); ax_.yaxis.set_minor_formatter(plt.matplotlib.ticker.FuncFormatter(lambda v_, _: f"{v_:.3g}")); ax_.tick_params(axis="y", which="minor", labelsize=6.5); ax_.axvline(pd.Timestamp("2022-01-01"), color="#555", lw=0.8, ls=":"); ax_.text(pd.Timestamp("2022-02-01"), ax_.get_ylim()[0] * 1.05, "2022-01", fontsize=6.5, color="#555", va="bottom")
        ax_.set_xlim(LC.index[0], LC.index[-1] + (LC.index[-1] - LC.index[0]) * 0.17)
        lo_y, hi_y = ax_.get_ylim(); ends.sort(key=lambda e: e[1]); pos = []
        for _, v_ in ends: pos.append(v_ if not pos else max(v_, pos[-1] * (hi_y / lo_y) ** 0.075))
        for (k_, v_), p_ in zip(ends, pos): ax_.text(LC.index[-1] + pd.Timedelta(days=40), p_, f"{v_:.2f}", color=LCOL[k_], fontsize=7, va="center")
        ax_.set_title(ttl_, fontsize=8, loc="left"); ax_.legend(loc="upper left", fontsize=6.8); ax_.set_ylabel("growth of 1 (log scale)")
        ax_.set_xticks([pd.Timestamp(f"{y_}-01-01") for y_ in range(2021, 2027)]); ax_.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter("%Y"))
    ax = fig.add_subplot(gs[1, 0]); xs_ = np.arange(5)
    ax.bar(xs_, QT["win"].values, color="#2a6fdb", width=0.65); ax.axhline((LNw.ret > 0).mean(), color="#555", lw=0.8, ls="--"); ax.text(-0.45, (LNw.ret > 0).mean() + 0.008, "all trades", fontsize=6.5, color="#555", ha="left")
    for x_, v_ in zip(xs_, QT["win"].values): ax.text(x_, v_ + 0.008, f"{v_:.2f}", ha="center", fontsize=7)
    ax.set_xticks(xs_); ax.set_xticklabels(["1 (low p)", "2", "3", "4", "5 (high p)"]); ax.set_ylim(0.25, 0.58); ax.set_xlabel("fifth of the frozen probability p"); ax.set_ylabel("win rate, new coins")
    ax.set_title("Win rate by fifth of p (computed after the result)", fontsize=8, loc="left")
    ax = fig.add_subplot(gs[1, 1]); ys_ = list(range(2020, 2027)); xs_ = np.arange(len(ys_)); wd_ = 0.38; yy_ = LY[LY.group == "NEW"].set_index("year")
    ax.axhline(0, color="#555", lw=0.8); ax.bar(xs_ - wd_ / 2, [yy_.g_w1[y_] for y_ in ys_], wd_, color=LCOL["w1"], label="rule 1"); ax.bar(xs_ + wd_ / 2, [yy_.g_w2[y_] for y_ in ys_], wd_, color=LCOL["w2"], label="rule 2")
    ax.set_xticks(xs_); ax.set_xticklabels([str(y_) for y_ in ys_]); ax.set_ylabel("gain g, points per trade"); ax.legend(loc="upper left", fontsize=6.8); ax.set_title("Gain by year, new coins", fontsize=8, loc="left")
    fig.savefig(f"{OUT}/figures/fig_d12.pdf", bbox_inches="tight"); plt.close(fig)

# =====================================================================================================================
# D13 frozen sizing rule 1 on the 2017-2019 trades of other venues (idea 11): size_old.json, size_old_trades.csv, size_old_curves.csv (run_size_old.py; header = pre-registration, commit f940600; code ff048cb; result 798b0e5).
# Macro prefix "dm" followed by a capital letter. Nothing is recomputed except the Spearman correlation of idea 10 on the new coins (reference in the figure) and the check of the final growth.
MJ = json.load(open(f"{R}/size_old.json")); MG = MJ["groups"]
MT = pd.read_csv(f"{R}/size_old_trades.csv", parse_dates=["t_in"]); MC = pd.read_csv(f"{R}/size_old_curves.csv", parse_dates=["time"], index_col="time")
assert MJ["n"] == {"A": 373, "B": 197} and len(MT[MT.set == "A"]) == MG["A"]["n"] == 373 and len(MT[MT.set == "B"]) == MG["B"]["n"] == 197 and MJ["excluded"]["A"]["n"] == 0 and MJ["excluded"]["B"]["n"] == 0
assert MJ["verdict"] == {"C1_rank": "rejected", "C2_gain": "rejected"}
MA = MT[MT.set == "A"].reset_index(drop=True)
assert abs(spearmanr(MA.p, MA.ret)[0] - MG["A"]["rho"]) < 1e-9 and abs(gpt(MA.w1, MA.ret) - MG["A"]["g_w1"]) < 1e-9
MNEWRHO = float(spearmanr(LNw.p, LNw.ret)[0])      # idea 10, NEW coins (size_pit_trades.csv): reference value for the figure
assert round(MNEWRHO, 3) == 0.124
MP = MJ["portfolio_A"]
for k_ in ("eq", "w1", "w2"):                       # the curves are the portfolio returns of A (weights already divided by their mean)
    assert abs(float((1 + MC[k_]).prod()) - MP[k_]["final"]) < 1e-9
S("dmN", big(MG["A"]["n"])); S("dmNB", big(MG["B"]["n"])); S("dmCoins", str(MG["A"]["coins"])); S("dmCoinsB", str(MG["B"]["coins"]))
S("dmNY", big(MG["A_2017"]["n"])); S("dmNL", big(MG["A_2018_2019"]["n"])); S("dmSeed", str(MJ["seed"])); S("dmDraws", big(2000)); S("dmExcl", str(MJ["excluded"]["A"]["n"] + MJ["excluded"]["B"]["n"]))
S("dmFitDate", "2026-12-23"); S("dmTrain", big(1657)); S("dmFeat", "11"); S("dmCut", "2018-01-01"); S("dmAlpha", "0.05")
S("dmOverlap", "190"); S("dmSdRet", "24.6"); S("dmSePre", "0.052"); S("dmSePreHi", "0.062"); S("dmPwHi", "0.77"); S("dmPwLo", "0.64"); S("dmPwLow", "0.36"); S("dmPwLowHi", "0.46")
S("dmSdPre", "0.17"); S("dmGPre", "0.34"); S("dmGSeLo", "0.22"); S("dmGSeHi", "0.41"); S("dmGPwLo", "0.21"); S("dmGPwHi", "0.46"); S("dmRhoPre", "0.124"); S("dmRhoPreLow", "0.08")
S("dmRhoNew", num(MNEWRHO, 3))
for tag_, G_ in (("A", MG["A"]), ("Y", MG["A_2017"]), ("L", MG["A_2018_2019"]), ("B", MG["B"])):
    S(f"dm{tag_}Mean", spctv(G_["mean_pct"])); S(f"dm{tag_}Rho", sgn(G_["rho"], 3)); S(f"dm{tag_}RhoLo", sgn(G_["rho_boot5"], 3)); S(f"dm{tag_}RhoHi", sgn(G_["rho_boot95"], 3)); S(f"dm{tag_}RhoP", num(G_["rho_p_shuffle"], 3))
    S(f"dm{tag_}Auc", num(G_["auc"], 3)); S(f"dm{tag_}Win", num(G_["win"])); S(f"dm{tag_}MeanP", num(G_["mean_p"], 3))
    S(f"dm{tag_}GOne", sgn(G_["g_w1"])); S(f"dm{tag_}LoOne", sgn(G_["boot5_w1"])); S(f"dm{tag_}HiOne", sgn(G_["boot95_w1"])); S(f"dm{tag_}POne", num(G_["p_shuffle_w1"], 3))
    S(f"dm{tag_}GTwo", sgn(G_["g_w2"])); S(f"dm{tag_}LoTwo", sgn(G_["boot5_w2"])); S(f"dm{tag_}HiTwo", sgn(G_["boot95_w2"])); S(f"dm{tag_}PTwo", num(G_["p_shuffle_w2"], 3))
S("dmSdWOne", num(MG["A"]["sd_w1"], 3)); S("dmMeanWOne", num(MG["A"]["mean_w1"], 3)); S("dmMeanWTwo", num(MG["A"]["mean_w2"], 3))
MF = MJ["fifths"]
S("dmWinFirst", num(MF["A"][0]["win"])); S("dmWinLast", num(MF["A"][4]["win"])); S("dmWinMid", num(MF["A"][2]["win"]))
S("dmMeanFirst", spctv(MF["A"][0]["mean_pct"], 1)); S("dmMeanLast", spctv(MF["A"][4]["mean_pct"], 1))
S("dmWinFirstB", num(MF["B"][0]["win"])); S("dmWinLastB", num(MF["B"][4]["win"])); S("dmMeanFirstB", spctv(MF["B"][0]["mean_pct"], 1)); S("dmMeanLastB", spctv(MF["B"][4]["mean_pct"], 1))
for k_, nm_ in (("eq", "Eq"), ("w1", "One"), ("w2", "Two")):
    S(f"dmSh{nm_}", num(MP[k_]["sharpe"])); S(f"dmShL{nm_}", num(MP[k_]["sharpe_2018_2019"])); S(f"dmFin{nm_}", num(MP[k_]["final"]))
rows_og = []
for nm_, G_ in (("A (main)", MG["A"]), ("A 2017", MG["A_2017"]), ("A 2018--2019", MG["A_2018_2019"]), ("B (Binance spot)", MG["B"])):
    rows_og.append([nm_, big(G_["n"]), spctv(G_["mean_pct"]), sgn(G_["rho"], 3), f"{sgn(G_['rho_boot5'], 3)} / {sgn(G_['rho_boot95'], 3)}", num(G_["rho_p_shuffle"], 3), num(G_["auc"], 3),
                    sgn(G_["g_w1"]), f"{sgn(G_['boot5_w1'])} / {sgn(G_['boot95_w1'])}", num(G_["p_shuffle_w1"], 3), sgn(G_["g_w2"]), num(G_["p_shuffle_w2"], 3)])
table("so_groups", rows_og)
table("so_fifths", [[str(a_["fifth"]), big(a_["n"]), num(a_["p"], 3), num(a_["win"]), spctv(a_["mean_pct"]), big(b_["n"]), num(b_["p"], 3), num(b_["win"]), spctv(b_["mean_pct"])] for a_, b_ in zip(MF["A"], MF["B"])])
table("so_port", [[nm_, num(MP[k_]["sharpe"]), num(MP[k_]["sharpe_2018_2019"]), num(MP[k_]["final"])] for nm_, k_ in (("Equal weight", "eq"), ("Rule 1", "w1"), ("Rule 2", "w2"))])
# figure
with plt.rc_context({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#e6e6e1", "grid.linewidth": 0.5, "axes.edgecolor": "#888", "figure.dpi": 150, "legend.frameon": False}):
    fig = plt.figure(figsize=(7.2, 7.4)); gs = fig.add_gridspec(2, 2, height_ratios=[1.5, 1], hspace=0.40, wspace=0.30)
    ax = fig.add_subplot(gs[0, :]); ends = []
    for k_ in ("eq", "w1", "w2"):
        eq_ = (1 + MC[k_]).cumprod()
        ax.plot(eq_.index, eq_.values, color=LCOL[k_], lw=1.5, label=f"{LLAB[k_]} (Sharpe {MP[k_]['sharpe']:.2f}; 2018-2019: {MP[k_]['sharpe_2018_2019']:.2f})"); ends.append([k_, float(eq_.iloc[-1])])
    ax.set_yscale("log"); lo_y, hi_y = ax.get_ylim(); tk_ = [v_ for v_ in (0.8, 1, 1.5, 2, 3, 4, 5) if lo_y * 0.999 <= v_ <= hi_y * 1.001]
    ax.set_yticks(tk_); ax.set_yticklabels([f"{v_:g}" for v_ in tk_]); ax.yaxis.set_minor_formatter(plt.matplotlib.ticker.NullFormatter())
    ax.axvline(pd.Timestamp("2018-01-01"), color="#555", lw=0.8, ls=":"); ax.text(pd.Timestamp("2018-01-15"), lo_y * 1.04, "2018-01", fontsize=6.5, color="#555", va="bottom")
    ax.set_xlim(MC.index[0], MC.index[-1] + (MC.index[-1] - MC.index[0]) * 0.07)
    ends.sort(key=lambda e: e[1]); gap_ = (hi_y / lo_y) ** 0.06; cen_ = np.exp(np.mean(np.log([e[1] for e in ends]))); pos = [cen_ * gap_ ** (i_ - 1) for i_ in range(3)]
    for (k_, v_), p_ in zip(ends, pos): ax.text(MC.index[-1] + pd.Timedelta(days=15), p_, f"{v_:.2f}", color=LCOL[k_], fontsize=7.5, va="center")
    ax.set_title(f"Portfolio of the {MG['A']['n']} trades of A (Bitfinex, Coinbase, Bitstamp, 2017-01 to 2019-08)", fontsize=8, loc="left"); ax.legend(loc="upper left", fontsize=7); ax.set_ylabel("growth of 1 (log scale)")
    ax.set_xticks([pd.Timestamp(f"{y_}-{m_}-01") for y_ in (2017, 2018, 2019) for m_ in ("01", "07")]); ax.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter("%Y-%m"))
    ax = fig.add_subplot(gs[1, 0]); labs_ = ["A", "A 2017", "A 2018-19", "B"]; keys_ = ["A", "A_2017", "A_2018_2019", "B"]; xs_ = np.arange(5)
    rh_ = [MG[k_]["rho"] for k_ in keys_]; lo_ = [MG[k_]["rho"] - MG[k_]["rho_boot5"] for k_ in keys_]; hi_ = [MG[k_]["rho_boot95"] - MG[k_]["rho"] for k_ in keys_]
    ax.axhline(0, color="#555", lw=0.8); ax.errorbar(xs_[:4], rh_, yerr=[lo_, hi_], fmt="o", color="#2a6fdb", capsize=3, ms=4.5, lw=1.3)
    ax.plot([4], [MNEWRHO], "D", color="#85857f", ms=5); ax.text(4, MNEWRHO + 0.02, f"{MNEWRHO:.3f}", ha="center", fontsize=7, color="#555")
    for x_, v_ in zip(xs_[:4], rh_): ax.text(x_ + 0.12, v_, f"{v_:+.2f}".replace("-", "\u2212"), fontsize=7, va="center", ha="left")
    ax.set_xticks(xs_); ax.set_xticklabels(labs_ + ["new coins\n(idea 10)"], fontsize=6.8); ax.set_xlim(-0.5, 4.6); ax.set_ylim(-0.22, 0.20); ax.set_ylabel("Spearman rho of p and return")
    ax.set_title("Ranking: rho and 5th-95th interval", fontsize=8, loc="left")
    ax = fig.add_subplot(gs[1, 1]); xs_ = np.arange(5); wn_ = [f_["win"] for f_ in MF["A"]]
    ax.bar(xs_, wn_, color="#2a6fdb", width=0.65); ax.axhline(MG["A"]["win"], color="#555", lw=0.8, ls="--"); ax.text(2, MG["A"]["win"] + 0.008, f"all {MG['A']['win']:.2f}", fontsize=6.5, color="#555", ha="center")
    for x_, v_ in zip(xs_, wn_): ax.text(x_, 0.31, f"{v_:.2f}", ha="center", fontsize=7.5, color="white", fontweight="bold")
    ax.set_xticks(xs_); ax.set_xticklabels(["1 (low p)", "2", "3", "4", "5 (high p)"]); ax.set_ylim(0.30, 0.64); ax.set_xlabel("fifth of the frozen probability p"); ax.set_ylabel("win rate, set A")
    ax.set_title("Win rate by fifth of p", fontsize=8, loc="left")
    fig.savefig(f"{OUT}/figures/fig_d13.pdf", bbox_inches="tight"); plt.close(fig)

# =====================================================================================================================
# D14 the frozen 8-coin breakout against the HERC+PAMR book of quant_crypto and BTC (descriptive, no test): herc_bo8.json, herc_bo8_curves.csv (curves_herc_bo8.py).
# Macro prefix "dn" followed by a capital letter. Nothing is recomputed except the check that the stored daily returns reproduce the stored totals.
NJ = json.load(open(f"{R}/herc_bo8.json")); NC = pd.read_csv(f"{R}/herc_bo8_curves.csv", index_col=0, parse_dates=True)
NB = [("backtest", "Bt"), ("paper", "Pa"), ("paper_valid", "Pv"), ("paper_after_bo8_freeze", "Fr")]
NS = [("herc", "Herc"), ("bo8", "Bo"), ("btc", "Btc")]
for blk_, bt_ in NB:
    for k_, kt_ in NS:
        s_ = NJ[blk_][k_]
        S(f"dn{bt_}{kt_}Tot", spctv(100 * s_["total"], 1)); S(f"dn{bt_}{kt_}Cagr", spctv(100 * s_["cagr"], 1)); S(f"dn{bt_}{kt_}Sh", num(s_["sharpe"])); S(f"dn{bt_}{kt_}ShL", num(s_["sharpe_log"]))
        S(f"dn{bt_}{kt_}DD", pctv(100 * s_["maxdd"], 0)); S(f"dn{bt_}{kt_}N", str(s_["n"]))
    S(f"dn{bt_}CorrHB", num(NJ[blk_]["corr_herc_bo8"])); S(f"dn{bt_}CorrHBtc", num(NJ[blk_]["corr_herc_btc"]))
    S(f"dn{bt_}From", NJ[blk_]["herc"]["start"]); S(f"dn{bt_}To", NJ[blk_]["herc"]["end"])
S("dnCommit", NJ["quant_crypto_commit"]); S("dnValidFrom", NJ["paper_valid_from"]); S("dnFreezeDay", NJ["bo8_freeze"][:10]); S("dnFreezeTime", NJ["bo8_freeze"][11:16])
# quoted from quant_crypto (not measured here): research/sweep_strategy.py _robust_score, portfolio_management/VERDICTS.md of 2026-07-23
S("dnQcTrial", "trial\\_0097"); S("dnQcHoldFrom", "2025-01-01"); S("dnQcHoldSh", "2.57"); S("dnQcUniDate", "2026-06-09"); S("dnQcVerdDate", "2026-07-23")
S("dnQcEwCagr", pctv(38.8, 1)); S("dnQcEwDD", pctv(-42.7, 1)); S("dnQcCost", pctv(0.1, 1)); S("dnQcEwSh", "1.18"); S("dnQcHDD", pctv(-29.6, 1)); S("dnQcHShL", "1.69")
S("dnNCrypto", "4"); S("dnNStock", "9"); S("dnRebal", "22")
for blk_, bt_ in NB[:2]:                      # check: the stored daily returns reproduce the stored totals
    X_ = NC[NC.block == blk_]
    for k_, _ in NS: assert abs(float((1 + X_[k_]).prod() - 1) - NJ[blk_][k_]["total"]) < 1e-9, (blk_, k_)
rows_n = []
for blk_, bt_ in NB:
    lab_ = {"backtest": "Backtest", "paper": "HERC paper ledger", "paper_valid": "Paper, valid rows", "paper_after_bo8_freeze": "After the bo8 freeze"}[blk_]
    for k_, kt_ in NS:
        s_ = NJ[blk_][k_]
        rows_n.append([lab_ if k_ == "herc" else "", {"herc": "HERC+PAMR", "bo8": "bo8", "btc": "BTC"}[k_], str(s_["n"]),
                       spctv(100 * s_["total"], 1), spctv(100 * s_["cagr"], 1) if blk_ == "backtest" else "--", num(s_["sharpe"]), num(s_["sharpe_log"]), pctv(100 * s_["maxdd"], 1)])
table("hb_blocks", rows_n)
NCOL = {"herc": "#d6336c", "bo8": "#2a6fdb", "btc": "#85857f"}; NLAB = {"herc": "HERC+PAMR book", "bo8": "Breakout, 8 coins (bo8)", "btc": "BTC buy-and-hold"}
with plt.rc_context({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#e6e6e1", "grid.linewidth": 0.5, "axes.edgecolor": "#888", "figure.dpi": 150, "legend.frameon": False}):
    fig = plt.figure(figsize=(7.2, 7.8)); gs = fig.add_gridspec(3, 1, height_ratios=[1.5, 0.7, 1.15], hspace=0.38)
    a1, a2, a3 = (fig.add_subplot(gs[i]) for i in range(3))
    X_ = NC[NC.block == "backtest"]; x0_ = X_.index[0] - pd.offsets.BDay(1)
    for k_, _ in NS:
        s_ = NJ["backtest"][k_]; eq_ = pd.concat([pd.Series([1.0], [x0_]), (1 + X_[k_]).cumprod()])
        a1.plot(eq_.index, eq_, color=NCOL[k_], lw=1.1 if k_ == "btc" else 1.5, ls="--" if k_ == "btc" else "-",
                label=f"{NLAB[k_]}: Sharpe {s_['sharpe']:.2f} (log {s_['sharpe_log']:.2f}), CAGR {100 * s_['cagr']:.1f}%, max DD {100 * s_['maxdd']:.0f}%")
        a2.plot(eq_.index, eq_ / eq_.cummax() - 1, color=NCOL[k_], lw=0.9, ls="--" if k_ == "btc" else "-")
        a1.text(eq_.index[-1] + pd.Timedelta(days=25), eq_.iloc[-1], f"{eq_.iloc[-1]:.2f}", color="#333", fontsize=7, va="center")
    a1.set_yscale("log"); a1.set_ylabel("growth of 1 (log scale)"); a1.set_yticks([0.5, 1, 2, 3, 5]); a1.set_yticklabels(["0.5", "1", "2", "3", "5"]); a1.yaxis.set_minor_formatter(plt.matplotlib.ticker.NullFormatter())
    a1.legend(loc="upper left", fontsize=6.5); a1.tick_params(labelbottom=False)
    a1.set_title("Backtests on the HERC calendar, net of fees, 2021-01-05 to 2026-07-16", fontsize=8, loc="left")
    a2.set_ylabel("fall from the peak"); a2.yaxis.set_major_formatter(plt.matplotlib.ticker.PercentFormatter(1, decimals=0)); a2.set_xlim(a1.get_xlim())
    X_ = NC[NC.block == "paper"]; x0_ = X_.index[0] - pd.Timedelta(days=1)
    for k_, _ in NS:
        s_ = NJ["paper"][k_]; eq_ = pd.concat([pd.Series([1.0], [x0_]), (1 + X_[k_]).cumprod()])
        a3.plot(eq_.index, eq_, color=NCOL[k_], lw=1.1 if k_ == "btc" else 1.5, ls="--" if k_ == "btc" else "-", label=f"{NLAB[k_]}: Sharpe {s_['sharpe']:.2f}, max DD {100 * s_['maxdd']:.0f}%")
        a3.text(eq_.index[-1] + pd.Timedelta(days=3), eq_.iloc[-1], f"{100 * (eq_.iloc[-1] - 1):+.1f}%".replace("-", "\u2212"), color="#333", fontsize=7, va="center")
    for t_, lab_ in ((pd.Timestamp(NJ["paper_valid_from"]), f"valid paper rows from {NJ['paper_valid_from']}"), (pd.Timestamp(NJ["bo8_freeze"]).normalize(), f"bo8 frozen {NJ['bo8_freeze'][:10]}")):
        a3.axvline(t_, color="#555", lw=0.7, ls=":"); a3.text(t_ + pd.Timedelta(days=2), 1.5, lab_, fontsize=6.5, color="#555", va="top")
    a3.set_ylim(0.62, 1.52); a3.axhline(1, color="#555", lw=0.6); a3.set_ylabel("growth of 1"); a3.legend(loc="lower left", fontsize=6.5)
    a3.set_title(f"HERC paper-ledger period, {NJ['paper']['herc']['start']} to {NJ['paper']['herc']['end']}", fontsize=8, loc="left")
    a3.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter("%Y-%m"))
    fig.savefig(f"{OUT}/figures/fig_d14.pdf", bbox_inches="tight"); plt.close(fig)

# D14 EMA view: herc_bo8_ema.json, herc_bo8_ema.csv (ema_herc_bo8.py); descriptive, half-life is a display choice
EJ = json.load(open(f"{R}/herc_bo8_ema.json")); EC = pd.read_csv(f"{R}/herc_bo8_ema.csv", header=[0, 1], index_col=0, parse_dates=True)
S("dnEmaHl", str(EJ["halflife"])); S("dnEmaFrom", EJ["start"]); S("dnEmaTo", EJ["end"]); S("dnEmaJoin", EJ["join_date"]); S("dnEmaN", str(EJ["n"]))
for k_, kt_ in NS:
    if k_ != "btc": S(f"dnEmaAbove{kt_}", pctv(100 * EJ["share_sharpe_above_btc"][k_], 0))
    S(f"dnEmaNeg{kt_}", pctv(100 * EJ["share_sharpe_negative"][k_], 0)); S(f"dnEmaLast{kt_}", sgn(EJ["last_sharpe"][k_])); S(f"dnEmaLastRet{kt_}", spctv(100 * EJ["last_ret"][k_], 0))
    S(f"dnEmaMin{kt_}", sgn(EJ["min_sharpe"][k_])); S(f"dnEmaMax{kt_}", sgn(EJ["max_sharpe"][k_]))
    for y_, v_ in EJ["by_year_mean_sharpe"].items(): S(f"dnEmaY{chr(65 + int(y_) - 2021)}{kt_}", sgn(v_[k_]))   # A=2021 ... F=2026 (letters only)
S("dnEmaHercAboveBo", pctv(100 * EJ["share_herc_above_bo8"], 0))
table("hb_ema_years", [[y_, *[sgn(v_[k_]) for k_, _ in NS]] for y_, v_ in EJ["by_year_mean_sharpe"].items()])
with plt.rc_context({"font.size": 8, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": "#e6e6e1", "grid.linewidth": 0.5, "axes.edgecolor": "#888", "figure.dpi": 150, "legend.frameon": False}):
    fig, (b1, b2) = plt.subplots(2, 1, figsize=(7.2, 5.8), sharex=True, gridspec_kw={"hspace": 0.12})
    for ax_, key_, fmt_, gap_ in ((b1, "ret", lambda v: f"{100 * v:+.0f}%", 28), (b2, "sharpe", lambda v: f"{v:+.2f}", 0.75)):
        ends_ = []
        for k_, _ in NS:
            y_ = EC[key_][k_]; f_ = 100 if key_ == "ret" else 1
            ax_.plot(y_.index, y_ * f_, color=NCOL[k_], lw=1.1 if k_ == "btc" else 1.4, ls="--" if k_ == "btc" else "-", label=NLAB[k_] if key_ == "ret" else None)
            ends_.append([y_.iloc[-1] * f_, k_, fmt_(y_.iloc[-1]).replace("-", "\u2212")])
        ends_.sort(); pos_ = [e_[0] for e_ in ends_]                       # spread the end labels so that they do not overlap
        for i_ in range(1, len(pos_)): pos_[i_] = max(pos_[i_], pos_[i_ - 1] + gap_)
        for (v_, k_, t_), yy_ in zip(ends_, pos_): ax_.text(EC.index[-1] + pd.Timedelta(days=12), yy_, t_, color=NCOL[k_], fontsize=7, va="center")
    for ax_ in (b1, b2):
        ax_.axhline(0, color="#555", lw=0.7)
        ax_.axvline(pd.Timestamp(EJ["join_date"]), color="k", lw=0.8, ls=":"); ax_.axvline(pd.Timestamp(NJ["bo8_freeze"]).normalize(), color="#2a6fdb", lw=0.8, ls=":")
    b1.text(pd.Timestamp(EJ["join_date"]) - pd.Timedelta(days=8), 1, "backtest | paper", fontsize=6.5, ha="right", va="top", transform=b1.get_xaxis_transform())
    b1.text(pd.Timestamp(NJ["bo8_freeze"]).normalize() + pd.Timedelta(days=6), 1, "bo8 frozen", fontsize=6.5, color="#2a6fdb", va="top", transform=b1.get_xaxis_transform())
    b1.set_ylabel("EMA return (% per year)"); b2.set_ylabel("EMA Sharpe ratio"); b1.legend(loc="upper left", fontsize=7)
    b1.set_title(f"Exponential half-life {EJ['halflife']} business days, {EJ['start']} to {EJ['end']}", fontsize=8, loc="left")
    b2.xaxis.set_major_formatter(plt.matplotlib.dates.DateFormatter("%Y")); b2.set_xlim(right=pd.Timestamp(EJ["end"]) + pd.Timedelta(days=75))
    fig.savefig(f"{OUT}/figures/fig_d14b.pdf", bbox_inches="tight"); plt.close(fig)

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
used = set(re.findall(r"\\(dd[A-Za-z]+|de[A-Z][A-Za-z]*|dg[A-Z][A-Za-z]*|dh[A-Z][A-Za-z]*|df[A-Z][A-Za-z]*|di[A-Z][A-Za-z]*|dj[A-Z][A-Za-z]*|dk[A-Z][A-Za-z]*|dl[A-Z][A-Za-z]*|dm[A-Z][A-Za-z]*|dn[A-Z][A-Za-z]*)", txt))
bad = [k for k in mac if not re.fullmatch(r"dd[A-Za-z]+|de[A-Z][A-Za-z]*|dg[A-Z][A-Za-z]*|dh[A-Z][A-Za-z]*|df[A-Z][A-Za-z]*|di[A-Z][A-Za-z]*|dj[A-Z][A-Za-z]*|dk[A-Z][A-Za-z]*|dl[A-Z][A-Za-z]*|dm[A-Z][A-Za-z]*|dn[A-Z][A-Za-z]*", k)]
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
