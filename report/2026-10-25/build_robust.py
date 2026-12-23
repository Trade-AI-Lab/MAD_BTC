"""Robustness figures and table: (1) out-of-sample curves of the walk-forward of the breakout (wfo_curves.py), (2) one panel per strategy against its own benchmark,
(3) split-sample / calendar-year / rolling-year robustness table. Daily net returns from results/synthesis_series_*.csv, results/wfo_series.csv, results/ensemble_series.csv."""
import os
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter, NullFormatter
import matplotlib.dates as mdates

ROOT = os.path.abspath(__file__)[: os.path.abspath(__file__).find("MAD_BTC") + len("MAD_BTC")]
S = f"{ROOT}/src/meta_labeling/results"; T = f"{ROOT}/report/2026-10-25/tables"; F = f"{ROOT}/report/2026-10-25/figures"
rd = lambda n: pd.read_csv(f"{S}/{n}.csv", index_col=0, parse_dates=True)
C, D, W = rd("synthesis_series_crypto"), rd("synthesis_series_trad"), rd("wfo_series")
E = rd("ensemble_series"); E = (1 + E).groupby(E.index.floor("D")).prod() - 1
INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e6e5e1"
NEU, NEU2, MAD, BO, GATE, TR = "#8a8984", "#b9b8b3", "#e87ba4", "#1baf7a", "#2a78d6", "#eb6834"
fm = FuncFormatter(lambda v, _: f"{v:g}")


def style(ax, title):
    ax.set_yscale("log"); ax.set_facecolor("#fcfcfb"); ax.grid(color=GRID, lw=0.8); ax.set_axisbelow(True)
    for sp in ("top", "right"): ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"): ax.spines[sp].set_color(GRID)
    ax.tick_params(colors=MUTED, labelsize=8); ax.set_title(title, loc="left", fontsize=10, color=INK)
    ax.yaxis.set_major_formatter(fm); ax.yaxis.set_minor_formatter(fm); ax.tick_params(axis="y", which="minor", labelsize=7)


def finish(ax):
    lo, hi = ax.get_ylim()
    if hi / lo > 12: ax.yaxis.set_minor_formatter(NullFormatter())
    x0, x1 = [mdates.num2date(v) for v in ax.get_xlim()]; base = max(1, round((x1.year - x0.year) / 5))
    ax.xaxis.set_major_locator(mdates.YearLocator(base)); ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))


def trim(r, since=None):
    r = r.dropna()
    if since is not None: r = r[r.index >= since]
    nz = np.flatnonzero(r.values != 0); return r.iloc[nz[0]:] if len(nz) else r


def curve(ax, r, lab, col, ls="-", lw=1.6, since=None):
    r = trim(r, since); eq = (1 + r).cumprod(); ax.plot(eq.index, eq.values, color=col, lw=lw, ls=ls, label=f"{lab} ({eq.iloc[-1]:.1f}$\\times$)"); return eq


# ---- (1) walk-forward out-of-sample curves
fig, axes = plt.subplots(1, 2, figsize=(13, 5.6))
ax = axes[0]; style(ax, "12-variant grid, yearly refit, out of sample 2020--2026")
curve(ax, W.bh, "Buy & hold, 8 coins", NEU, "--"); curve(ax, W.bh_scaled, "Buy & hold x WFO exposure (15 %)", NEU2)
curve(ax, W.wfo12, "WFO: best variant", GATE); curve(ax, W.top5_12, "WFO: average of top 5", BO); curve(ax, W.mix12, "No selection: mean of 12", MAD)
curve(ax, W.frozen_fixed, "Frozen rule, fixed (hindsight)", TR, ":")
ax = axes[1]; style(ax, "96-variant grid (wider search), same bars")
curve(ax, W.bh, "Buy & hold, 8 coins", NEU, "--"); curve(ax, W.bh_scaled, "Buy & hold x WFO exposure (15 %)", NEU2)
curve(ax, W.wfo96, "WFO: best variant", GATE); curve(ax, W.top5_96, "WFO: average of top 5", BO); curve(ax, W.top10_96, "WFO: average of top 10", MAD)
curve(ax, W.frozen_fixed, "Frozen rule, fixed (hindsight)", TR, ":")
for ax in axes: ax.set_ylabel("growth of 1 (log)", fontsize=8, color=MUTED); ax.legend(frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.07), ncol=2, labelcolor=INK)
for ax in axes: finish(ax)
fig.tight_layout(); fig.savefig(f"{F}/wfo_curves.png", dpi=170); plt.close(fig)

