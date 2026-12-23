"""
run_newdata.py with the REAL funding rates of the perpetuals charged to the longs (export_perp_funding.py).
A position held in bar i pays every funding settlement with time in [open[i], open[i+1]) : rate x notional (notional taken as 1, additive approximation).
A settlement exactly at the entry open counts, one exactly at the exit open does not (slightly conservative). Settlements missing from the data cost nothing.
Usage: python run_newdata_funding.py <dir with perp-<SYM>-4h.pkl and fund-<SYM>.pkl> [payonly]
`payonly`: pessimistic variant, only positive rates are charged (longs never receive funding); output files get the suffix _fundingpay.
"""
import sys
import run_newdata as R
from core import *
import core
SRC = sys.argv[1]; PAY = len(sys.argv) > 2 and sys.argv[2] == "payonly"
FB = {}
for a in R.A:
    d = df_of(a); f = pd.read_pickle(f"{SRC}/fund-{a[2:]}.pkl"); ot = d["open_date"].values
    idx = np.searchsorted(ot, f.t.values.astype("datetime64[ns]"), side="right") - 1      # bar whose open is <= settlement time
    ok = (idx >= 0) & (idx < len(ot) - 1) | (idx == len(ot) - 1)
    fb = np.zeros(len(d)); np.add.at(fb, idx[ok], np.maximum(f.rate.values[ok], 0) if PAY else f.rate.values[ok]); FB[a] = fb
curve_plain = core.curve


def curve_f(a, sel):
    c = curve_plain(a, sel); c["ret"] = c["ret"] - c["pos"] * FB[a]; return c


build_plain = R.build


def build_f(vol):
    ev, cols = build_plain(vol); ev = ev.copy(); fund = np.zeros(len(ev))
    for k, (a, i, j) in enumerate(zip(ev.asset.values, ev.i_in.values, ev.i_out.values)): fund[k] = FB[a][i:j].sum()
    ev["fund"] = fund; ev["ret"] = ev["ret"] - fund; return ev, cols


R.curve = curve_f; R.build = build_f
if __name__ == "__main__":
    ev, _ = build_f(False); e = ev[ev.t_in >= "2021-01-01"]
    print("green trades since 2021:", len(e), "mean funding per trade %.4f" % e.fund.mean(), "| BTC50 on: %.4f, off: %.4f" % (e[e.btc50 == 1].fund.mean(), e[e.btc50 == 0].fund.mean()))
    print("funding per trade: median %.4f, 5th pct %.4f, 95th pct %.4f; share > 0: %.3f" % (e.fund.median(), e.fund.quantile(.05), e.fund.quantile(.95), (e.fund > 0).mean()))
    print("trades with funding < -2 %%: %d (sum %.2f)" % ((e.fund < -0.02).sum(), e.fund[e.fund < -0.02].sum()))
    R.main("_fundingpay" if PAY else "_funding")
