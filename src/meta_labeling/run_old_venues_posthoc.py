"""Idea 03, POST HOC (written after seeing results/old_venues.json, not pre-registered): the verdict 'confirmed' rests mostly on 2017.
Splits the same trades into 2017 and 2018-2019 and runs the pre-registered S1 / S2 computations on each part; also the median and the mean without
the 5 largest trades. Information only: the verdict of run_old_venues.py is not changed."""
import json, warnings
warnings.filterwarnings("ignore")
import numpy as np, pandas as pd
import run_old_venues as R


def main():
    S = R.load_venues(); ch, ne = R.choice(S); ev = R.events(S, ch); ev["btc50"] = R.btc_gate(S, ev); ev = ev.dropna(subset=["btc50"]).reset_index(drop=True)
    out = {"median_pct": 100 * float(ev.ret.median()), "mean_wo_top5_pct": 100 * float(ev.sort_values("ret").ret.iloc[:-5].mean()), "parts": {}}
    for name, e in (("2017", ev[ev.t_in < "2018-01-01"]), ("2018-2019", ev[ev.t_in >= "2018-01-01"])):
        b = R.boot_mean(e); rnd, tot = R.random_control(S, ch, e); k, v = e[e.btc50 == 1], e[e.btc50 == 0]
        out["parts"][name] = dict(n=len(e), coins=int(e.coin.nunique()), mean_pct=100 * float(e.ret.mean()), boot5=100 * float(b[0]), boot95=100 * float(b[2]),
                                  rand_mean=100 * float(rnd.mean()), rand_p=float((rnd >= e.ret.mean()).mean()), kept=100 * float(k.ret.mean()) if len(k) else None,
                                  blocked=100 * float(v.ret.mean()) if len(v) else None, n_kept=len(k), n_blocked=len(v))
    json.dump(out, open(f"{R.OUT}/old_venues_posthoc.json", "w"), indent=1); print(json.dumps(out, indent=1))


if __name__ == "__main__": main()
