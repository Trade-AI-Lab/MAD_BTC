"""
Does a better volatility forecast improve the volatility factor of the sizing rule? Offline test, no frozen file is touched.
Part 1, forecast skill (all bars of the 50 perpetuals, walk-forward by calendar year, train = bars whose 24-bar target ended 2 days before the block):
  target  y = log of the realised volatility over the next 24 4h bars (bars i .. i+23, i.e. the holding period of a trade entered at the open of bar i)
  null    : the volatility of the frozen rule (std of the 100 previous 4h returns) and the best EWMA (half-life 6, 18, 60 or 180 bars), each recalibrated by a one-variable regression on the training bars
  models  : ridge on HAR (realised vol over 1 day, 1 week, 1 month, 4 months), + EWMA and Parkinson range vol, + volume dispersion and BTC vol
  metrics : mean squared error of log volatility, rank IC, on all bars and on the breakout entries; week-block bootstrap of the error difference against the EWMA null
  control : same with every feature lagged one more bar (null lagged too).
Part 2, sizing: the volatility factor clip(m/sigma, 0, 2) of the second frozen rule is recomputed with sigma = the forecast (m = median over the training trades), model weight clip(p/b, 0, 2) as in frozen_size.py;
  compared with sigma = frozen volatility and with sigma = the realised future volatility (oracle, upper bound), Sharpe, gain per trade, $5 million cost scenario (as run_volsize.py).
Usage: python run_volforecast.py   -> results/volforecast.json, results/volforecast_years.csv
"""
import sys, os, json
D0 = os.path.dirname(os.path.abspath(__file__)); ROOT0 = D0[: D0.find("MAD_BTC") + len("MAD_BTC")]
sys.argv = [sys.argv[0], f"{ROOT0}/data/perp4h"]
from run_volsize import *
from scipy.stats import spearmanr
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
H = 24; HL = (6, 18, 60, 180); ALPHA = 10.0
F_HAR = ["rv6", "rv42", "rv180", "rv720"]
F_RNG = F_HAR + ["ew6", "ew18", "ew60", "ew180", "pk6", "pk42"]
F_FULL = F_RNG + ["vr6", "vsd42", "vmx42", "btc18"]
MODELS = {"har": F_HAR, "har_range": F_RNG, "full": F_FULL}
NULLS = {"s100": ["s100"], "ew6": ["ew6"], "ew18": ["ew18"], "ew60": ["ew60"], "ew180": ["ew180"]}


def btc_ew18():
    d = df_of(nd.BTC); r2 = pd.Series(np.diff(np.log(d["close"].values), prepend=np.nan)) ** 2
    return pd.Series(0.5 * np.log(r2.ewm(halflife=18, min_periods=10).mean()).values, index=pd.to_datetime(d["open_date"].values))


BTC18 = None


