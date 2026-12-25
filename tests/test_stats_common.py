"""stats_common.py gives the same numbers as the copies it replaces (same random generator state)."""
import sys
import numpy as np, pandas as pd
import pytest
import stats_common as S
from core import deflated_sharpe_ratio
from conftest import needs_pit


def trades(n=1500, seed=1):
    g = np.random.default_rng(seed)
    return pd.DataFrame(dict(t_in=pd.date_range("2021-01-01", periods=n, freq="9h"), ret=g.normal(0.01, 0.08, n)))


def test_dsr_matches_core_and_fixes_one_trial():
    for sr in (-0.1, 0.0, 0.05, 0.2):
        for n in (2, 7, 100, 5000):
            for sk, ku in ((0, 3), (-0.8, 9.0)):
                assert S.dsr(sr, n, 400, sk, ku) == pytest.approx(deflated_sharpe_ratio(sr, n, 400, sk, ku), abs=1e-12)
    assert S.dsr(-0.5, 1, 100) == S.psr(-0.5, 100) < 0.01            # the old function returns 1 here
    assert S.expected_max_sr(1, 100) == 0.0 and S.expected_max_sr(100, 100) > S.expected_max_sr(10, 100) > 0


def test_sharpe_and_perf():
    r = pd.Series([0.01, -0.02, 0.03, 0.0, 0.01])
    assert S.sharpe(r) == pytest.approx(r.mean() / r.std())
    assert S.sharpe(r, 2190) == pytest.approx(r.mean() / r.std() * np.sqrt(2190))
    assert np.isnan(S.sharpe([0.01, 0.01, 0.01])) and np.isnan(S.sharpe([0.1, 0.2]))
    p = S.perf(r, 2190)
    assert p["final"] == pytest.approx(np.prod(1 + r)) and p["maxdd"] == pytest.approx(-0.02) and p["in_mkt"] == 0.8


def test_boot_mean_constant_and_coverage():
    e = trades(); np.testing.assert_allclose(S.boot_mean(e.t_in, np.full(len(e), 0.01), B=200), 0.01)
    lo, md, hi = S.boot_mean(e.t_in, e.ret, B=500, rng=np.random.default_rng(2))
    assert lo < e.ret.mean() < hi


@needs_pit
def test_same_numbers_as_run_pit_universe():
    import run_pit_universe as P
    e, v = trades(seed=1), trades(900, seed=2)
    P.rng = np.random.default_rng(7); old = P.boot_mean(e, B=300)
    np.testing.assert_array_equal(S.boot_mean(e.t_in, e.ret, B=300, rng=np.random.default_rng(7)), old)
    P.rng = np.random.default_rng(8); old_q, old_p = P.boot_diff(e, v, B=300)
    new_q, new_p = S.boot_diff(e.t_in, e.ret, v.t_in, v.ret, B=300, rng=np.random.default_rng(8))
    np.testing.assert_array_equal(new_q, old_q); assert new_p == old_p


@needs_pit
def test_same_numbers_as_run_pit_volweight():
    import run_pit_volweight as V
    g = np.random.default_rng(4); ix = pd.date_range("2022-01-01", periods=3000, freq="4h")
    a, b = pd.Series(g.normal(2e-4, 0.01, 3000), ix), pd.Series(g.normal(1e-4, 0.012, 3000), ix)
    V.rng2 = np.random.default_rng(9); old = V.paired_boot(a, b, B=300)
    np.testing.assert_array_equal(S.boot_sharpe_diff(a, b, V.BPY, B=300, rng=np.random.default_rng(9)), old)


@needs_pit
def test_same_numbers_as_run_limit_entry():
    argv = list(sys.argv)
    try:
        import run_limit_entry as L
    finally:
        sys.argv[:] = argv                                             # run_limit_entry sets sys.argv when imported
    e = trades(); b = e.ret.values - 0.001
    L.rng = np.random.default_rng(11); old = L.boot_diff(e, e.ret.values, b, B=300)
    assert S.boot_paired_diff(e.t_in, e.ret.values, b, B=300, rng=np.random.default_rng(11)) == old
