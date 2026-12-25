"""Tools around the forward tests: removal of repeated history rows (update_forward.py) and the data manifest (data_manifest.py)."""
import numpy as np, pandas as pd
import pytest
import data_manifest as M
import update_forward as U


def test_dedupe_keeps_first_and_order(tmp_path):
    f = tmp_path / "frozen_x_history.csv"
    f.write_text("n,mean_net,asof\n0,,2026-12-24\n0,,2026-12-24\n1,-0.0271446737,2026-12-28\n1,-0.0271446737,2026-12-28\n1,-0.0271446737,2027-01-04\n")
    assert U.dedupe_histories([str(f)]) == 2
    assert f.read_text() == "n,mean_net,asof\n0,,2026-12-24\n1,-0.0271446737,2026-12-28\n1,-0.0271446737,2027-01-04\n"   # same score, new as-of: kept
    assert U.dedupe_histories([str(f)]) == 0


def bars(n, start="2026-11-20"):
    t = pd.date_range(start, periods=n, freq="4h")
    return pd.DataFrame(dict(open_date=t, timestamp_open=(t.astype("int64") // 10**6), open=np.arange(n, dtype=float) + 100, close=np.arange(n, dtype=float) + 101, volume=1.0))


@pytest.fixture
def data_dir(tmp_path, monkeypatch):
    monkeypatch.setattr(M, "DATA", str(tmp_path))
    (tmp_path / "perp").mkdir()
    return tmp_path


def test_manifest_ignores_appends_after_cut(data_dir):
    p = data_dir / "perp" / "perp-X-4h.pkl"
    d = bars(200); d.to_pickle(p); e0 = M.entry(str(p))
    assert e0["kind"] == "rows_before_cut" and e0["rows"] == (d.open_date < M.CUT).sum()
    pd.concat([d, bars(50, "2026-12-24")]).to_pickle(p)
    assert M.entry(str(p))["sha"] == e0["sha"]


def test_manifest_detects_a_changed_past_bar(data_dir):
    p = data_dir / "perp" / "perp-X-4h.pkl"
    d = bars(200); d.to_pickle(p); ref = M.build()
    d.loc[10, "close"] *= 1.0001; d.to_pickle(p)
    missing, new, changed = M.check(ref, M.build())
    assert changed == ["perp/perp-X-4h.pkl"] and not missing and not new


def test_manifest_order_of_rows_does_not_matter(data_dir):
    p = data_dir / "perp" / "perp-X-4h.pkl"
    d = bars(100); d.to_pickle(p); s0 = M.entry(str(p))["sha"]
    d.sample(frac=1, random_state=0).to_pickle(p)
    assert M.entry(str(p))["sha"] == s0


def test_manifest_missing_new_and_live(data_dir, monkeypatch):
    a, b = data_dir / "a.csv", data_dir / "perp" / "live.csv"
    a.write_text("x\n1\n"); b.write_text("y\n1\n")
    monkeypatch.setattr(M, "LIVE", ("perp/live.csv",))
    ref = M.build()
    a.unlink(); b.write_text("y\n2\n"); (data_dir / "c.csv").write_text("z\n")
    missing, new, changed = M.check(ref, M.build())
    assert missing == ["a.csv"] and new == ["c.csv"] and changed == []
