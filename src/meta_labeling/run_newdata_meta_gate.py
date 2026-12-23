"""
Does the sizing model only rediscover the BTC > SMA50 gate? On the test trades of run_newdata_meta.py (2022-2026): (1) Sharpe of the fixed gate and of the model sizing,
(2) mean model weight with the gate on and off, (3) gain of the model weights (sum((w - mean w) * ret) / n, week-block bootstrap as in run_newdata_meta_checks.py)
inside the gate-on trades and inside the gate-off trades separately, (4) sizing applied on top of the gate (weight 0 when the gate is off).
Usage: python run_newdata_meta_gate.py <dir with perp-<SYM>-4h.pkl>
"""
from run_newdata_meta_checks import *


def main():
    rows = []
    for rname, vol in (("green", False), ("frozen", True)):
        ev = build_events(vol); ref = nd.build(vol)[0]; g = ref.set_index(["asset", "i_in"])["btc50"]
        ev["btc50"] = [g[(a, i)] for a, i in zip(ev.asset, ev.i_in)]
        for mname in ("logit", "mlp"):
            p, base = walk_p(ev, mname); m = p.notna(); t = ev[m].copy(); pp, bb = p[m].values, base[m].values; on = (t.btc50 == 1).values
            for sname, w in (("prop", np.clip(pp / bb, 0, 2)), ("steep", np.clip(1 + 5 * (pp - bb), 0, 2))):
                r_all = stats(port_w(t, np.ones(len(t)))); r_gate = stats(port_w(t, on.astype(float))); r_w = stats(port_w(t, w)); r_wg = stats(port_w(t, w * on))
                gains = {}
                for lab, sel in (("on", on), ("off", ~on)):
                    ts = t[sel]; ws = w[sel]; b5, pw = wk_gain(ts, ws); gains[lab] = (((ws - ws.mean()) * ts.ret.values).sum() / len(ts), pw)
                rows.append(dict(rule=rname, model=mname, use=sname, n=len(t), share_on=on.mean(), w_on=w[on].mean(), w_off=w[~on].mean(), sharpe_all=r_all["sharpe"], sharpe_gate=r_gate["sharpe"], sharpe_size=r_w["sharpe"],
                                 sharpe_size_gate=r_wg["sharpe"], gain_on=gains["on"][0], p_week_on=gains["on"][1], gain_off=gains["off"][0], p_week_off=gains["off"][1]))
    r = pd.DataFrame(rows); pd.set_option("display.width", 250); print(r.round(3).to_string(index=False)); r.to_csv("results/newdata_meta_gate.csv", index=False)


if __name__ == "__main__":
    main()
