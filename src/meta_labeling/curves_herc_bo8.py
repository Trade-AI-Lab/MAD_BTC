"""
Comparison for the reports (descriptive, no new test, nothing refitted): the frozen 8-coin breakout (bo8, results/curves_vs_btc.csv)
against the HERC+PAMR book of the separate quant_crypto repository (4 crypto + 9 xStocks, its deployed object) and BTC buy-and-hold.
quant_crypto is only read, never modified. Two blocks, each on the HERC calendar (business days):
  backtest: HERC walk-forward net daily returns 2021-01-05 -> 2026-07-16 (quant_crypto research/outputs/herc_kraken_robotics_daily_net.csv,
            date d = crypto priced at 00:00 UTC of d); BTC = open of the 00:00 UTC 4h bar of d; bo8 UTC-day returns compounded into the
            first HERC date >= day + 1.
  paper:    HERC paper ledger (quant_crypto paper_trading/ledger_herc_kraken_robotics.csv, portfolio_value, end of day d); BTC = its p_BTC
            column; bo8 UTC-day returns compounded into the first ledger date >= day.
Sharpe: 252-day year, simple returns (the convention of this repository) and log returns (the convention of quant_crypto).
Usage: python curves_herc_bo8.py [QC_ROOT]  -> results/herc_bo8_curves.csv, results/herc_bo8.json
"""
import hashlib, json, os, subprocess, sys
import numpy as np, pandas as pd

OUT = "results"
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
QC = sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/Documents/Git/quant_crypto")
F_BT = f"{QC}/portfolio_management/research/outputs/herc_kraken_robotics_daily_net.csv"
F_PA = f"{QC}/portfolio_management/paper_trading/ledger_herc_kraken_robotics.csv"
PAPER_VALID = "2026-07-14"   # quant_crypto: ledger rows before this date are not valid paper evidence (runner fix)
BO8_FREEZE = json.load(open(f"{OUT}/frozen_breakout.json"))["freeze_ts"]


def stats(r, ann=252):
    r = r.dropna(); eq = (1 + r).cumprod(); lr = np.log1p(r)
    return dict(start=str(r.index[0].date()), end=str(r.index[-1].date()), n=int(len(r)), total=float(eq.iloc[-1] - 1),
                cagr=float(eq.iloc[-1] ** (ann / len(r)) - 1), sharpe=float(r.mean() / r.std() * np.sqrt(ann)),
                sharpe_log=float(lr.mean() / lr.std(ddof=0) * np.sqrt(ann)), maxdd=float((eq / eq.cummax() - 1).min()))


def to_dates(r, dates, shift):
    k = np.searchsorted(dates.values, (r.index + pd.Timedelta(days=shift)).values, side="left")
    ok = k < len(dates); g = pd.Series(r.values[ok], index=dates[k[ok]])
    return (1 + g).groupby(level=0).prod().reindex(dates).fillna(1.0) - 1


def main():
    r8 = pd.read_csv(f"{OUT}/curves_vs_btc.csv", index_col=0, parse_dates=True)["bo8"].fillna(0.0)
    d = pd.read_pickle(f"{ROOT}/data/binance-BTCUSDT-4h.pkl")
    o = pd.Series(d["open"].values, index=pd.to_datetime(d["timestamp_open"], unit="ms")); b0 = o[o.index.hour == 0]; b0.index = b0.index.normalize()
    # backtest block
    H = pd.read_csv(F_BT, index_col=0, parse_dates=True)["net_pr"] - 1
    dates = pd.DatetimeIndex([H.index[0] - pd.offsets.BDay(1)]).append(H.index)
    btc = b0.reindex(dates, method="ffill").pct_change().iloc[1:]
    bo = to_dates(r8[r8.index >= dates[0]], dates, 1).iloc[1:]
    A = pd.DataFrame({"herc": H, "bo8": bo, "btc": btc}); A.insert(0, "block", "backtest")
    # paper block
    L = pd.read_csv(F_PA, parse_dates=["date"]).set_index("date")
    P = pd.DataFrame({"herc": L["portfolio_value"].pct_change(), "bo8": to_dates(r8[r8.index > L.index[0]], L.index, 0), "btc": L["p_BTC"].pct_change()}).iloc[1:]
    P.insert(0, "block", "paper")
    C = pd.concat([A, P]); C.index.name = "date"; C.to_csv(f"{OUT}/herc_bo8_curves.csv")
    fr = pd.Timestamp(BO8_FREEZE).ceil("D")
    out = {"sources": {os.path.relpath(f, QC): hashlib.sha256(open(f, "rb").read()).hexdigest() for f in (F_BT, F_PA)},
           "quant_crypto_commit": subprocess.run(["git", "-C", QC, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip(),
           "paper_valid_from": PAPER_VALID, "bo8_freeze": BO8_FREEZE}
    for blk, X in (("backtest", A), ("paper", P), ("paper_valid", P[P.index >= PAPER_VALID]), ("paper_after_bo8_freeze", P[P.index >= fr])):
        out[blk] = {k: stats(X[k]) for k in ("herc", "bo8", "btc")}
        out[blk]["corr_herc_bo8"] = float(X.herc.corr(X.bo8)); out[blk]["corr_herc_btc"] = float(X.herc.corr(X.btc))
    json.dump(out, open(f"{OUT}/herc_bo8.json", "w"), indent=1)
    for blk in ("backtest", "paper", "paper_valid", "paper_after_bo8_freeze"):
        print(blk, {k: {m: round(out[blk][k][m], 3) for m in ("total", "cagr", "sharpe", "sharpe_log", "maxdd")} for k in ("herc", "bo8", "btc")},
              "corr h-b8 %.2f h-btc %.2f" % (out[blk]["corr_herc_bo8"], out[blk]["corr_herc_btc"]))


if __name__ == "__main__":
    main()
