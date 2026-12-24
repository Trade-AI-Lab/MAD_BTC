"""Numbers script of chapter B ("The breakout rule") of Part II of the 2026-12-24 detailed report.
Reads src/meta_labeling/results/* (csv, json), the price data in data/ (only for the recomputations listed below) and,
for three summaries, the October report tables. Nothing is downloaded and no model is trained.
Writes report/2026-12-24/detail_B_macros.tex (macros with prefix db, letters only) and report/2026-12-24/tables_detail/B_*.tex (rows only).
Only macros that are used in part_B.tex or in the generated tables are written (so none is defined and never used);
macros used but not defined are listed on stdout.

Recomputed here from the data (takes about one minute):
  - B01: robustness of the two best variants (per asset, per year, double fee, week-block bootstrap, weekly DSR, MATIC), forward window of the 12 variants
  - B02: weekly DSR and Sharpe of the dz rule from results/series_*_4h_lb*.csv (the trade-level DSR of the log has no result file)
  - B03: per-coin comparison with buy and hold; B04: years in which buy and hold lost (same code as report/2026-10-25/build_tables.py)
Values that exist only in RESEARCH_LOG.md are marked "from RESEARCH_LOG.md line N" below and are written in the text as such.
Run from the repository root:  .venv/bin/python report/2026-12-24/build_detail_B.py
"""
import json, os, re, sys, glob
import numpy as np, pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.insert(0, f"{ROOT}/src/meta_labeling")
import core
from core import ASSETS, df_of, curve, buyhold, stats, weekly_dsr, FEE, BPY, FREEZE
from run_breakout import breakout_events, random_mean

R = f"{ROOT}/src/meta_labeling/results"
OUT = f"{ROOT}/report/2026-12-24"
TAB = f"{OUT}/tables_detail"
os.makedirs(TAB, exist_ok=True)
CSV = lambda n, **k: pd.read_csv(f"{R}/{n}.csv", **k)
JS = lambda n: json.load(open(f"{R}/{n}.json"))
mac = {}
warn = []
MIN, PLUS = "$-$", "$+$"


def num(x, d=2): return f"{x:.{d}f}".replace("-", MIN)
def sgn(x, d=2): return (PLUS if x >= 0 else MIN) + f"{abs(x):.{d}f}"
def pct(x, d=1): return f"{100 * x:.{d}f}".replace("-", MIN) + "\\,\\%"
def spct(x, d=1): return (PLUS if x >= 0 else MIN) + f"{100 * abs(x):.{d}f}\\,\\%"
def pts(x, d=1): return sgn(100 * x, d)
def big(n): return f"{int(round(n)):,}".replace(",", "\\,")
def S(name, val): mac[name] = val
def table(name, rows): open(f"{TAB}/B_{name}.tex", "w").write("".join(" & ".join(map(str, r)) + " \\\\\n" for r in rows))
def yn(b): return "yes" if b else "no"
def CHECK(label, got, want, tol):
    if abs(got - want) > tol: warn.append(f"CHECK {label}: computed {got:.4f}, log/old table {want}")


def cagr(r):
    r = r.dropna(); yrs = (pd.to_datetime(r.index[-1]) - pd.to_datetime(r.index[0])).days / 365.25; eq = (1 + r).cumprod()
    return eq.iloc[-1] ** (1 / yrs) - 1, eq.iloc[-1], r.mean() / r.std() * np.sqrt(BPY), (eq / eq.cummax() - 1).min()


def sharpe4(r): r = pd.Series(r); return r.mean() / r.std() * np.sqrt(BPY)


# =====================================================================================================================
# B01  MAD-free breakout: grid, freeze, robustness
b = CSV("breakout")
fz = b[(b.k == 12) & (b.H == 24) & b.volume].iloc[0]; gr = b[(b.k == 12) & (b.H == 24) & ~b.volume].iloc[0]; sx = b[(b.k == 6) & (b.H == 12) & b.volume].iloc[0]
for pre, x in (("Fro", fz), ("Gre", gr), ("Six", sx)):
    S(f"dbBo{pre}N", big(x.n)); S(f"dbBo{pre}Mean", pct(x.mean_net, 2)); S(f"dbBo{pre}Win", pct(x.win, 0)); S(f"dbBo{pre}Sharpe", num(x.sharpe))
    S(f"dbBo{pre}DD", pct(x.maxdd, 0)); S(f"dbBo{pre}Expo", pct(x.expo, 0)); S(f"dbBo{pre}HalfA", num(x.sharpe_1st_half)); S(f"dbBo{pre}HalfB", num(x.sharpe_2nd_half))
    S(f"dbBo{pre}Wdsr", num(x.wdsr, 3))
assert (b.mean_net > 0).all()
S("dbBoMeanLo", pct(b.mean_net.min(), 1)); S("dbBoMeanHi", pct(b.mean_net.max(), 1)); S("dbBoPMax", num(b.p_random.max(), 3))
S("dbBoWdsrLo", num(b.wdsr.min(), 2)); S("dbBoGridWdsrHigh", str(int((b.wdsr >= 0.95).sum())))
eqw = pd.concat([buyhold(a) for a in ASSETS], axis=1).mean(axis=1); st_bh = stats(eqw)
S("dbBoBhSharpe", num(st_bh["sharpe"])); S("dbBoBhDD", pct(st_bh["maxdd"], 0))

J = JS("frozen_breakout"); bl = J["baselines"]
S("dbFzDevN", big(bl["dev_before_2026-02-28"]["n"])); S("dbFzDevMean", pct(bl["dev_before_2026-02-28"]["mean_net"], 2)); S("dbFzDevWin", pct(bl["dev_before_2026-02-28"]["win"], 0))
S("dbFzDevAssets", str(bl["dev_before_2026-02-28"]["assets_pos"])); S("dbFzDevBoot", pct(bl["dev_before_2026-02-28"]["boot5"], 1)); S("dbFzDevP", num(bl["dev_before_2026-02-28"]["p_random"], 2))
s_ = bl["seen_2026-02-28_to_freeze"]
S("dbFzSeenN", big(s_["n"])); S("dbFzSeenMean", pct(s_["mean_net"], 2)); S("dbFzSeenWin", pct(s_["win"], 0)); S("dbFzSeenAssets", str(s_["assets_pos"]))
S("dbFzSeenBoot", pct(s_["boot5"], 1)); S("dbFzSeenP", num(s_["p_random"], 2))
S("dbFzMin", str(J["preregistered_verdict"]["min_forward_trades"])); S("dbFzCommit", J["git_commit"]); S("dbFzStamp", "25 October 2026, 20:00")
S("dbFzCodeBo", J["code_sha_at_freeze"]["run_breakout.py"][:8])
H = CSV("frozen_breakout_history")
S("dbFzHistRows", str(len(H))); S("dbFzHistFirst", str(H["asof"].iloc[0])); S("dbFzHistLast", str(H["asof"].iloc[-1])); S("dbFzHistN", str(int(H["n"].iloc[-1])))
assert (H["n"] == 0).all()

