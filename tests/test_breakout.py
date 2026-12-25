"""Breakout events on synthetic bars: no use of future bars, fee arithmetic, no overlap, portfolio curve consistent with the trade return."""
import numpy as np, pandas as pd
import pytest
import core
from run_breakout import breakout_events, ZB, VOLSPIKE

K, H = 12, 24


def synthetic(n=3000, seed=1):
    rng = np.random.default_rng(seed)
    r = rng.standard_t(3, n) * 0.01
    r[rng.choice(n, 120, replace=False)] += 0.05                      # some sharp rises so that breakouts occur
    c = 100 * np.exp(np.cumsum(r)); o = np.r_[100, c[:-1]]
    v = rng.lognormal(0, 0.5, n) * (1 + 3 * (np.abs(r) > 0.04))       # volume spikes with large moves
    t = pd.date_range("2020-01-01", periods=n, freq="4h")
    return pd.DataFrame(dict(open_date=t, open=o, high=np.maximum(o, c) * 1.001, low=np.minimum(o, c) * 0.999, close=c, volume=v))


def events_of(df, name="SYN_TEST", vol=True):
    core._dfs[name] = df.reset_index(drop=True)
    try:
        return breakout_events(name, K, H, vol)
    finally:
        core._dfs.pop(name, None)


@pytest.fixture(scope="module")
def df():
    return synthetic()


def test_enough_events(df):
    assert len(events_of(df)) >= 10


def mutate_from(df, m, price, vol):
    d2 = df.copy()
    for col in ("open", "close", "high", "low"): d2.loc[m:, col] = d2.loc[m:, col] * price
    d2.loc[m:, "volume"] = d2.loc[m:, "volume"] * vol
    return d2


def test_no_future_bars_in_the_decision(df):
    """The decision at bar m uses bars < m only. (a) A crash from each entry bar m on must not remove that entry.
    (b) A jump with a volume spike from a bar m without entry on must not create an entry at or before m."""
    base = events_of(df)
    for m in base.i_in:
        ev2 = events_of(mutate_from(df, m, 0.5, 0.01))
        assert list(base.i_in[base.i_in <= m]) == list(ev2.i_in[ev2.i_in <= m])
    rng = np.random.default_rng(7); free = np.setdiff1d(np.arange(200, len(df) - H - 1), base.i_in)
    for m in rng.choice(free, 60, replace=False):
        ev2 = events_of(mutate_from(df, m, 1.5, 50))
        assert list(base.i_in[base.i_in <= m]) == list(ev2.i_in[ev2.i_in <= m])


def test_truncation_keeps_closed_trades(df):
    base = events_of(df); m = 2000
    ev2 = events_of(df.iloc[:m])
    done = base[base.i_out < m - 1].reset_index(drop=True)
    pd.testing.assert_frame_equal(done, ev2[ev2.i_out < m - 1].reset_index(drop=True))


def test_return_is_open_to_open_with_two_fees(df):
    ev = events_of(df); o = df.open.values
    exp = o[ev.i_out] / o[ev.i_in] * (1 - core.FEE) ** 2 - 1
    np.testing.assert_allclose(ev.ret.values, exp, rtol=0, atol=1e-12)
    assert (ev.i_out - ev.i_in == H).all()


def test_one_position_at_a_time(df):
    ev = events_of(df)
    assert (ev.i_in.values[1:] > ev.i_out.values[:-1]).all()


def test_signal_definition(df):
    """Each entry t: zb[t-1] > ZB, zb[t-2] <= ZB, volume ratio at t-1 > VOLSPIKE, recomputed independently."""
    ev = events_of(df); c = np.log(df.close.values)
    sig = pd.Series(np.diff(c, prepend=np.nan)).rolling(100).std().values
    vr = (df.volume / df.volume.rolling(50).mean()).values
    zb = lambda i: (c[i] - c[i - K]) / (sig[i] * np.sqrt(K))
    for t in ev.i_in:
        assert zb(t - 1) > ZB and not zb(t - 2) > ZB and vr[t - 1] > VOLSPIKE


def test_curve_matches_trade_return(df):
    """core.curve charges the fees by subtraction on the first and last bar: compounded, it equals the trade return to within fee x move."""
    ev = events_of(df); name = "SYN_CURVE"; core._dfs[name] = df.reset_index(drop=True)
    try:
        cv = core.curve(name, ev)
    finally:
        core._dfs.pop(name, None)
    for i, j, r in zip(ev.i_in, ev.i_out, ev.ret):
        g = np.prod(1 + cv.ret.values[i:j]) - 1
        assert abs(g - r) < 2 * core.FEE * (1 + abs(r))
    assert cv.pos.sum() == H * len(ev)
