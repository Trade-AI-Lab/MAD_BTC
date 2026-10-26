"""Drawdown brake for a crypto sleeve (pure copy of the rule in herc_llm research/ghost_brake.py, PREREG [2026-10-21]).

Target share 10 %; at a month end where the sleeve's own drawdown is below -25 % the next month's target is 5 %;
back to 10 % at the first month end where it is above -10 %. Input: monthly simple returns of the sleeve."""

import numpy as np

HIGH, LOW, CUT, REARM = 0.10, 0.05, -0.25, -0.10


def brake_weights(sleeve: np.ndarray) -> np.ndarray:
    """Target share used in each month, decided at the end of the previous month (the first month takes HIGH)."""
    w, out, cur, peak = np.cumprod(1 + sleeve), np.empty(len(sleeve)), HIGH, 1.0
    for t in range(len(sleeve)):
        out[t] = cur
        peak = max(peak, w[t])
        dd = w[t] / peak - 1
        cur = LOW if dd < CUT else HIGH if dd > REARM else cur
    return out