# --- recomputation of the checks of run_breakout_checks.py for the two best variants (data to 14 December; the grid file dates from 25 October)
rng = np.random.default_rng(1)
dates = lambda a, ev: df_of(a)["open_date"].values[ev["i_in"].values]
chk = {}
for key, (k, H_, vol) in {"Fro": (12, 24, True), "Six": (6, 12, True)}.items():
    ev = {a: breakout_events(a, k, H_, vol) for a in ASSETS}
    allr = pd.concat([e.assign(asset=a[:-4], year=pd.to_datetime(dates(a, e)).year, date=pd.to_datetime(dates(a, e))) for a, e in ev.items()])
    port = pd.concat([curve(a, e).ret for a, e in ev.items()], axis=1).mean(axis=1)
    wk = allr.assign(wk=allr.date.dt.to_period("W")).groupby("wk").ret.agg(["sum", "count"]); idx = np.arange(len(wk))
    bs = [wk["sum"].values[s].sum() / wk["count"].values[s].sum() for s in (rng.choice(idx, len(idx)) for _ in range(2000))]
    fee2 = (((1 + allr.ret) / (1 - FEE) ** 2) * (1 - 2 * FEE) ** 2 - 1).mean()
    perasset = allr.groupby("asset").ret.agg(["size", "mean", lambda x: (x > 0).mean()]); perasset.columns = ["n", "mean", "win"]
    peryear = allr.groupby("year").ret.agg(["size", "mean"])
    late = int((allr.date >= pd.Timestamp("2026-10-25 20:00")).sum())
    chk[key] = dict(ev=ev, allr=allr, n=len(allr), mean=allr.ret.mean(), fee2=fee2, boot=np.percentile(bs, [5, 50, 95]), perasset=perasset, peryear=peryear,
                    dsr=[weekly_dsr(port, n) for n in (12, 100, 300)], late=late, sharpe=sharpe4(port), maxdd=stats(port)["maxdd"])
    c = chk[key]
    S(f"dbCk{key}N", big(c["n"])); S(f"dbCk{key}Mean", pct(c["mean"], 2)); S(f"dbCk{key}FeeTwo", pct(c["fee2"], 2))
    S(f"dbCk{key}BootLo", pct(c["boot"][0], 1)); S(f"dbCk{key}BootMid", pct(c["boot"][1], 1)); S(f"dbCk{key}BootHi", pct(c["boot"][2], 1))
    S(f"dbCk{key}DsrTwelve", num(c["dsr"][0], 3)); S(f"dbCk{key}DsrHundred", num(c["dsr"][1], 3)); S(f"dbCk{key}DsrThree", num(c["dsr"][2], 2))
    S(f"dbCk{key}Late", str(c["late"])); S(f"dbCk{key}AssetsPos", str(int((perasset["mean"] > 0).sum())))
    S(f"dbCk{key}YearsPos", str(int((peryear["mean"] > 0).sum()))); S(f"dbCk{key}YearsAll", str(len(peryear)))
    weak = [str(y) for y, r in peryear.iterrows() if r["mean"] <= 0]
    S(f"dbCk{key}WeakYears", ", ".join(weak) if weak else "none")
CHECK("B01 frozen n", chk["Fro"]["n"], int(fz.n), 0.5)
CHECK("B01 frozen fee2", chk["Fro"]["fee2"], 0.0257, 0.003)
CHECK("B01 frozen dsr100", chk["Fro"]["dsr"][1], 0.956, 0.01)
# estimated forward expectation of the frozen rule at its historic rate (Poisson, clustering ignored)
_d = chk["Fro"]["allr"].date; _yrs = (pd.Timestamp("2026-10-25 20:00") - _d.min()).days / 365.25; _rate = chk["Fro"]["n"] / _yrs
_days = (pd.Timestamp("2026-12-14") - pd.Timestamp("2026-10-25 20:00")).days
S("dbFzPerYear", str(int(round(_rate)))); S("dbFzDaysSince", str(_days)); S("dbFzExpectedSince", str(int(round(_rate * _days / 365.25))))
S("dbFzPZero", (lambda v: num(v, 3) if v >= 0.001 else "$<$0.001")(float(np.exp(-_rate * _days / 365.25)))); S("dbFzWaitMonths", str(int(round(100 / _rate * 12))))
# MATIC: renamed coin, not among the 8
mat = {}
for key, (k, H_, vol) in {"Fro": (12, 24, True), "Six": (6, 12, True)}.items():
    if os.path.exists(f"{ROOT}/data/binance-MATICUSDT-4h.pkl"):
        core._dfs.pop("MATICUSDT", None)
        e = breakout_events("MATICUSDT", k, H_, vol)
        mat[key] = (len(e), e.ret.mean(), (random_mean("MATICUSDT", len(e), H_) >= e.ret.mean()).mean())
        S(f"dbMat{key}N", big(mat[key][0])); S(f"dbMat{key}Mean", pct(mat[key][1], 1)); S(f"dbMat{key}P", num(mat[key][2], 2))
    else:
        warn.append("MATIC data missing: dbMat* not written")

table("bo_assets", [[a, big(chk["Fro"]["perasset"].loc[a, "n"]), pct(chk["Fro"]["perasset"].loc[a, "mean"], 1), pct(chk["Fro"]["perasset"].loc[a, "win"], 0),
                     big(chk["Six"]["perasset"].loc[a, "n"]), pct(chk["Six"]["perasset"].loc[a, "mean"], 1)] for a in [x[:-4] for x in ASSETS]])
yrs = sorted(set(chk["Fro"]["peryear"].index) | set(chk["Six"]["peryear"].index))
f_ = lambda key, y, col, fm: fm(chk[key]["peryear"].loc[y, col]) if y in chk[key]["peryear"].index else "--"
table("bo_years", [[y, f_("Fro", y, "size", big), f_("Fro", y, "mean", lambda v: pct(v, 1)), f_("Six", y, "size", big), f_("Six", y, "mean", lambda v: pct(v, 1))] for y in yrs])
cF, cS = chk["Fro"], chk["Six"]
rows = [["Mean net per trade, 0.1\\,\\% per side", pct(cF["mean"], 2), pct(cS["mean"], 2)],
        ["Mean net per trade, 0.2\\,\\% per side", pct(cF["fee2"], 2), pct(cS["fee2"], 2)],
        ["Week-block bootstrap of the mean: 5th / 50th / 95th percentile", " / ".join(pct(v, 1) for v in cF["boot"]), " / ".join(pct(v, 1) for v in cS["boot"])],
        ["Weekly deflated Sharpe, 12 / 100 / 300 trials", " / ".join(num(v, 2) for v in cF["dsr"]), " / ".join(num(v, 2) for v in cS["dsr"])]]
if mat: rows.append(["MATIC (renamed coin, not among the 8): trades, mean net, random-entry $p$", f"{mat['Fro'][0]}, {pct(mat['Fro'][1], 1)}, {num(mat['Fro'][2], 2)}", f"{mat['Six'][0]}, {pct(mat['Six'][1], 1)}, {num(mat['Six'][2], 2)}"])
table("bo_checks", rows)

