"""Synthesis table (CAGR, volatility, Sharpe, max drawdown of every strategy tested) and equity-curve figure.
Reads src/meta_labeling/results/synthesis_series_{crypto,trad}.csv (made by synthesis_series.py) and results/ensemble_series.csv.
All numbers here are computed on DAILY net returns (crypto 365 days a year, ETF/futures 252), so a Sharpe can differ by ~0.1 from the 4-hour value of the same strategy elsewhere in the report."""
import os
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.abspath(__file__)[: os.path.abspath(__file__).find("MAD_BTC") + len("MAD_BTC")]
S = f"{ROOT}/src/meta_labeling/results"; T = f"{ROOT}/report/2026-10-25/tables"; F = f"{ROOT}/report/2026-10-25/figures"
C = pd.read_csv(f"{S}/synthesis_series_crypto.csv", index_col=0, parse_dates=True)
D = pd.read_csv(f"{S}/synthesis_series_trad.csv", index_col=0, parse_dates=True)
E = pd.read_csv(f"{S}/ensemble_series.csv", index_col=0, parse_dates=True)
E = ((1 + E).groupby(E.index.floor("D")).prod() - 1)
pct = lambda x, d=1: f"{100 * x:.{d}f}\\,\\%".replace("-", "$-$")
num = lambda x, d=2: f"{x:.{d}f}".replace("-", "$-$")


def trim(r, since=None):
    r = r.dropna()
    if since is not None: r = r[r.index >= since]
    nz = np.flatnonzero(r.values != 0); return r.iloc[nz[0]:] if len(nz) else r


def stats(r, B):
    eq = (1 + r).cumprod(); y = (r.index[-1] - r.index[0]).days / 365.25
    return dict(cagr=eq.iloc[-1] ** (1 / y) - 1, vol=r.std() * np.sqrt(B), sharpe=r.mean() / r.std() * np.sqrt(B), dd=(eq / eq.cummax() - 1).min(), a=r.index[0], b=r.index[-1])


def row(label, r, B, since=None):
    s = stats(trim(r, since), B)
    return [label, f"{s['a']:%Y-%m}--{s['b']:%Y-%m}", pct(s["cagr"]), pct(s["vol"], 0), num(s["sharpe"]), pct(s["dd"], 0)], s


L = lambda t: ("HEAD", t)
rows = [L("Crypto, 8 coins (BTC, ETH, BNB, ADA, DOT, SOL, XRP, LINK), 4-hour rules, 0.1\\,\\% per side")]
spec8 = [("Bitcoin buy \\& hold", C.bh_btc, None), ("Equal-weight buy \\& hold, 8 coins", C.bh_8, None),
         ("MAD, all trades, lookbacks 5/10/20 (no filter)", C.mad_all_ens, None),
         ("MAD all trades, walk-forward period", E["all-trades ensemble"], None), ("MAD \\texttt{dz}+volume rule, walk-forward", E["rule ensemble"], None),
         ("Buy \\& hold, same walk-forward period", E["buy&hold (100%)"], None),
         ("Breakout k=12, H=24 (green)", C.bo_green, None), ("Breakout + volume spike (frozen)", C.bo_frozen, None),
         ("Green breakout, since 2021", C.bo_green, "2021-01-01"), ("Green + BTC$>$SMA50 gate, since 2021", C.bo_green_btc50, "2021-01-01"),
         ("Frozen breakout, since 2021", C.bo_frozen, "2021-01-01"), ("Frozen + BTC$>$SMA50 gate, since 2021", C.bo_frozen_btc50, "2021-01-01"),
         ("12-month trend, 10\\,\\% vol target, BTC", C.tr_btc, None), ("Same sizing, always long, BTC", C.trbench_btc, None),
         ("12-month trend, 10\\,\\% vol target, 8 coins", C.tr_8, None), ("Same sizing, always long, 8 coins", C.trbench_8, None)]
for lab, r, since in spec8: rows.append(row(lab, r, 365, since)[0])
rows.append(L("Crypto, 50 other perpetuals, January 2021 -- September 2026, funding not charged"))
spec50 = [("Equal-weight buy \\& hold, 50 coins", C.p_bh), ("Green breakout", C.p_bo_green), ("Green + BTC$>$SMA50 gate", C.p_bo_green_btc50),
          ("Frozen breakout", C.p_bo_frozen), ("Frozen + BTC$>$SMA50 gate", C.p_bo_frozen_btc50),
          ("12-month trend, 10\\,\\% vol target", C.tr_50), ("Same sizing, always long", C.trbench_50)]
