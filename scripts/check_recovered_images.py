from pathlib import Path
import hashlib
import numpy as np
import pandas as pd
from PIL import Image, ImageFile

ROOT = Path(__file__).resolve().parent
LIST = ROOT / "recovered_files.txt"
OUT = ROOT / "recovery_check.csv"

STD_LUM = [16,11,10,16,24,40,51,61,12,12,14,19,26,58,60,55,
           14,13,16,24,40,57,69,56,14,17,22,29,51,87,80,62,
           18,22,37,56,68,109,103,77,24,35,55,64,81,104,113,92,
           49,64,78,87,103,121,120,101,72,92,95,98,112,100,103,99]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def est_quality(im):
    q = getattr(im, "quantization", None)
    if not q or 0 not in q:
        return None
    scale = 100.0 * np.mean(list(q[0])) / np.mean(STD_LUM)
    quality = (200 - scale) / 2 if scale <= 100 else 5000 / scale
    return round(float(np.clip(quality, 1, 100)), 1)


def bottom_flat_fraction(arr):
    flat = arr.std(axis=(1, 2)) < 3
    n = 0
    for v in flat[::-1]:
        if not v:
            break
        n += 1
    return n / len(flat)


if not LIST.exists():
    raise FileNotFoundError(f"Create this file first (one relative_path per line): {LIST}")
if OUT.exists():
    raise FileExistsError(f"Output already exists, rename or move it first: {OUT}")

# ---- snapshot of existing files (before) ----
protected = [p for p in ROOT.glob("*.csv")] + [LIST]
hash_before = {p.name: sha256(p) for p in protected}

paths = [l.strip() for l in LIST.read_text(encoding="utf-8").splitlines() if l.strip()]
img_before = {}
for rel in paths:
    p = ROOT / rel
    if p.exists():
        s = p.stat()
        img_before[rel] = (s.st_size, s.st_mtime_ns)

print("Protected files hashed:", len(hash_before))
print("Recovered paths listed:", len(paths))

rows = []
for rel in paths:
    path = ROOT / rel
    r = {"relative_path": rel, "exists": path.exists()}
    if not path.exists():
        rows.append(r)
        continue

    data = path.read_bytes()
    r["file_size_kb"] = round(len(data) / 1024, 1)
    r["has_eoi_marker"] = data.rstrip(b"\x00").endswith(b"\xff\xd9")

    ImageFile.LOAD_TRUNCATED_IMAGES = False
    try:
        with Image.open(path) as im:
            im.load()
        r["strict_decode_error"] = False
    except Exception as e:
        r["strict_decode_error"] = True
        r["error"] = str(e)[:80]

    ImageFile.LOAD_TRUNCATED_IMAGES = True
    try:
        with Image.open(path) as im:
            r["width"], r["height"] = im.size
            r["jpeg_quality_est"] = est_quality(im)
            arr = np.asarray(im.convert("RGB"), dtype=np.float32)
        r["bottom_flat_fraction"] = round(bottom_flat_fraction(arr), 4)
        grey = (np.abs(arr - 128) <= 3).all(axis=2)
        r["grey_pixel_fraction"] = round(float(grey.mean()), 4)
    except Exception as e:
        r["decode_failed"] = True
        r["error"] = str(e)[:80]
    rows.append(r)

df = pd.DataFrame(rows)

defaults = {
    "strict_decode_error": False,
    "decode_failed": False,
    "has_eoi_marker": False,
    "bottom_flat_fraction": 0.0,
    "grey_pixel_fraction": 0.0,
}
for col, val in defaults.items():
    if col not in df.columns:
        df[col] = val
    df[col] = df[col].fillna(val)
for col in ["strict_decode_error", "decode_failed", "has_eoi_marker"]:
    df[col] = df[col].astype(bool)
for col in ["jpeg_quality_est", "width", "height", "file_size_kb", "error"]:
    if col not in df.columns:
        df[col] = np.nan

df["suspect"] = (
    ~df["exists"]
    | df["strict_decode_error"]
    | df["decode_failed"]
    | ~df["has_eoi_marker"]
    | (df["bottom_flat_fraction"] > 0.02)
    | (df["grey_pixel_fraction"] > 0.05)
)

df.to_csv(OUT, index=False, encoding="utf-8")

# ---- verify nothing else changed (after) ----
hash_after = {p.name: sha256(p) for p in protected}
assert hash_before == hash_after, "A protected metadata file changed!"

csv_names_after = {p.name for p in ROOT.glob("*.csv")}
assert csv_names_after == set(hash_before) | {OUT.name}, "Unexpected CSV files appeared or disappeared"

for rel, sig in img_before.items():
    s = (ROOT / rel).stat()
    assert (s.st_size, s.st_mtime_ns) == sig, f"Image changed: {rel}"

print("\nchecked:", len(df))
print("missing files:", int((~df["exists"]).sum()))
print("suspect:", int(df["suspect"].sum()))
print(df["jpeg_quality_est"].describe())

print("\nExisting metadata files unchanged: PASS")
print("Recovered images unchanged: PASS")
print("New file created:", OUT.name)