# forward window (entries on or after 28 February 2026) for the 12 variants: this window was looked at while the rule was chosen
fw_rows = []; fw = {}
for r_ in b.itertuples():
    ev = {a: breakout_events(a, int(r_.k), int(r_.H), bool(r_.volume)) for a in ASSETS}
    sel = {a: e[dates(a, e) >= FREEZE.to_datetime64()] for a, e in ev.items()}
    rr = pd.concat([e.ret for e in sel.values()])
    npos = sum(e.ret.mean() > 0 for e in sel.values() if len(e))
    fw[(int(r_.k), int(r_.H), bool(r_.volume))] = (len(rr), rr.mean(), npos)
    fw_rows.append([int(r_.k), int(r_.H), yn(r_.volume), len(rr), pct(rr.mean(), 1), f"{npos}"])
table("bo_forward", fw_rows)
kk = [v for (k, H_, vol), v in fw.items() if k == 12]; k6 = [v for (k, H_, vol), v in fw.items() if k == 6]
S("dbFwTwelveLo", pct(min(v[1] for v in kk), 1)); S("dbFwTwelveHi", pct(max(v[1] for v in kk), 1)); S("dbFwTwelveNLo", str(min(v[0] for v in kk))); S("dbFwTwelveNHi", str(max(v[0] for v in kk)))
S("dbFwSixLo", pct(min(v[1] for v in k6), 1)); S("dbFwSixHi", pct(max(v[1] for v in k6), 1))
S("dbFwFroPos", str(fw[(12, 24, True)][2]))
# values that exist only in the research log (printed by run_breakout_checks.py, no result file)
S("dbLogSixBootLo", "+0.9\\,\\%"); S("dbLogSixBootHi", "+2.0\\,\\%")      # from RESEARCH_LOG.md line 247
S("dbLogFroBootLo", "+1.7\\,\\%"); S("dbLogFroBootHi", "+3.8\\,\\%")      # from RESEARCH_LOG.md line 247
S("dbLogMatSix", "+3.8\\,\\%"); S("dbLogMatFro", "+7.7\\,\\%")           # from RESEARCH_LOG.md line 247
S("dbLogDsrSix", "0.99 / 0.91 / 0.82"); S("dbLogDsrFro", "0.997 / 0.956 / 0.90")   # from RESEARCH_LOG.md line 248
S("dbLogSixFee", "+1.25\\,\\%"); S("dbLogFroFee", "+2.57\\,\\%")         # from RESEARCH_LOG.md line 246

# =====================================================================================================================
# B02  dz rule: trade-level DSR corrected by the cluster-aware weekly DSR; replication on SOL, XRP, LINK
dz_tabs = {}
LBN = {5: "Five", 10: "Ten", 20: "Twenty"}
for tag in ("dev", "frozen"):
    rows = []
    nm = "Dev" if tag == "dev" else "New"
    for lb in (5, 10, 20):
        s = pd.read_csv(f"{R}/series_{tag}_4h_lb{lb}.csv", index_col=0)
        rc = "dz67&vol"; rq = "dz>q67"
        ds = [weekly_dsr(s[rc], n) for n in (36, 100, 300)]; dq = [weekly_dsr(s[rq], n) for n in (36, 100, 300)]
        sh = {c: sharpe4(s[c]) for c in ("buy&hold", "base", "gboost", rq, rc)}; gr_ = {c: (1 + s[c]).prod() for c in ("buy&hold", "base", "gboost", rq, rc)}
        rows.append([lb, num(sh["buy&hold"]), num(sh["base"]), num(sh["gboost"]), num(sh[rq]), num(sh[rc]), num(gr_["buy&hold"]), num(gr_["base"]), num(gr_[rc]),
                     " / ".join(num(d, 2) for d in dq), " / ".join(num(d, 2) for d in ds)])
        dz_tabs[(tag, lb)] = dict(ds=ds, dq=dq, sh=sh, gr=gr_, weeks=len(pd.Series(1, index=pd.to_datetime(s.index)).groupby(pd.to_datetime(s.index).to_period("W")).size()))
        for i, n in enumerate(("ThirtySix", "Hundred", "ThreeHundred")): S(f"dbDz{nm}{LBN[lb]}Dsr{n}", num(ds[i], 2)); S(f"dbDz{nm}{LBN[lb]}DsrQ{n}", num(dq[i], 2))
        S(f"dbDz{nm}{LBN[lb]}Sharpe", num(sh[rc])); S(f"dbDz{nm}{LBN[lb]}SharpeQ", num(sh[rq])); S(f"dbDz{nm}{LBN[lb]}SharpeAll", num(sh["base"])); S(f"dbDz{nm}{LBN[lb]}SharpeBh", num(sh["buy&hold"])); S(f"dbDz{nm}{LBN[lb]}SharpeGb", num(sh["gboost"]))
        S(f"dbDz{nm}{LBN[lb]}GrowAll", num(gr_["base"])); S(f"dbDz{nm}{LBN[lb]}GrowRule", num(gr_[rc])); S(f"dbDz{nm}{LBN[lb]}GrowBh", num(gr_["buy&hold"])); S(f"dbDz{nm}{LBN[lb]}GrowGb", num(gr_["gboost"]))
    table("dz_" + tag, rows)
CHECK("B02 dev lb5 dsr36", dz_tabs[("dev", 5)]["ds"][0], 0.75, 0.011); CHECK("B02 dev lb10 dsr36", dz_tabs[("dev", 10)]["ds"][0], 0.55, 0.011)
CHECK("B02 dev lb20 dsr36 (dz>q67)", dz_tabs[("dev", 20)]["dq"][0], 0.49, 0.011); CHECK("B02 new lb20 dsr36", dz_tabs[("frozen", 20)]["ds"][0], 0.65, 0.011)
CHECK("B02 new lb5 sharpe", dz_tabs[("frozen", 5)]["sh"]["dz67&vol"], -0.07, 0.011)
S("dbDzWeeksLo", str(min(v["weeks"] for k_, v in dz_tabs.items() if k_[0] == "dev"))); S("dbDzWeeksHi", str(max(v["weeks"] for k_, v in dz_tabs.items() if k_[0] == "dev")))
S("dbLogTradeDsr", "0.98")             # from RESEARCH_LOG.md line 19 (trade-level DSR, no result file)
S("dbLogTradeCount", "320")            # from RESEARCH_LOG.md line 49 (about 320 pooled trades)

# =====================================================================================================================
# B03  per coin against buy and hold: dz rule (per_asset.csv) and breakout (recomputed)
pa = CSV("per_asset")
rows = []; beatF = {5: 0, 10: 0}; beatS = {5: 0, 10: 0}; nA = 0
for a in [x[:-4] for x in ASSETS]:
    g = pa[pa.asset == a].set_index("strategy"); bh_ = g.loc["buy&hold"]; nA += 1
    r5, r10 = g.loc["rule lb5"], g.loc["rule lb10"]
    beatF[5] += r5.final > bh_.final; beatF[10] += r10.final > bh_.final; beatS[5] += r5.sharpe > bh_.sharpe; beatS[10] += r10.sharpe > bh_.sharpe
    rows.append([a, num(bh_.final), num(bh_.sharpe), pct(bh_.maxdd, 0), num(r5.final), num(r5.sharpe), pct(r5.maxdd, 0), num(r10.final), num(r10.sharpe), pct(r10.maxdd, 0)])