for lab, r in spec50: rows.append(row(lab, r, 365)[0])
rows.append(L("35 ETFs and 40 futures, daily, 0.05\\,\\% per side"))
specT = [("Buy \\& hold, 35 ETFs (equal capital)", D.bh_etf), ("Buy \\& hold, 40 futures (equal capital)", D.bh_fut), ("Buy \\& hold, 75 assets", D.bh_75),
         ("MAD L=20 long-only, ETFs", D.mad_L20_long_etf), ("MAD ensemble 5/10/20 long-only, ETFs", D.mad_ens_long_etf), ("MAD L=20 long/short, ETFs", D.mad_L20_ls_etf),
         ("MAD L=20 long-only, futures", D.mad_L20_long_fut), ("MAD ensemble 5/10/20 long-only, futures", D.mad_ens_long_fut), ("MAD L=20 long/short, futures", D.mad_L20_ls_fut),
         ("Vol-targeted always long, 75 assets", D.trbench_75), ("12-month trend long-only, 75 assets", D.tr_ts252_75), ("12-month trend long/short, 75 assets", D.tr_ts252_ls_75),
         ("Trend ensemble (12m, 6m, MAD 63d), 75 assets", D.tr_ens_75), ("MAD L=63d trend, 75 assets", D.tr_mad63_75)]
for lab, r in specT: rows.append(row(lab, r, 252)[0])
with open(f"{T}/synthesis.tex", "w") as f:
    for r in rows:
        if r[0] == "HEAD": f.write(f"\\midrule\\multicolumn{{6}}{{l}}{{\\textit{{{r[1]}}}}}\\\\\n")
        else: f.write(" & ".join(r) + " \\\\\n")
print(open(f"{T}/synthesis.tex").read())

# ---------------- figure: growth of 1, log scale, one panel per universe, common start per panel
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e6e5e1"
NEU, NEU2, MAD, BO, GATE, TR = "#8a8984", "#b9b8b3", "#e87ba4", "#1baf7a", "#2a78d6", "#eb6834"
panels = [
    ("Crypto, 8 coins, from June 2019", "2019-06-01", [(C.bh_btc, "Bitcoin buy & hold", NEU, "--"), (C.bh_8, "8-coin buy & hold", NEU2, "-"), (C.mad_all_ens, "MAD, all trades", MAD, "-"),
                                                      (C.bo_green, "Breakout (green)", BO, "-"), (C.bo_green_btc50, "Breakout + BTC>SMA50 gate", GATE, "-"), (C.tr_8, "12-month trend, vol target", TR, "-")]),
    ("Crypto, 50 other perpetuals, from 2021", "2021-01-06", [(C.p_bh, "50-coin buy & hold", NEU, "--"), (C.p_bo_green, "Breakout (green)", BO, "-"),
                                                              (C.p_bo_green_btc50, "Breakout + BTC>SMA50 gate", GATE, "-"), (C.tr_50, "12-month trend, vol target", TR, "-")]),
    ("ETFs and futures, unscaled, from 2005", "2005-05-03", [(D.bh_etf, "ETF buy & hold", NEU, "--"), (D.bh_fut, "Futures buy & hold", NEU2, "-"),
                                                             (D.mad_L20_long_etf, "MAD L=20 long-only, ETFs", MAD, "-"), (D.mad_L20_long_fut, "MAD L=20 long-only, futures", MAD, ":")]),
    ("75 ETFs and futures, 10 % volatility target, from 2001", "2001-01-09", [(D.trbench_75, "Vol-targeted always long", NEU, "--"), (D.tr_ts252_75, "12-month trend, long-only", TR, "-"),
                                                                              (D.tr_ts252_ls_75, "12-month trend, long/short", TR, ":")]),
]
from matplotlib.ticker import FuncFormatter, NullFormatter
fig, axes = plt.subplots(2, 2, figsize=(13, 11.5))
for ax, (title, start, lines) in zip(axes.ravel(), panels):
    for r, lab, col, ls in lines:
        r = r[r.index >= start].dropna(); eq = (1 + r).cumprod(); eq = eq / 1.0
        ax.plot(eq.index, eq.values, color=col, lw=1.6, ls=ls, label=f"{lab} ({eq.iloc[-1]:.1f}$\\times$)")
    ax.set_yscale("log"); ax.set_facecolor("#fcfcfb"); ax.grid(color=GRID, lw=0.8); ax.set_axisbelow(True)
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"): ax.spines[sp].set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=8); ax.set_title(title, loc="left", fontsize=10, color=INK); ax.set_ylabel("growth of 1 (log)", fontsize=8, color=MUTED)
    fm = FuncFormatter(lambda v, _: f"{v:g}"); ax.yaxis.set_major_formatter(fm); ax.yaxis.set_minor_formatter(fm); ax.tick_params(axis="y", which="minor", labelsize=7)
    ax.legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.07), ncol=2, labelcolor=INK)
fig.tight_layout(h_pad=3); fig.savefig(f"{F}/synthesis_curves.png", dpi=170)

# final multiples for the text
for r, nm in ((C.bo_green, "green"), (C.tr_8, "tr8")):
    print(nm, ((1 + r[r.index >= "2019-06-01"]).cumprod().iloc[-1]))