def coin_panel(a, lag):
    global BTC18
    if BTC18 is None: BTC18 = btc_ew18()
    d = df_of(a); n = len(d); c = np.log(d["close"].values); r = pd.Series(np.diff(c, prepend=np.nan)); r2 = r ** 2
    hl = np.log(d["high"].values / d["low"].values) ** 2 / (4 * np.log(2)); hl = pd.Series(hl); lv = pd.Series(np.log1p(d["volume"].values))
    f = {}
    for w in (6, 42, 180, 720): f[f"rv{w}"] = 0.5 * np.log(r2.rolling(w, min_periods=max(6, w // 3)).mean())
    for h in HL: f[f"ew{h}"] = 0.5 * np.log(r2.ewm(halflife=h, min_periods=10).mean())
    for w in (6, 42): f[f"pk{w}"] = 0.5 * np.log(hl.rolling(w, min_periods=w // 2).mean())
    f["s100"] = np.log(r.rolling(100, min_periods=21).std())
    vr = lv - lv.rolling(180, min_periods=60).mean(); f["vr6"] = vr.rolling(6).mean(); f["vsd42"] = lv.rolling(42).std(); f["vmx42"] = lv.rolling(42).max() - lv.rolling(42).mean()
    F = pd.DataFrame(f).replace([-np.inf, np.inf], np.nan).shift(1 + lag)  # feature at decision bar i uses returns up to bar i-1 (and i-1-lag)
    fut = np.sqrt(r2[::-1].rolling(H, min_periods=H).mean()[::-1].shift(-0)).values  # bars i .. i+23
    F["btc18"] = BTC18.reindex(pd.to_datetime(d["open_date"].values) - pd.Timedelta(hours=4 * (1 + lag))).values
    F["y"] = np.log(fut); F["asset"] = a; F["i"] = np.arange(n); F["t"] = d["open_date"].values
    return F


def panel(lag):
    P = pd.concat([coin_panel(a, lag) for a in nd.A], ignore_index=True)
    return P.replace([-np.inf, np.inf], np.nan)


def fit_block(P, cols, t0, every=6, nmin=3000):
    tend = P["t"].values + np.timedelta64(4 * H, "h") + EMBARGO
    tr = P[(tend < t0.to_datetime64()) & (P.i % every == 0)].dropna(subset=cols + ["y"])
    if len(tr) < nmin: return None
    sc = StandardScaler().fit(tr[cols].values); m = Ridge(alpha=ALPHA).fit(sc.transform(tr[cols].values), tr["y"].values)
    return lambda X: m.predict(sc.transform(X))


def week_boot(wk, dd, B=2000):
    g = pd.DataFrame({"d": dd, "w": wk}).groupby("w").d.agg(["sum", "count"]); idx = np.arange(len(g))
    bs = np.array([g["sum"].values[s].sum() / g["count"].values[s].sum() for s in (rng.choice(idx, len(idx)) for _ in range(B))]); return float(np.percentile(bs, 5)), float((bs <= 0).mean())


def skill(lag, ev):
    """walk-forward forecasts for all bars; returns panel with predictions and per-year table."""
    P = panel(lag); names = {**MODELS, **NULLS}; preds = {k: pd.Series(np.nan, index=P.index) for k in names}; evp = {k: pd.Series(np.nan, index=ev.index) for k in names}
    mev = {k: pd.Series(np.nan, index=ev.index) for k in names}  # median forecast of the training trades (scale m of the volatility factor)
    key = pd.MultiIndex.from_arrays([P.asset, P.i]); pos = pd.Series(np.arange(len(P)), index=key); ep = pos.reindex(list(zip(ev.asset, ev.i_in))).values
    edges = list(pd.date_range("2021-01-01", "2026-12-31", freq="YS")) + [pd.Timestamp("2027-01-01")]
    for t0, t1 in zip(edges[:-1], edges[1:]):
        te = (P.t >= t0.to_datetime64()) & (P.t < t1.to_datetime64()); et = ((ev.t_in >= t0.to_datetime64()) & (ev.t_in < t1.to_datetime64())).values
        trm = (ev.t_out + EMBARGO < t0.to_datetime64()).values
        for k, cols in names.items():
            f = fit_block(P, cols, t0)
            if f is None: continue
            ok = te & P[cols].notna().all(axis=1); preds[k][ok[ok].index] = f(P.loc[ok, cols].values)
            Xe = P.iloc[ep[et]][cols]; okx = Xe.notna().all(axis=1).values; idx = ev.index[et][okx]; evp[k][idx] = f(Xe.values[okx])
            Xt = P.iloc[ep[trm]][cols]; okt = Xt.notna().all(axis=1).values
            if okt.sum() > 50: mev[k][ev.index[et]] = float(np.median(f(Xt.values[okt])))
    for k in names: P["p_" + k] = preds[k]
    for k in names: ev[f"f{lag}_{k}"] = evp[k].values; ev[f"m{lag}_{k}"] = mev[k].values
    return P


def table(P, lag, ev):
    rows = []; ok = P[[f"p_{k}" for k in MODELS] + [f"p_{k}" for k in NULLS] + ["y"]].notna().all(axis=1) & (P.t >= pd.Timestamp("2021-01-01").to_datetime64()); Q_ = P[ok]
    best_ew = min(["ew6", "ew18", "ew60", "ew180"], key=lambda k: ((Q_["p_" + k] - Q_.y) ** 2).mean()); out = dict(lag=lag, n_bars=int(ok.sum()), best_ewma=best_ew, rows={})
    wk = Q_.t.dt.to_period("W").astype(str).values; e0 = (Q_["p_" + best_ew] - Q_.y).values
    evk = pd.MultiIndex.from_arrays([Q_.asset, Q_.i]); isev = evk.isin(list(zip(ev.asset, ev.i_in)))
    for k in list(MODELS) + list(NULLS):
        e = (Q_["p_" + k] - Q_.y).values; mse = float((e ** 2).mean()); ic = float(spearmanr(Q_["p_" + k], Q_.y)[0]); ic_ev = float(spearmanr(Q_["p_" + k][isev], Q_.y[isev])[0])
        row = dict(mse=mse, ic=ic, ic_events=ic_ev, mse_events=float((e[isev] ** 2).mean()), skill_vs_ewma=float(1 - mse / (e0 ** 2).mean()))
        if k not in NULLS: row["boot5_dmse_vs_ewma"], row["p_dmse"] = week_boot(wk, e0 ** 2 - e ** 2)
        out["rows"][k] = row
    out["n_events_bars"] = int(isev.sum()); return out


def main():
    ev = build_events(True); ev["sigma"] = [sigma_at(a, i) for a, i in zip(ev.asset, ev.i_in)]
    out = dict(forecast={}); Ps = {}
    for lag in (0, 1):
        Ps[lag] = skill(lag, ev); out["forecast"][f"lag{lag}"] = table(Ps[lag], lag, ev); print("lag", lag, json.dumps(out["forecast"][f"lag{lag}"], default=float)[:1800], flush=True)
    P0 = Ps[0]; yy = P0.set_index(["asset", "i"])["y"]; ev["y_true"] = yy.reindex(list(zip(ev.asset, ev.i_in))).values
    p, base = walk_p(ev, "logit"); mk = p.notna(); sc = {k: ev[f"f0_{k}"] for k in list(MODELS) + ["ew18", "ew60"]}
    ok = mk & ev["y_true"].notna() & pd.concat([ev[f"f0_{k}"].notna() & ev[f"m0_{k}"].notna() for k in list(MODELS) + ["ew18", "ew60"]], axis=1).all(axis=1)
    t = ev[ok].copy().reset_index(drop=True); pp, bb = p[ok].values, base[ok].values; n = len(t); ret = t.ret.values
    ex = pd.read_csv(f"{R}/exec_cost_trades.csv", parse_dates=["t_in"]).drop_duplicates(["asset", "i_in"]).set_index(["asset", "i_in"]); e = ex.reindex(list(zip(t.asset, t.i_in))).reset_index(drop=True)
    sp_in, sp_out = e.in_spread.fillna(e.in_spread.median()).values / 2, e.out_spread.fillna(e.out_spread.median()).values / 2
    la_in, la_out = np.maximum(e.in_lat5.fillna(e.in_lat5.median()).values, -0.01), np.maximum(e.out_lat5.fillna(e.out_lat5.median()).values, -0.01)
    sd, adv = e.sigma_day.fillna(e.sigma_day.median()).values, e.adv.fillna(e.adv.median()).values
    wm = np.clip(pp / bb, 0, 2); wv0 = vol_weights(ev, t); W = {"model": wm / wm.mean(), "vol_frozen": wv0 / wv0.mean(), "both_frozen": wm * wv0 / (wm * wv0).mean()}
    # oracle: realised future volatility; m = median of the earlier closed trades' realised volatility
    wo = np.full(n, np.nan)
    for y in sorted(t.t_in.dt.year.unique()):
        t0 = pd.Timestamp(f"{y}-01-01"); trm = ev[(ev.t_out + EMBARGO < t0.to_datetime64()) & ev.y_true.notna()]; te = (t.t_in.dt.year == y).values
        wo[te] = np.clip(np.exp(trm.y_true.median()) / np.exp(t.y_true[te].values), 0, 2)
    W["both_oracle"] = wm * wo / (wm * wo).mean(); W["vol_oracle"] = wo / np.nanmean(wo)
    for k in list(MODELS) + ["ew18", "ew60"]:
        s = np.exp(t[f"f0_{k}"].values); m_ = np.exp(t[f"m0_{k}"].values); wk_ = np.clip(m_ / s, 0, 2); W[f"vol_{k}"] = wk_ / wk_.mean(); W[f"both_{k}"] = wm * wk_ / (wm * wk_).mean()
    res = dict(n=n, rows={}, spearman_future_vol_ret=float(spearmanr(t.y_true, ret)[0]), spearman_forecast_ret=float(spearmanr(t.f0_har_range, ret)[0]), spearman_sigma100_ret=float(spearmanr(t.sigma, ret)[0])); wref = W["both_frozen"]; z = np.ones(n); tt = t.t_in.dt.to_period("W").astype(str).values
    for k, w in {"equal": z, **W}.items():
        r0 = stats(port_w(t, w)); gain = ((w - w.mean()) * ret).sum() / n; b5, pw = wk_gain(t, w) if k != "equal" else (np.nan, np.nan)
        row = dict(sharpe=r0["sharpe"], ann=r0["ann"], dd=r0["maxdd"], gain_per_trade=float(gain), boot5=b5, p_week=pw, p_shuffle=shuffle_p(w, ret, 1500) if k != "equal" else np.nan, corr_with_frozen_vol=float(np.corrcoef(w, wref)[0, 1]))
        if k.startswith("both_") and k != "both_frozen": row["boot5_gain_minus_frozen"], row["p_gain_minus_frozen"] = week_boot(tt, (w - w.mean()) * ret - (wref - wref.mean()) * ret)
        for y_ in (0.5, 1.0):
            imp = y_ * sd * np.sqrt(Q * w / adv); cin = w * (sp_in + la_in) + w * imp; cout = w * (sp_out + la_out) + w * imp; rc = stats(port_x(t, w, cin, cout)); row[f"sharpe_cost_Y{y_}"] = rc["sharpe"]
        res["rows"][k] = row; print(k, {a: round(float(b), 3) for a, b in row.items()}, flush=True)
    out["sizing"] = res; json.dump(out, open(f"{R}/volforecast.json", "w"), indent=1, default=float)
    yrs = []
    for y, g in t.assign(**{f"w_{k}": w for k, w in W.items()}).groupby(t.t_in.dt.year):
        row = dict(year=int(y), n=len(g))
        for k in ("both_frozen", "both_full", "both_har", "both_oracle"): w = g[f"w_{k}"].values; row[f"gain_{k}"] = float(((w - w.mean()) * g.ret.values).sum() / len(g))
        yrs.append(row)
    pd.DataFrame(yrs).to_csv(f"{R}/volforecast_years.csv", index=False); print(pd.DataFrame(yrs).round(4).to_string(index=False))


if __name__ == "__main__":
    main()