table("pa_dz", rows)
for lb in (5, 10): S(f"dbPaDzFinal{LBN[lb]}", str(int(beatF[lb]))); S(f"dbPaDzSharpe{LBN[lb]}", str(int(beatS[lb])))
S("dbPaDzAssets", str(nA))
CHECK("B03 final beat lb5 (log 7/8)", beatF[5], 7, 0.5); CHECK("B03 sharpe beat lb5 (log 5/8)", beatS[5], 5, 0.5)
# breakout per coin: same code as report/2026-10-25/build_tables.py
EV = {v: {a: breakout_events(a, 12, 24, v) for a in ASSETS} for v in (False, True)}
cnt = dict(cagrF=0, shF=0, ddF=0, cagrG=0, shG=0, ddG=0, bhNeg=0)
cmp_rows = []
for a in ASSETS:
    bh_ = buyhold(a); c0 = cagr(bh_)
    out = {}
    for nm, vol in (("G", False), ("F", True)):
        cv = curve(a, EV[vol][a]); c1 = cagr(cv.ret); out[nm] = c1
        cnt["cagr" + nm] += c1[0] > c0[0]; cnt["sh" + nm] += c1[2] > c0[2]; cnt["dd" + nm] += c1[3] > c0[3]
    cnt["bhNeg"] += c0[0] < 0
    cmp_rows.append((a[:-4], c0, out["G"], out["F"]))
table("pa_bo", [[n_, pct(c0[0], 1), pct(g[0], 1), pct(f[0], 1), num(c0[2]), num(g[2]), num(f[2]), pct(c0[3], 0), pct(g[3], 0), pct(f[3], 0)] for n_, c0, g, f in cmp_rows])
CHECK("B03 BTC frozen sharpe vs old table 0.81", cmp_rows[0][3][2], 0.81, 0.011)
for nm, key in (("Fro", "F"), ("Gre", "G")):
    S(f"dbPaBo{nm}Cagr", str(cnt["cagr" + key])); S(f"dbPaBo{nm}Sharpe", str(cnt["sh" + key])); S(f"dbPaBo{nm}DD", str(cnt["dd" + key]))
S("dbPaBhNeg", str(cnt["bhNeg"]))
d_ = {a: cm for a, *cm in [(x[0], x[1], x[2], x[3]) for x in cmp_rows]}
S("dbPaBoBestShF", max(((x[3][2], x[0]) for x in cmp_rows))[1]); S("dbPaBoWorstShF", min(((x[3][2] - x[1][2], x[0]) for x in cmp_rows))[1])
S("dbPaBoWorstShFVal", num(min(((x[3][2] - x[1][2], x[0]) for x in cmp_rows))[0]))
S("dbPaBoFroDDHi", pct(max(x[3][3] for x in cmp_rows), 0)); S("dbPaBoFroDDLo", pct(min(x[3][3] for x in cmp_rows), 0))
S("dbPaBoBhDDHi", pct(max(x[1][3] for x in cmp_rows), 0)); S("dbPaBoBhDDLo", pct(min(x[1][3] for x in cmp_rows), 0))
S("dbPaDataEnd", "27 May 2024")        # from RESEARCH_LOG.md line 85 (4h end of BNB, ADA, DOT when per_asset.csv was made)

# =====================================================================================================================
# B04  years in which buy and hold lost (frozen rule); same code as build_tables.py
rows = []
for a in ASSETS:
    r = curve(a, EV[True][a]); bh_ = buyhold(a); y = pd.to_datetime(bh_.index).year
    for yy in sorted(set(y)):
        m = y == yy
        if m.sum() >= 1000: rows.append(dict(asset=a[:-4], year=yy, bh=(1 + bh_[m]).prod() - 1, rule=(1 + r.ret[m]).prod() - 1))
t = pd.DataFrame(rows); lost = t[t.bh < 0]; won = t[t.bh >= 0]
S("dbBlAll", str(len(t))); S("dbBlLost", str(len(lost))); S("dbBlWon", str(len(won)))
S("dbBlLostBh", pct(lost.bh.mean(), 1)); S("dbBlLostRule", pct(lost.rule.mean(), 1)); S("dbBlLostMedian", pct(lost.rule.median(), 1)); S("dbBlLostPos", pct((lost.rule > 0).mean(), 0))
S("dbBlLostBeat", pct((lost.rule > lost.bh).mean(), 0)); S("dbBlWonBh", pct(won.bh.mean(), 0)); S("dbBlWonRule", pct(won.rule.mean(), 0)); S("dbBlWonBeat", pct((won.rule > won.bh).mean(), 0))
S("dbLogBlLostBh", "$-$42.0\\,\\%")      # from RESEARCH_LOG.md line 158 (older run; the table of 25 October and this script give a different value)
CHECK("B04 lost count (log 32)", len(lost), 32, 0.5); CHECK("B04 all count (log 65)", len(t), 65, 0.5)
byy = lost.groupby("year").agg(n=("bh", "size"), bh=("bh", "mean"), rule=("rule", "mean"))
S("dbBlYearsLost", str(len(byy))); S("dbBlWorstYearBh", str(int(byy.bh.idxmin())))
S("dbBlRuleBeatYears", str(int((byy.rule > byy.bh).sum())))
d = []
for a in ASSETS:
    bh_ = buyhold(a); eq = (1 + bh_).cumprod(); under = (eq / eq.cummax() - 1) < -0.4
    r = curve(a, EV[True][a]).ret
    d.append(pd.DataFrame({"bh": bh_[under], "rule": r[under.values]}))
d = pd.concat(d); nb = sum(len(buyhold(a)) for a in ASSETS)
S("dbBlUnderShare", pct(len(d) / nb, 0)); S("dbBlUnderBh", pct(d.bh.mean() * BPY, 1)); S("dbBlUnderRule", pct(d.rule.mean() * BPY, 1))
CHECK("B04 under-peak share (log 0.70)", len(d) / nb, 0.70, 0.03)
# CAGR, Sharpe, drawdown against Bitcoin at the same risk: all from the short-report macros (froCagr, btcCagr, ctlCagr ...), see part_B.tex

# =====================================================================================================================
# B05  walk-forward optimisation of the breakout
w12 = CSV("walkforward_grid12_yearly").set_index("name"); w96 = CSV("walkforward_grid96_yearly").set_index("name")
WK = {"Twelve": w12.loc["walk-forward (selected)"], "Ninety": w96.loc["walk-forward (selected)"], "Frozen": w12.loc["frozen rule fixed (k12 H24 vol)"],
      "Green": w12.loc["green rule fixed (k12 H24 no vol)"], "Mix": w12.loc["equal mix of all variants"], "Bh": w12.loc["buy & hold 8 coins"], "BhScaled": w12.loc["buy & hold x exposure of WF"],
      "MixNinety": w96.loc["equal mix of all variants"], "BhScaledNinety": w96.loc["buy & hold x exposure of WF"]}