# ---- (2) one panel per strategy against its benchmark
P = [("MAD, all trades, 8 coins", C.mad_all_ens, "Buy & hold, 8 coins", C.bh_btc * 0 + C.bh_8, MAD, None),
     ("MAD dz+volume rule, walk-forward", E["rule ensemble"], "Buy & hold, 8 coins", E["buy&hold (100%)"], MAD, None),
     ("Breakout green, 8 coins", C.bo_green, "Buy & hold, 8 coins", C.bh_8, BO, None),
     ("Breakout frozen, 8 coins", C.bo_frozen, "Buy & hold, 8 coins", C.bh_8, BO, None),
     ("Green + BTC>SMA50 gate (2021+)", C.bo_green_btc50, "Green, no gate", C.bo_green, GATE, "2021-01-01"),
     ("Frozen + BTC>SMA50 gate (2021+)", C.bo_frozen_btc50, "Frozen, no gate", C.bo_frozen, GATE, "2021-01-01"),
     ("Green breakout, 50 other coins", C.p_bo_green, "Buy & hold, 50 coins", C.p_bh, BO, None),
     ("Green + gate, 50 other coins", C.p_bo_green_btc50, "Green, no gate", C.p_bo_green, GATE, None),
     ("12-month trend, 8 coins", C.tr_8, "Same sizing, always long", C.trbench_8, TR, None),
     ("12-month trend, 75 ETFs and futures", D.tr_ts252_75, "Same sizing, always long", D.trbench_75, TR, None),
     ("MAD L=20 long-only, 35 ETFs", D.mad_L20_long_etf, "Buy & hold, ETFs", D.bh_etf, MAD, None),
     ("MAD L=20 long-only, 40 futures", D.mad_L20_long_fut, "Buy & hold, futures", D.bh_fut, MAD, None)]
fig, axes = plt.subplots(4, 3, figsize=(13, 16))
for ax, (t, r, bl, b, col, since) in zip(axes.ravel(), P):
    r = trim(r, since); b = b[b.index >= r.index[0]]; style(ax, t)
    curve(ax, b, bl, NEU, "--", 1.3); curve(ax, r, t.split(",")[0].split(" (")[0] if False else "Strategy", col)
    ax.legend(frameon=False, fontsize=8, loc="upper left", labelcolor=INK); finish(ax)
fig.tight_layout(); fig.savefig(f"{F}/strategy_panels.png", dpi=150); plt.close(fig)

# ---- (3) robustness table
def rob(r, B=365):
    r = r.dropna(); n = len(r); h1, h2 = r.iloc[: n // 2], r.iloc[n // 2:]
    sh = lambda x: x.mean() / x.std() * np.sqrt(B)
    yr = (1 + r).groupby(r.index.year).agg(["prod", "count"]); full = yr[yr["count"] >= 180]; yy = full["prod"] - 1
    roll = (1 + r).rolling(B).apply(np.prod, raw=True) - 1
    return sh(r), sh(h1), sh(h2), (yy > 0).mean(), len(yy), yy.min(), roll.min()


pct = lambda x, d=0: f"{100 * x:.{d}f}\\,\\%".replace("-", "$-$"); num = lambda x, d=2: f"{x:.{d}f}".replace("-", "$-$")
spec = [("Buy \\& hold, 8 coins", trim(C.bh_8), 365), ("Breakout green, 8 coins", trim(C.bo_green), 365), ("Breakout frozen, 8 coins", trim(C.bo_frozen), 365),
        ("Green + gate, 8 coins (2021+)", trim(C.bo_green_btc50, "2021-01-01"), 365), ("Frozen + gate, 8 coins (2021+)", trim(C.bo_frozen_btc50, "2021-01-01"), 365),
        ("Green, 50 other coins", trim(C.p_bo_green), 365), ("Green + gate, 50 other coins", trim(C.p_bo_green_btc50), 365),
        ("WFO best variant, 12 grid", W.wfo12, 365), ("WFO top 5, 12 grid", W.top5_12, 365), ("WFO best variant, 96 grid", W.wfo96, 365), ("WFO top 5, 96 grid", W.top5_96, 365),
        ("MAD, all trades, 8 coins", trim(C.mad_all_ens), 365), ("12-month trend, 8 coins", trim(C.tr_8), 365),
        ("12-month trend, 75 ETFs and futures", trim(D.tr_ts252_75), 252)]
rows = []
for lab, r, B in spec:
    s, a, b, fp, ny, wy, wr = rob(r, B)
    rows.append(f"{lab} & {num(s)} & {num(a)} / {num(b)} & {round(fp * ny)}/{ny} & {pct(wy)} & {pct(wr)} \\\\")
open(f"{T}/robust.tex", "w").write("\n".join(rows) + "\n"); print("\n".join(rows))
