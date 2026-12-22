"""
Make a small, balanced training sample from the full CIC-IDS2017 CSV.

Reads data/raw/combinenew.csv in chunks (it is ~870 MB), maps the original
labels to the 8 NetVision classes, and keeps up to CAP random rows per class.
Writes data/raw/training_sample.csv and data/raw/training_sample_info.txt.
"""
import os, sys, time
import numpy as np
import pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE)
import config

SRC = os.path.join(BASE, "data", "raw", "combinenew.csv")
OUT = os.path.join(BASE, "data", "raw", "training_sample.csv")
INFO = os.path.join(BASE, "data", "raw", "training_sample_info.txt")
CAP = 4000
rng = np.random.default_rng(42)

label_map = {k.strip().lower(): v for k, v in config.LABEL_MAP.items()}
for c in config.CLASS_NAMES:
    label_map[c.lower()] = c

def map_label(x):
    s = str(x).strip()
    key = s.lower().replace("�", "\x96")
    if key in label_map:
        return label_map[key]
    if key.startswith("web attack"):
        return "Web Attack"
    if key.startswith("dos"):
        return "DoS"
    return None

t0 = time.time()
kept = {c: [] for c in config.CLASS_NAMES}
seen_raw = {}
label_col = None
rows = 0
for chunk in pd.read_csv(SRC, chunksize=200_000, low_memory=False, encoding="latin-1"):
    chunk.columns = [c.strip() for c in chunk.columns]
    if label_col is None:
        label_col = "Label" if "Label" in chunk.columns else chunk.columns[-1]
    rows += len(chunk)
    vc = chunk[label_col].astype(str).str.strip().value_counts()
    for k, v in vc.items():
        seen_raw[k] = seen_raw.get(k, 0) + int(v)
    mapped = chunk[label_col].map(map_label)
    chunk = chunk.assign(Label=mapped).dropna(subset=["Label"])
    for cls, grp in chunk.groupby("Label"):
        take = min(len(grp), CAP)
        kept[cls].append(grp.sample(n=take, random_state=int(rng.integers(1e9))))
    print(f"read {rows:,} rows  ({time.time()-t0:.0f}s)", flush=True)

parts = []
for cls, lst in kept.items():
    if not lst:
        continue
    df = pd.concat(lst)
    if len(df) > CAP:
        df = df.sample(n=CAP, random_state=42)
    parts.append(df)
out = pd.concat(parts).sample(frac=1, random_state=42)
out.to_csv(OUT, index=False)

with open(INFO, "w", encoding="utf-8") as f:
    f.write(f"source rows: {rows}\nlabel column: {label_col}\ncolumns: {list(out.columns)}\n\nraw labels:\n")
    for k, v in sorted(seen_raw.items(), key=lambda kv: -kv[1]):
        f.write(f"  {k!r}: {v}\n")
    f.write("\nsample per class:\n")
    for k, v in out["Label"].value_counts().items():
        f.write(f"  {k}: {v}\n")
print("\nDone. Saved", OUT, "with", len(out), "rows")
print(out["Label"].value_counts())