for k_, x in WK.items():
    S(f"dbWf{k_}Cagr", pct(x.ann, 1)); S(f"dbWf{k_}Sharpe", num(x.sharpe)); S(f"dbWf{k_}DD", pct(x.maxdd, 0)); S(f"dbWf{k_}Expo", pct(x.expo, 0)); S(f"dbWf{k_}Final", num(x.final, 1))
S("dbWfTwelveDsr", num(WK["Twelve"].dsr_12, 3)); S("dbWfTwelveDsrHundred", num(WK["Twelve"].dsr_100, 2))
S("dbWfNinetyDsr", num(WK["Ninety"].dsr_96, 2)); S("dbWfNinetyDsrHundred", num(WK["Ninety"].dsr_100, 2))
ch12 = CSV("walkforward_grid12_yearly_choices"); ch96 = CSV("walkforward_grid96_yearly_choices")
S("dbWfBlocks", str(len(ch12))); S("dbWfChoiceDistinct", str(ch12.chosen.nunique())); S("dbWfChoiceNinetyDistinct", str(ch96.chosen.nunique()))
S("dbWfChoiceTrainLo", num(ch12.train_sharpe.min(), 1)); S("dbWfChoiceTrainHi", num(ch12.train_sharpe.max(), 1))
S("dbWfChoiceOosLo", num(ch12.oos_sharpe.min(), 1)); S("dbWfChoiceOosHi", num(ch12.oos_sharpe.max(), 1))
S("dbWfOosNeg", str(int((ch12.oos_ret < 0).sum()))); S("dbWfOosNegNinety", str(int((ch96.oos_ret < 0).sum())))
S("dbWfNinetyWorst", pct(ch96.oos_ret.min(), 0)); S("dbWfTwelveWorst", pct(ch12.oos_ret.min(), 0))
yy12 = CSV("walkforward_grid12_yearly_years", index_col=0); yy96 = CSV("walkforward_grid96_yearly_years", index_col=0)
S("dbWfBhWorst", pct(yy12["buy & hold 8 coins"].min(), 0)); S("dbWfBhYearsNeg", str(int((yy12["buy & hold 8 coins"] < 0).sum())))
S("dbWfLastYear", pct(yy12["walk-forward (selected)"].iloc[-1], 0)); S("dbWfLastYearFrozen", pct(yy12["frozen rule fixed (k12 H24 vol)"].iloc[-1], 0))
S("dbWfFirst", "January 2020"); S("dbWfLast", "14 December 2026")
tn = CSV("walkforward_topn").rename(columns={"dsr_trials": "dsr"})   # the column named dsr_trials holds the weekly DSR value
rows = []
for g_ in ("grid12", "grid96"):
    for x in tn[tn.grid == g_].itertuples():
        rows.append([("12 variants" if g_ == "grid12" else "96 variants"), int(x.topN), pct(x.ann, 1), num(x.sharpe), pct(x.maxdd, 0), pct(x.expo, 0), num(x.dsr, 2), pct(x.worst_year, 0), pct(x.y2026, 0)])
table("topn", rows)
t12 = tn[tn.grid == "grid12"].set_index("topN"); t96 = tn[tn.grid == "grid96"].set_index("topN")
S("dbTnTwelveFiveSharpe", num(t12.loc[5].sharpe)); S("dbTnTwelveFiveDD", pct(t12.loc[5].maxdd, 0)); S("dbTnTwelveTwentyDD", pct(t12.loc[20].maxdd, 0))
S("dbTnNinetyOneSharpe", num(t96.loc[1].sharpe)); S("dbTnNinetyFiveSharpe", num(t96.loc[5].sharpe)); S("dbTnNinetyFiveDsr", num(t96.loc[5].dsr, 2)); S("dbTnNinetyOneDsr", num(t96.loc[1].dsr, 2))
S("dbTnNinetyFiveWorst", pct(t96.loc[5].worst_year, 0)); S("dbTnNinetyOneWorst", pct(t96.loc[1].worst_year, 0))
S("dbTnTwelveRange", f"{num(t12.sharpe.min())}--{num(t12.sharpe.max())}")
CHECK("B05 12-grid sharpe", WK["Twelve"].sharpe, 1.38, 0.006); CHECK("B05 96-grid sharpe", WK["Ninety"].sharpe, 1.02, 0.006)

# =====================================================================================================================
# B06  model veto on breakout events
bm = CSV("breakout_meta"); b1 = CSV("breakout_meta_1h")
MD = {"logit": "logistic regression", "gboost": "gradient boosting", "mlp": "neural network (MLP)"}
rows = []
for x in bm.itertuples():
    rows.append([x.primary, MD[x.model], x.n_all, x.n_kept, pct(x.mean_all, 1), pct(x.mean_kept, 1), num(x.sharpe_all), num(x.sharpe_kept), pct(x.dd_all, 0), pct(x.dd_kept, 0), num(x.p_random, 3), num(x.dsr6_kept, 2)])
    k_ = f"dbMeta{x.primary.capitalize()}{x.model.capitalize()}"
    S(k_ + "Kept", str(x.n_kept)); S(k_ + "Mean", pct(x.mean_kept, 1)); S(k_ + "Sharpe", num(x.sharpe_kept)); S(k_ + "P", num(x.p_random, 3)); S(k_ + "Dsr", num(x.dsr6_kept, 2))
for rl in ("green", "frozen"):
    g_ = bm[bm.primary == rl].iloc[0]; c_ = rl.capitalize()
    S(f"dbMeta{c_}N", str(int(g_.n_all))); S(f"dbMeta{c_}Mean", pct(g_.mean_all, 1)); S(f"dbMeta{c_}Sharpe", num(g_.sharpe_all)); S(f"dbMeta{c_}DD", pct(g_.dd_all, 0))
table("meta8", rows)
rows = []
for x in b1.itertuples():
    rows.append([x.rule, MD[x.model], x.n_all, x.n_kept, pct(x.mean_all, 1), pct(x.mean_kept, 1), num(x.sharpe_all), num(x.sharpe_kept), num(x.p_random, 2), num(x.dsr6_kept, 2)])
    k_ = f"dbMetaH{x.rule[0]}{x.model.capitalize()}"
    S(k_ + "Sharpe", num(x.sharpe_kept)); S(k_ + "P", num(x.p_random, 2)); S(k_ + "Mean", pct(x.mean_kept, 1))
    if isinstance(x.seed_sharpes, str):
        S(k_ + "Seeds", x.seed_sharpes.replace("/", ", ").rstrip(", "))
table("meta1h", rows)
for rl in ("A", "B"):
    g_ = b1[b1.rule.str.startswith(rl)].iloc[0]
    S(f"dbMetaH{rl}All", num(g_.sharpe_all)); S(f"dbMetaH{rl}N", str(int(g_.n_all)))
