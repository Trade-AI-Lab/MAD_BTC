"""Point-in-time universe: the coin list of a month uses only bars before that month."""
import pandas as pd
import pytest
from conftest import needs_pit


@needs_pit
def test_eligibility_uses_only_the_past(monkeypatch):
    import run_pit_universe as P
    full = P.eligibility(P.TOPN)
    cut = pd.Timestamp("2023-01-01")
    short = {s: d[d.open_date < cut].reset_index(drop=True) for s, d in P.D.items()}
    short = {s: d for s, d in short.items() if len(d)}
    monkeypatch.setattr(P, "D", short)
    monkeypatch.setattr(P, "MONTHS", pd.period_range("2020-02", "2023-01", freq="M"))
    part = P.eligibility(P.TOPN)
    cols = [c for c in part.columns if c in full.columns]
    pd.testing.assert_frame_equal(part[cols].astype(bool), full.loc[part.index, cols].astype(bool), check_names=False, check_freq=False)
    # coins absent before the cut can never be eligible before it
    assert not full.loc[part.index, [c for c in full.columns if c not in short]].to_numpy().any()


@needs_pit
def test_eligible_counts_at_most_topn():
    import run_pit_universe as P
    el = P.eligibility(P.TOPN)
    assert (el.sum(axis=1) <= P.TOPN).all() and el.sum(axis=1).iloc[-1] == P.TOPN
