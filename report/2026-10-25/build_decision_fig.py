"""Figure + tables for the AI-veto section: which breakout trades the MLP kept or vetoed (green rule, walk-forward 2021-2026). Run after run_breakout_meta.py."""
import os, sys
ROOT = os.path.abspath(__file__)[: os.path.abspath(__file__).find("MAD_BTC") + len("MAD_BTC")]
sys.path.insert(0, ROOT + "/src/meta_labeling")
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt, matplotlib.dates as mdates
import run_breakout_meta as m
from run_breakout_meta import *
T = f"{ROOT}/report/2026-10-25/tables"; F = f"{ROOT}/report/2026-10-25/figures"
pct = lambda x, d=1: f"{100 * x:.{d}f}\\,\\%".replace("-", "$-$")
ev = build(False); keep, tested = walk(ev, "mlp"); t = ev[tested].copy(); t["kept"] = keep[tested]
t["date"] = pd.to_datetime(t["t_in"]); t.drop(columns=[c for c in t.columns if c.startswith("s") and c[1:].isdigit()]).to_csv(f"{ROOT}/src/meta_labeling/results/breakout_meta_decisions.csv", index=False)
# seed stability
orig = m.models; seeds = {}
for base in (0, 5, 10, 20):
    m.models = lambda b=base: {**orig(), "mlp": (lambda s, b=b: orig()["mlp"](s + b))}
    kp, ts = walk(ev, "mlp"); seeds[base] = (ev[ts][kp[ts]].index)
m.models = orig
cv = lambda e: pd.concat([curve(a, e[e.asset == a]).ret for a in ASSETS], axis=1).mean(axis=1).pipe(lambda r: r[pd.to_datetime(r.index) >= pd.Timestamp("2021-01-01")])
rows = [[f"{b} to {b + 4}", len(ix), pct(ev.loc[ix].ret.mean(), 2), pct((ev.loc[ix].ret > 0).mean(), 0), f"{stats(cv(ev.loc[ix]))['sharpe']:.2f}".replace("-", "$-$"),
         "{:.0f}\\,\\%".format(100 * len(set(ix) & set(seeds[0])) / len(ix))] for b, ix in seeds.items()]
rows.append(["all events (no veto)", len(t), pct(t.ret.mean(), 2), pct((t.ret > 0).mean(), 0), f"{stats(cv(t))['sharpe']:.2f}", "--"])
open(f"{T}/ai_seeds.tex", "w").write("\n".join(" & ".join(map(str, r)) + r" \\" for r in rows) + "\n")
yy = t.assign(y=t.date.dt.year); g = []
for y, d in yy.groupby("y"):
    k, v = d[d.kept], d[~d.kept]
    g.append([y, len(d), pct(d.ret.mean(), 1), len(k), pct(k.ret.mean(), 1), len(v), pct(v.ret.mean(), 1)])
k, v = t[t.kept], t[~t.kept]; g.append(["all", len(t), pct(t.ret.mean(), 1), len(k), pct(k.ret.mean(), 1), len(v), pct(v.ret.mean(), 1)])
open(f"{T}/ai_years.tex", "w").write("\n".join(" & ".join(map(str, r)) + r" \\" for r in g) + "\n")
# figure
GR, GY, INK = "#1b7f5c", "#9a9a9a", "#333333"
fig, ax = plt.subplots(3, 1, figsize=(10, 11.5), gridspec_kw=dict(height_ratios=[1.15, 1, 1]))
d = df_of("BTCUSDT"); dd = pd.to_datetime(d["open_date"]); mk = dd >= "2021-01-01"
ax[0].plot(dd[mk], d["close"][mk], color="#555", lw=1); ax[0].set_yscale("log"); ax[0].set_ylabel("BTC price (USDT, log)")
b = t[t.asset == "BTCUSDT"]; px = lambda x: d["open"].values[x.i_in.values]
ax[0].scatter(b[b.kept].date, px(b[b.kept]), marker="^", s=70, color=GR, zorder=3, label=f"kept by the model ({len(b[b.kept])})")
ax[0].scatter(b[~b.kept].date, px(b[~b.kept]), marker="x", s=55, color="#c0392b", zorder=3, label=f"vetoed ({len(b[~b.kept])})")
ax[0].set_title("BTC: breakout entries (green rule) and the model's decision", loc="left", fontsize=11); ax[0].legend(frameon=False, loc="upper left")
ax[1].axhline(0, color="#777", lw=.8); ax[1].scatter(v.date, 100 * v.ret, s=14, color=GY, alpha=.8, label=f"vetoed ({len(v)}), mean {100*v.ret.mean():.1f} %")
ax[1].scatter(k.date, 100 * k.ret, s=18, color=GR, alpha=.9, label=f"kept ({len(k)}), mean {100*k.ret.mean():.1f} %"); ax[1].set_ylabel("net return of the trade (%)")
ax[1].set_title("All 8 coins: each trade by entry date", loc="left", fontsize=11); ax[1].legend(frameon=False, loc="upper right")
ra, rk, rv = cv(t), cv(k), cv(v)
for r, c, l, w in ((ra, "#333", "all trades", 1.4), (rk, GR, "kept", 1.8), (rv, "#c0392b", "vetoed", 1.2)):
    e = (1 + r).cumprod(); ax[2].plot(pd.to_datetime(e.index), e, color=c, lw=w, label=f"{l}: ${e.iloc[-1]:.2f}")
ax[2].set_yscale("log"); ax[2].set_ylabel("growth of \\$1 (log)"); ax[2].legend(frameon=False, loc="upper left"); ax[2].set_title("Equal-weight portfolio of the trades in each group", loc="left", fontsize=11)
for a in ax:
    a.spines[["top", "right"]].set_visible(False); a.grid(alpha=.15); a.xaxis.set_major_locator(mdates.YearLocator()); a.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
from matplotlib.ticker import FuncFormatter, NullFormatter
for a, f in ((ax[0], lambda x, _: f'{x:,.0f}'), (ax[2], lambda x, _: f'{x:g}')):
    a.yaxis.set_major_formatter(FuncFormatter(f)); a.yaxis.set_minor_formatter(NullFormatter())
fig.tight_layout(); fig.savefig(f"{F}/ai_decisions.png", dpi=150)
print(len(k), len(v), rk.pipe(lambda r: (1 + r).prod()), rv.pipe(lambda r: (1 + r).prod()), stats(rv)["sharpe"])
print(open(f"{T}/ai_seeds.tex").read()); print(open(f"{T}/ai_years.tex").read())