dec = CSV("breakout_meta_decisions")
S("dbMetaDecN", str(len(dec))); S("dbMetaDecKept", str(int(dec.kept.sum()))); S("dbMetaDecMeanKept", pct(dec[dec.kept].ret.mean(), 1)); S("dbMetaDecMeanVeto", pct(dec[~dec.kept].ret.mean(), 1))
S("dbMetaDecMeanAll", pct(dec.ret.mean(), 1))
CHECK("B06 vetoed mean (log 1.6%)", dec[~dec.kept].ret.mean(), 0.016, 0.0006)
# seed sets 5-24: from the October table (written by report/2026-10-25/build_decision_fig.py, which re-trains the network; the numbers are also in RESEARCH_LOG.md line 868)
seeds = [l.split("&") for l in open(f"{ROOT}/report/2026-10-25/tables/ai_seeds.tex").read().replace("\\\\", "").strip().splitlines()]
sh_other = [float(l[4]) for l in seeds[1:4]]; sh_first = float(seeds[0][4]); sh_all = float(seeds[4][4])
S("dbMetaSeedLo", num(min(sh_other))); S("dbMetaSeedHi", num(max(sh_other))); S("dbMetaSeedFirst", num(sh_first)); S("dbMetaSeedAll", num(sh_all))
S("dbMetaSeedOverlapLo", seeds[3][5].strip().replace("\\,\\%", "\\,\\%")); S("dbMetaSeedOverlapHi", seeds[1][5].strip())
S("dbLogRandVetoDD", "$-$12\\,\\%"); S("dbLogRandVetoDDKept", "$-$13\\,\\%")   # from RESEARCH_LOG.md line 868 (random veto with the same kept count; no result file)
S("dbLogWealthKept", "2.81"); S("dbLogWealthVeto", "2.05"); S("dbLogWealthAll", "5.58")  # from RESEARCH_LOG.md line 873 (figure ai_decisions.png)

# =====================================================================================================================
# B07  market-state gates
mg = CSV("market_state_gates"); mw = CSV("market_state_wf")
GN = {"btc200": "BTC above its 200-day average", "btc50": "BTC above its 50-day average", "hivol": "BTC 30-day volatility above its 1-year median",
      "btcdd": "BTC more than 20\\,\\% below its 1-year high", "breadth": "more than half of the coins above their 50-day average", "own200": "coin above its own 200-day average"}
trend = ["btc200", "btc50", "breadth", "own200"]
g_on = mg[(mg.rule == "green") & (mg.side == "on")].set_index("gate"); g_off = mg[(mg.rule == "green") & (mg.side == "off")].set_index("gate")
S("dbMsGateN", str(mg.gate.nunique()))
S("dbMsTrendKeptLo", pct(g_on.loc[trend].mean_kept.min(), 1)); S("dbMsTrendKeptHi", pct(g_on.loc[trend].mean_kept.max(), 1))
S("dbMsTrendVetoLo", pct(g_on.loc[trend].mean_vetoed.min(), 1)); S("dbMsTrendVetoHi", pct(g_on.loc[trend].mean_vetoed.max(), 1))
S("dbMsTrendPMax", num(g_on.loc[trend].p_random.max(), 3)); S("dbMsTrendSharpeLo", num(g_on.loc[trend].sharpe_kept.min())); S("dbMsTrendSharpeHi", num(g_on.loc[trend].sharpe_kept.max()))
S("dbMsTrendDDLo", pct(g_on.loc[trend].dd_kept.max(), 0)); S("dbMsTrendDDHi", pct(g_on.loc[trend].dd_kept.min(), 0))
S("dbMsBtcFiftyKept", pct(g_on.loc["btc50"].mean_kept, 1)); S("dbMsBtcFiftyVeto", pct(g_on.loc["btc50"].mean_vetoed, 1)); S("dbMsBtcFiftyP", num(g_on.loc["btc50"].p_random, 3))
S("dbMsBtcFiftySharpe", num(g_on.loc["btc50"].sharpe_kept)); S("dbMsBtcFiftyDD", pct(g_on.loc["btc50"].dd_kept, 0)); S("dbMsBtcFiftyYears", f"{int(g_on.loc['btc50'].years_better)}"); S("dbMsBtcFiftyYearsAll", f"{int(g_on.loc['btc50'].years)}")
S("dbMsOffKeptLo", pct(g_off.loc[trend].mean_kept.min(), 1)); S("dbMsOffKeptHi", pct(g_off.loc[trend].mean_kept.max(), 1))
S("dbMsHivolP", num(g_on.loc["hivol"].p_random, 2)); S("dbMsHivolKept", pct(g_on.loc["hivol"].mean_kept, 1)); S("dbMsHivolVeto", pct(g_on.loc["hivol"].mean_vetoed, 1))
S("dbMsBtcddKept", pct(g_on.loc["btcdd"].mean_kept, 1)); S("dbMsBtcddVeto", pct(g_on.loc["btcdd"].mean_vetoed, 1)); S("dbMsBtcddP", num(g_on.loc["btcdd"].p_random, 2))
gf = mg[(mg.rule == "frozen") & (mg.side == "on")].set_index("gate")
S("dbMsFroPLo", num(gf.loc[trend].p_random.min(), 3)); S("dbMsFroPHi", num(gf.loc[trend].p_random.max(), 3))
S("dbLogGateCorrLo", "0.28"); S("dbLogGateCorrHi", "0.74")   # from RESEARCH_LOG.md line 883 (no result file)
S("dbLogGateTrialsOne", "24"); S("dbLogGateTrialsTwo", "26")    # from RESEARCH_LOG.md line 881
mwi = mw.set_index(["rule", "variant"])
for rl, c_ in (("green", "Green"), ("frozen", "Frozen")):
    for vv, nn in (("unfiltered", "Plain"), ("WF-selected gate", "Chosen"), ("fixed btc50-on (2021+)", "Fixed")):
        x = mwi.loc[(rl, vv)]
        S(f"dbMsWf{c_}{nn}Sharpe", num(x.sharpe)); S(f"dbMsWf{c_}{nn}N", str(int(x.n))); S(f"dbMsWf{c_}{nn}Dsr", num(x.dsr, 2)); S(f"dbMsWf{c_}{nn}DD", pct(x.dd, 0))
        if not pd.isna(x.p_rand): S(f"dbMsWf{c_}{nn}P", num(x.p_rand, 3))
S("dbMsWfGreenFixedAnn", pct(mwi.loc[("green", "fixed btc50-on (2021+)")].ann, 0)); S("dbMsWfGreenPlainAnn", pct(mwi.loc[("green", "unfiltered")].ann, 0))
mc = CSV("market_state_wf_choices"); mcg = mc[mc.rule == "green"]
S("dbMsChoiceTwentyTwo", str(mcg[mcg.year == 2022].choice.iloc[0])); S("dbMsChoiceTwentyTwoKept", pct(mcg[mcg.year == 2022].mean_kept.iloc[0], 1)); S("dbMsChoiceTwentyTwoAll", pct(mcg[mcg.year == 2022].mean_all.iloc[0], 1))
mcf = mc[mc.rule == "frozen"]; S("dbMsChoiceFroHivol", str(int(mcf.choice.str.startswith("hivol").sum()))); S("dbMsChoiceFroYears", str(len(mcf)))

