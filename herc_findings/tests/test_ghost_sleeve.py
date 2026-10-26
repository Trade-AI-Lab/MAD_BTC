import numpy as np
import pandas as pd

from ghost_sleeve import COST, hourly_grid, long_flags, monthly, sleeve


def walk(n=3000, seed=0):
    return 100 * np.exp(np.cumsum(np.random.default_rng(seed).normal(0, 0.01, n)))


def test_flag_at_a_bar_never_reads_the_future():
    c = walk()
    full = long_flags(c)
    for t in (500, 1200, 2500):
        assert np.array_equal(long_flags(c[: t + 1])[: t + 1], full[: t + 1])


def test_unfiltered_pair_is_the_hourly_rebalanced_half_half_mean():
    idx = pd.date_range("2020-01-01", periods=400, freq="1h")
    close = pd.DataFrame({"BTC": walk(400, 1), "ETH": walk(400, 2)}, index=idx)
    ctrl = sleeve(close, filtered=False)["sleeve"]
    assert np.allclose(ctrl.iloc[1:], 0.5 * close.pct_change().iloc[1:].sum(axis=1))


def test_sleeve_cost_is_charged_once_per_position_change():
    idx = pd.date_range("2020-01-01", periods=1500, freq="1h")
    close = pd.DataFrame({"BTC": walk(1500, 3), "ETH": walk(1500, 4)}, index=idx)
    s0, s1 = sleeve(close, cost=0.0)["sleeve"], sleeve(close, cost=COST)["sleeve"]
    changes = sum(int(pd.Series(long_flags(close[c].to_numpy())).shift(1, fill_value=False).astype(int).diff().abs().sum()) for c in close)
    assert abs((s0 - s1).sum() - 0.5 * COST * changes) < 0.5 * COST * 2


def test_monthly_compounds_by_utc_month_and_grid_has_no_gaps():
    idx = pd.date_range("2020-01-30", periods=96, freq="1h")
    r = pd.Series(0.001, index=idx)
    m = monthly(r)
    assert m.index[0] == pd.Period("2020-01", "M") and abs((1 + m).prod() - 1.001 ** 96) < 1e-9
    g = hourly_grid(pd.DataFrame({"x": [1.0, 2.0]}, index=pd.to_datetime(["2020-01-01 00:00", "2020-01-01 03:00"])))
    assert len(g) == 4 and g["x"].tolist() == [1.0, 1.0, 1.0, 2.0]
