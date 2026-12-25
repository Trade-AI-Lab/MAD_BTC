"""
Manifest of the data used by the studies and the frozen baselines (data/ is git-ignored, so a new download could change past numbers unseen).
  python data_manifest.py            writes results/data_manifest.csv (one row per file)
  python data_manifest.py --check    compares data/ with the manifest; exit 1 if a past row changed or a file is missing
For a DataFrame with a time column (open_date, timestamp_open or t), the hash covers only the rows before CUT, so the weekly appends of the
forward tests do not change it, but any change to a past bar does. Other files are hashed whole. A file whose content is expected to change
(live exchange lists, logs) is listed with kind 'live' and never compared. New files are reported, not counted as errors.
Hash of a table: sha256 over the column names and the raw bytes of each column (times as int64 ns, numbers as float64, text joined), rows sorted by time.
"""
import os, sys, hashlib
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = HERE[: HERE.find("MAD_BTC") + len("MAD_BTC")]
DATA = f"{ROOT}/data"; OUT = f"{HERE}/results/data_manifest.csv"
CUT = pd.Timestamp("2026-12-15")                       # after the last bar used in the reports (14 December 2026)
SKIP_DIRS = ("zips", "fzips", "forward_logs", "backup_4h", "__pycache__")
LIVE = ("binance/perp_pit_live/exchange_info.csv", "binance/perp_pit_live/ended_done.csv", "binance/perp4h/flat_extended.csv")
TIME_COLS = ("open_date", "timestamp_open", "t")


def times(d):
    for c in TIME_COLS:
        if c in d.columns:
            s = d[c]
            return pd.to_datetime(s, unit="ms") if np.issubdtype(s.dtype, np.integer) else pd.to_datetime(s)
    return None


def table_hash(d):
    h = hashlib.sha256()
    for c in d.columns:
        s = d[c]; h.update(str(c).encode() + b"\x00")
        if np.issubdtype(s.dtype, np.datetime64): b = s.values.astype("datetime64[ns]").astype("int64").tobytes()
        elif np.issubdtype(s.dtype, np.number) or s.dtype == bool: b = s.to_numpy(dtype="float64", na_value=np.nan).tobytes()
        else: b = "\x1f".join(map(str, s.tolist())).encode()
        h.update(b)
    return h.hexdigest()


def file_hash(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for blk in iter(lambda: f.read(1 << 20), b""): h.update(blk)
    return h.hexdigest()


def entry(p):
    rel = os.path.relpath(p, DATA)
    if rel in LIVE: return dict(file=rel, kind="live", rows=np.nan, first="", last="", sha="")
    if p.endswith(".pkl"):
        try: o = pd.read_pickle(p)
        except Exception: o = None
        if isinstance(o, pd.DataFrame):
            t = times(o)
            if t is not None:
                keep = (t < CUT).values; d = o[keep].assign(_t=t[keep].values).sort_values("_t", kind="stable").drop(columns="_t").reset_index(drop=True)
                tt = t[keep]
                return dict(file=rel, kind="rows_before_cut", rows=len(d), first=str(tt.min()) if len(d) else "", last=str(tt.max()) if len(d) else "", sha=table_hash(d))
    return dict(file=rel, kind="whole_file", rows=np.nan, first="", last="", sha=file_hash(p))


def files():
    """real files only: the links of data/ (old paths kept for the frozen code, see README) point into data/binance and are not listed twice"""
    out = []
    for d, dirs, fs in os.walk(DATA):                   # os.walk does not enter linked folders
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
        out += [f"{d}/{f}" for f in fs if not os.path.islink(f"{d}/{f}")]
    return sorted(out)


def build():
    return pd.DataFrame([entry(p) for p in files()])


def check(ref, now):
    r, n = ref.set_index("file"), now.set_index("file")
    missing = [f for f in r.index if f not in n.index]
    new = [f for f in n.index if f not in r.index]
    both = [f for f in r.index if f in n.index and r.loc[f, "kind"] != "live"]
    changed = [f for f in both if r.loc[f, "sha"] != n.loc[f, "sha"]]
    return missing, new, changed


if __name__ == "__main__":
    now = build()
    if "--check" in sys.argv:
        ref = pd.read_csv(OUT, keep_default_na=False)
        missing, new, changed = check(ref, now)
        print(f"data manifest: {len(ref)} files in the manifest, {len(changed)} changed, {len(missing)} missing, {len(new)} new"
              + (f"; changed: {changed[:10]}" if changed else "") + (f"; missing: {missing[:10]}" if missing else ""))
        sys.exit(1 if changed or missing else 0)
    now.to_csv(OUT, index=False)
    print(f"wrote {OUT}: {len(now)} files, " + ", ".join(f"{k} {v}" for k, v in now.kind.value_counts().items()))