# =====================================================================================================================
# B08  freeze of the BTC > SMA50 gate
G = JS("frozen_gate"); gb = G["baselines"]; gi, gs = gb["in_sample_2018-11-04_to_freeze"], gb["since_2021"]
for pre, x in (("In", gi), ("Since", gs)):
    S(f"dbGf{pre}All", big(x["n_all"])); S(f"dbGf{pre}Kept", big(x["n_kept"])); S(f"dbGf{pre}Veto", big(x["n_vetoed"])); S(f"dbGf{pre}MeanKept", pct(x["mean_kept"], 2))
    S(f"dbGf{pre}MeanVeto", pct(x["mean_vetoed"], 2)); S(f"dbGf{pre}MeanAll", pct(x["mean_all"], 2)); S(f"dbGf{pre}Boot", pct(x["boot5_kept"], 1)); S(f"dbGf{pre}P", num(x["p_random_kept"], 3))
    S(f"dbGf{pre}Win", pct(x["win_kept"], 0))
S("dbGfMin", str(G["preregistered_verdict"]["min_forward_gated_trades"])); S("dbGfCommit", G["git_commit"]); S("dbGfStamp", "14 December 2026, 16:00"); S("dbGfFrozenAt", G["frozen_at"][:10])
S("dbGfSma", "300")
_yrs_g = (pd.Timestamp("2026-12-14") - pd.Timestamp("2018-11-04")).days / 365.25; _rg = gi["n_kept"] / _yrs_g
S("dbGfPerYear", str(int(round(_rg)))); S("dbGfWaitMonths", str(int(round(G["preregistered_verdict"]["min_forward_gated_trades"] / _rg * 12))))   # estimated: kept trades per year in the baseline
table("gate_freeze", [["Entries 4 Nov 2018 to freeze", big(gi["n_all"]), big(gi["n_kept"]), pct(gi["mean_kept"], 2), pct(gi["mean_vetoed"], 2), pct(gi["boot5_kept"], 1), num(gi["p_random_kept"], 3)],
                      ["Entries 2021 to freeze", big(gs["n_all"]), big(gs["n_kept"]), pct(gs["mean_kept"], 2), pct(gs["mean_vetoed"], 2), pct(gs["boot5_kept"], 1), num(gs["p_random_kept"], 3)]])
table("freeze_bo", [["Development: entries before 28 Feb 2026", big(bl["dev_before_2026-02-28"]["n"]), pct(bl["dev_before_2026-02-28"]["mean_net"], 2), pct(bl["dev_before_2026-02-28"]["win"], 0),
                     f"{bl['dev_before_2026-02-28']['assets_pos']} of 8", pct(bl["dev_before_2026-02-28"]["boot5"], 1), num(bl["dev_before_2026-02-28"]["p_random"], 2)],
                    ["Seen: 28 Feb 2026 to freeze (looked at)", big(s_["n"]), pct(s_["mean_net"], 2), pct(s_["win"], 0), f"{s_['assets_pos']} of 8", pct(s_["boot5"], 1), num(s_["p_random"], 2)],
                    ["Forward: after the freeze", "0", "--", "--", "--", "--", "--"]])

# =====================================================================================================================
# B09  the same study on 50 other coins
ns = CSV("newdata_summary").set_index(["rule", "variant"]); ng = CSV("newdata_gates"); ny = CSV("newdata_years")
for rl, c_ in (("green", "Green"), ("frozen", "Frozen")):
    for vv, nn in (("breakout, no gate", "Plain"), ("fixed btc50-on", "Fixed"), ("fixed btc200-on", "TwoHundred"), ("fixed breadth-on", "Breadth"), ("fixed own200-on", "Own"), ("gate chosen each year from earlier data", "Chosen")):
        x = ns.loc[(rl, vv)]
        S(f"dbNd{c_}{nn}N", big(x.n)); S(f"dbNd{c_}{nn}Mean", pct(x["mean"], 1)); S(f"dbNd{c_}{nn}Sharpe", num(x.sharpe)); S(f"dbNd{c_}{nn}DD", pct(x.dd, 0)); S(f"dbNd{c_}{nn}Cagr", pct(x.ann, 0))
        S(f"dbNd{c_}{nn}Dsr", num(x.dsr, 2))
    gg = ng[(ng.rule == rl) & (ng.side == "on")].set_index("gate")
    S(f"dbNd{c_}FiftyKept", pct(gg.loc["btc50"].mean_kept, 1)); S(f"dbNd{c_}FiftyVeto", pct(gg.loc["btc50"].mean_vetoed, 1)); S(f"dbNd{c_}FiftyBoot", pts(gg.loc["btc50"].diff_boot5, 1))
    S(f"dbNd{c_}FiftyP", num(gg.loc["btc50"].p_boot, 3))
    others = gg.drop(["btc50", "hivol", "btcdd"], errors="ignore")
    S(f"dbNd{c_}OtherPLo", num(others.p_boot.min(), 2)); S(f"dbNd{c_}OtherPHi", num(others.p_boot.max(), 2))
    S(f"dbNd{c_}HivolP", num(gg.loc["hivol"].p_boot, 2)); S(f"dbNd{c_}BtcddP", num(gg.loc["btcdd"].p_boot, 2))
nyg = ny[ny.rule == "green"].set_index("period")
S("dbNdEarlyP", num(nyg.loc["2021-2023"].p_boot, 2)); S("dbNdLateP", num(nyg.loc["2024-2026"].p_boot, 3)); S("dbNdLateBoot", pts(nyg.loc["2024-2026"].diff_boot5, 1)); S("dbNdEarlyBoot", pts(nyg.loc["2021-2023"].diff_boot5, 1))
S("dbNdEarlyKept", pct(nyg.loc["2021-2023"].mean_kept, 1)); S("dbNdEarlyVeto", pct(nyg.loc["2021-2023"].mean_vetoed, 1)); S("dbNdLateKept", pct(nyg.loc["2024-2026"].mean_kept, 1)); S("dbNdLateVeto", pct(nyg.loc["2024-2026"].mean_vetoed, 1))
S("dbNdYearsKeptBetter", str(int(((nyg.loc[[str(y) for y in range(2021, 2027)]]).mean_kept > nyg.loc[[str(y) for y in range(2021, 2027)]].mean_vetoed).sum())))
nwc = CSV("newdata_wf_choices"); S("dbNdChoiceHivol", str(int(nwc[nwc.rule == "green"].choice.astype(str).str.startswith("hivol").sum()))) if "choice" in nwc.columns and "rule" in nwc.columns else None
S("dbNdYearsAll", str(len(nyg.loc[[str(y) for y in range(2021, 2027)]])))
S("dbNdPeriod", "January 2021 to September 2026"); S("dbNdDataEnd", "30 September 2026")

