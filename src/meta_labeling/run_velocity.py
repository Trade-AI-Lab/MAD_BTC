"""
MAD-Velocity (Arrington 2026, equities, daily) applied to the 8 crypto coins, parameters taken from the paper and NOT tuned:
  SMA w=20d, MAD=100(P-SMA)/P, z=MAD/std(MAD, 255d), k=5d, s = cP/(|cP|+|cMA|), cP=(100*SMA/P^2)*dP, cMA=-(100/P)*dSMA.
  Entry (close t-1 -> open t): confirmed = z crosses 0 upward; velocity = confirmed and s>=0.5; anticipatory = flat and -1<z<=0.
  Exit: z falls back to <=1 after being >1 (+2 -> +1). Long only, 0.1%/side, no stop. Same costs/convention as the breakout report.
Two timescales: true daily bars (resampled from 4h) and 4h bars with the windows scaled x6 (w=120, W=1530, k=30).
Trials counted for DSR: 3 variants x 2 timescales = 6 (+ sensitivity grid reported separately).
"""
from core import *
rng = np.random.default_rng(3)


def prep(a, daily):
    d = df_of(a)[["open_date", "open", "close"]].copy(); d["open_date"] = pd.to_datetime(d["open_date"])
    if daily:
        g = d.set_index("open_date").resample("1D")
        d = pd.DataFrame({"open": g["open"].first(), "close": g["close"].last()}).dropna().reset_index()
    return d.reset_index(drop=True)


def signals(d, w, W, k):
    P = d["close"]; sma = P.rolling(w).mean(); mad = 100 * (P - sma) / P; z = mad / mad.rolling(W).std()
    cP = (100 * sma / P ** 2) * (P - P.shift(k)); cM = -(100 / P) * (sma - sma.shift(k)); s = cP / (cP.abs() + cM.abs())
    return z.values, s.values


def trades(d, z, s, variant, thr=0.5):
    n = len(d); out = []; i_in = None
    for j in range(1, n - 1):
        if np.isnan(z[j]) or np.isnan(z[j - 1]): continue
        if i_in is None:
            if variant == "anticipatory": go = -np.inf < z[j] <= 0
            else:
                go = z[j - 1] <= 0 < z[j]
                if variant == "velocity": go = go and s[j] >= thr
            if go: i_in = j + 1
        elif z[j - 1] > 1 >= z[j] and j + 1 > i_in:
            out.append((i_in, j + 1)); i_in = None
    return pd.DataFrame(out, columns=["i_in", "i_out"])


def curve_d(d, tr, first_valid):
    o = d["open"].values; r = np.zeros(len(d)); pos = np.zeros(len(d)); rets = []
    for i, j in zip(tr.i_in, tr.i_out):
        r[i:j] = o[i + 1:j + 1] / o[i:j] - 1; r[i] -= FEE; r[j - 1] -= FEE; pos[i:j] = 1; rets.append(o[j] / o[i] * (1 - FEE) ** 2 - 1)
    bh = np.r_[o[1:] / o[:-1] - 1, 0]
    idx = pd.DatetimeIndex(d["open_date"]); m = np.arange(len(d)) >= first_valid
    f = lambda x: pd.Series(np.where(m, x, np.nan), index=idx)
    return f(r), f(pos), f(bh), np.array(rets)


def run(daily, variant, w, W, k, thr=0.5, start="2019-06-01"):
    R, X, B, allr, per = [], [], [], [], {}
    for a in ASSETS:
        d = prep(a, daily); z, s = signals(d, w, W, k); fv = int(np.argmax(~np.isnan(z))) if (~np.isnan(z)).any() else len(d)
        tr = trades(d, z, s, variant, thr); r, p, b, rt = curve_d(d, tr, fv)
        R.append(r); X.append(p); B.append(b); allr.append(rt); per[a] = (len(tr), rt.mean() if len(rt) else np.nan)
    f = lambda L: pd.concat(L, axis=1).mean(axis=1).loc[start:]
    return f(R), f(X), f(B), np.concatenate(allr), per


def st(r, bpy):
    r = r.dropna(); eq = (1 + r).cumprod(); y = len(r) / bpy
    return dict(cagr=eq.iloc[-1] ** (1 / y) - 1, sharpe=r.mean() / r.std() * np.sqrt(bpy), maxdd=(eq / eq.cummax() - 1).min())


if __name__ == "__main__":
    pd.set_option("display.width", 220); rows = []
    for daily, (w, W, k), bpy in ((True, (20, 255, 5), 365), (False, (120, 1530, 30), 2190)):
        for v in ("confirmed", "velocity", "anticipatory"):
            r, x, b, rt, per = run(daily, v, w, W, k)
            s = st(r, bpy); e = float(x.mean()); bs = st(b, bpy); bx = st(b * e, bpy)
            wd = weekly_dsr(r.fillna(0), 6)
            rows.append(dict(tf="1d" if daily else "4h", variant=v, trades=len(rt), mean_net=rt.mean(), win=(rt > 0).mean(), cagr=s["cagr"], sharpe=s["sharpe"], maxdd=s["maxdd"],
                             expo=e, bh_sharpe=bs["sharpe"], bh_cagr=bs["cagr"], bhxe_cagr=bx["cagr"], bhxe_dd=bx["maxdd"], dsr6=wd,
                             years_pos=int(((1 + r).groupby(r.index.year).prod() - 1 > 0).sum()), years=r.index.year.nunique()))
    res = pd.DataFrame(rows); print(res.round(3).to_string(index=False)); res.to_csv(f"{ROOT}/src/meta_labeling/results/velocity_crypto.csv", index=False)
    print("\nper-year returns (daily):")
    for v in ("confirmed", "velocity", "anticipatory"):
        r, x, b, rt, per = run(True, v, 20, 255, 5); y = (1 + r).groupby(r.index.year).prod() - 1
        print(v, {int(a): round(float(c), 2) for a, c in y.items()})
    yb = (1 + b).groupby(b.index.year).prod() - 1; print("B&H", {int(a): round(float(c), 2) for a, c in yb.items()})
    print("\nper-coin trades/mean net (daily, velocity):", {a[:3]: (n, round(float(m), 3)) for a, (n, m) in run(True, "velocity", 20, 255, 5)[4].items()})