# =====================================================================================================================
# B10  real funding
nf = CSV("newdata_summary_funding").set_index(["rule", "variant"]); np_ = CSV("newdata_summary_fundingpay").set_index(["rule", "variant"])
ngf = CSV("newdata_gates_funding"); ngp = CSV("newdata_gates_fundingpay")
for rl, c_ in (("green", "Green"), ("frozen", "Frozen")):
    for src, nm, gsrc in ((ns, "None", ng), (nf, "Real", ngf), (np_, "Pay", ngp)):
        x0 = src.loc[(rl, "breakout, no gate")]; x1 = src.loc[(rl, "fixed btc50-on")]
        gg = gsrc[(gsrc.rule == rl) & (gsrc.gate == "btc50") & (gsrc.side == "on")].iloc[0]
        S(f"dbFd{c_}{nm}Plain", num(x0.sharpe)); S(f"dbFd{c_}{nm}Gate", num(x1.sharpe)); S(f"dbFd{c_}{nm}Boot", pts(gg.diff_boot5, 1)); S(f"dbFd{c_}{nm}P", num(gg.p_boot, 3))
        S(f"dbFd{c_}{nm}MeanPlain", pct(x0["mean"], 2)); S(f"dbFd{c_}{nm}MeanGate", pct(x1["mean"], 2))
# funding statistics per trade: from RESEARCH_LOG.md line 903 (printed by run_newdata_funding.py; a recomputation on 24 December gave slightly different counts, see report to the lead)
for k_, v_ in dict(MedianPaid="0.11\\,\\%", SharePay="81\\,\\%", NCredit="50", CreditOver="2\\,\\%", MeanCredit="$-$0.07\\,\\%", BlockedReceive="0.5\\,\\%", KeptPay="0.1\\,\\%", TradesAll="2\\,173").items():
    S(f"dbLogFd{k_}", v_)

# =====================================================================================================================
# B11  robustness: daily series of the walk-forward and synthesis
W = CSV("wfo_series", index_col=0, parse_dates=True); SY = CSV("synthesis_series_crypto", index_col=0, parse_dates=True)
def dstats(r, start=None):
    r = r.dropna()
    if start: r = r[r.index >= start]
    nz = np.flatnonzero(r.values != 0); r = r.iloc[nz[0]:] if len(nz) else r
    eq = (1 + r).cumprod(); yrs = (r.index[-1] - r.index[0]).days / 365.25
    return dict(cagr=eq.iloc[-1] ** (1 / yrs) - 1, sharpe=r.mean() / r.std() * np.sqrt(365), dd=(eq / eq.cummax() - 1).min(), final=eq.iloc[-1],
                h1=(lambda h: h.mean() / h.std() * np.sqrt(365))(r.iloc[:len(r) // 2]), h2=(lambda h: h.mean() / h.std() * np.sqrt(365))(r.iloc[len(r) // 2:]))
rows = []
RBN = {"wfo12": "WfoTwelve", "top5_12": "TopFiveTwelve", "wfo96": "WfoNinety", "top5_96": "TopFiveNinety", "top10_96": "TopTenNinety", "frozen_fixed": "Frozen", "mix12": "Mix", "bh": "Bh", "bh_scaled": "BhScaled"}
for k_, lab in (("wfo12", "WFO, best variant, 12 variants"), ("top5_12", "WFO, average of top 5, 12 variants"), ("wfo96", "WFO, best variant, 96 variants"), ("top5_96", "WFO, average of top 5, 96 variants"),
                ("top10_96", "WFO, average of top 10, 96 variants"), ("frozen_fixed", "Frozen rule, fixed (hindsight)"), ("mix12", "No selection: mean of 12 variants"), ("bh", "Buy and hold, 8 coins"), ("bh_scaled", "Buy and hold at the exposure of the WFO")):
    x = dstats(W[k_]); rows.append([lab, pct(x["cagr"], 1), num(x["sharpe"]), pct(x["dd"], 0), num(x["h1"]) + " / " + num(x["h2"])])
    S(f"dbRb{RBN[k_]}Sharpe", num(x["sharpe"])); S(f"dbRb{RBN[k_]}DD", pct(x["dd"], 0)); S(f"dbRb{RBN[k_]}Cagr", pct(x["cagr"], 1))
table("wfo_daily", rows)
for k_, nm in (("bo_green", "Green"), ("bo_green_btc50", "GreenGate"), ("bo_frozen", "Frozen"), ("bo_frozen_btc50", "FrozenGate"), ("bh_8", "Bh")):
    x = dstats(SY[k_]); S(f"dbSy{nm}Cagr", pct(x["cagr"], 0)); S(f"dbSy{nm}Sharpe", num(x["sharpe"])); S(f"dbSy{nm}DD", pct(x["dd"], 0))
    x = dstats(SY[k_], "2021-01-01"); S(f"dbSy{nm}SinceSharpe", num(x["sharpe"])); S(f"dbSy{nm}SinceCagr", pct(x["cagr"], 0)); S(f"dbSy{nm}SinceDD", pct(x["dd"], 0))
    x = dstats(SY[k_]); S(f"dbSy{nm}HalfA", num(x["h1"])); S(f"dbSy{nm}HalfB", num(x["h2"]))
for k_, nm in (("p_bo_green", "Green"), ("p_bo_green_btc50", "GreenGate"), ("p_bo_frozen", "Frozen"), ("p_bo_frozen_btc50", "FrozenGate"), ("p_bh", "Bh")):
    x = dstats(SY[k_]); S(f"dbSyFifty{nm}Sharpe", num(x["sharpe"])); S(f"dbSyFifty{nm}DD", pct(x["dd"], 0)); S(f"dbSyFifty{nm}Cagr", pct(x["cagr"], 0))
    x = dstats(SY[k_]); S(f"dbSyFifty{nm}HalfA", num(x["h1"])); S(f"dbSyFifty{nm}HalfB", num(x["h2"]))
CHECK("B11 green daily sharpe (log 1.51)", dstats(SY["bo_green"])["sharpe"], 1.51, 0.006); CHECK("B11 12-grid WFO daily sharpe (log 1.46)", dstats(W["wfo12"])["sharpe"], 1.46, 0.006)

# thresholds and costs (fixed by the protocol)
S("dbBarP", "0.05"); S("dbBarDsr", "0.95"); S("dbFeeSide", "0.1\\,\\%"); S("dbFeeDouble", "0.2\\,\\%"); S("dbVolSpike", "1.5")

# =====================================================================================================================
# write the macro file: only the macros used in part_B.tex or in the generated tables
used = set()
for f in [f"{OUT}/part_B.tex"] + glob.glob(f"{TAB}/B_*.tex"):
    if os.path.exists(f): used |= set(re.findall(r"\\(db[A-Za-z]+)", open(f).read()))
with open(f"{OUT}/detail_B_macros.tex", "w") as fh:
    fh.write("% written by build_detail_B.py: do not edit\n")
    for k_ in sorted(used & set(mac)): fh.write(f"\\newcommand{{\\{k_}}}{{{mac[k_]}}}\n")
undefined = sorted(used - set(mac)); unused = sorted(set(mac) - used)
print(f"{len(mac)} macros computed, {len(used & set(mac))} written, {len(undefined)} used but undefined, {len(unused)} computed but unused")
for u in undefined: print("UNDEFINED", u)
for w_ in warn: print("WARN", w_)
if os.environ.get("SHOW_UNUSED"): print("UNUSED", " ".join(unused))
if os.environ.get("DUMP"):
    open(os.environ["DUMP"], "w").write("\n".join(f"{k_}={v}" for k_, v in sorted(mac.items())))
