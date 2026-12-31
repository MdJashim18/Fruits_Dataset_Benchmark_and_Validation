from pathlib import Path
import hashlib
import numpy as np
import pandas as pd
from PIL import Image, ImageFile, JpegImagePlugin

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "metadata_with_benchmark.csv"
OUT = ROOT / "recovery_scan_all.csv"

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


def est_quality(q):
    if not q or 0 not in q:
        return None
    scale = 100.0 * np.mean(list(q[0])) / np.mean(STD_LUM)
    quality = (200 - scale) / 2 if scale <= 100 else 5000 / scale
    return round(float(np.clip(quality, 1, 100)), 1)


def qsig(q):
    if not q:
        return None
    text = repr(sorted((k, list(v)) for k, v in q.items()))
    return hashlib.md5(text.encode()).hexdigest()[:8]


def bottom_flat_fraction(arr):
    flat = arr.std(axis=(1, 2)) < 3
    n = 0
    for v in flat[::-1]:
        if not v:
            break
        n += 1
    return n / len(flat)


if not SRC.exists():
    raise FileNotFoundError(SRC)
if OUT.exists():
    raise FileExistsError(f"Rename or move first: {OUT}")

protected = list(ROOT.glob("*.csv"))
hash_before = {p.name: sha256(p) for p in protected}

paths = pd.read_csv(SRC)["relative_path"].tolist()
img_before = {}
for rel in paths:
    p = ROOT / rel
    if p.exists():
        s = p.stat()
        img_before[rel] = (s.st_size, s.st_mtime_ns)

ImageFile.LOAD_TRUNCATED_IMAGES = True
rows = []
for i, rel in enumerate(paths, 1):
    path = ROOT / rel
    r = {"relative_path": rel, "exists": path.exists()}
    if path.exists():
        try:
            data_tail = path.read_bytes()[-4:]
            r["has_eoi_marker"] = data_tail.rstrip(b"\x00").endswith(b"\xff\xd9")
            with Image.open(path) as im:
                r["width"], r["height"] = im.size
                q = getattr(im, "quantization", None)
                r["jpeg_quality_est"] = est_quality(q)
                r["qtable_sig"] = qsig(q)
                r["subsampling"] = JpegImagePlugin.get_sampling(im)
                r["progressive"] = bool(im.info.get("progressive", 0))
                r["has_exif"] = "exif" in im.info
                im.draft("RGB", (im.size[0] // 4, im.size[1] // 4))
                arr = np.asarray(im.convert("RGB"), dtype=np.float32)
            r["bottom_flat_fraction"] = round(bottom_flat_fraction(arr), 4)
            r["grey_pixel_fraction"] = round(
                float((np.abs(arr - 128) <= 3).all(axis=2).mean()), 4)
        except Exception as e:
            r["decode_failed"] = True
            r["error"] = str(e)[:80]
    rows.append(r)
    if i % 1000 == 0:
        print("processed", i, "of", len(paths), flush=True)

df = pd.DataFrame(rows)
for col, val in {"decode_failed": False, "has_eoi_marker": False,
                 "bottom_flat_fraction": 0.0, "grey_pixel_fraction": 0.0}.items():
    if col not in df.columns:
        df[col] = val
    df[col] = df[col].fillna(val)
for col in ["decode_failed", "has_eoi_marker"]:
    df[col] = df[col].astype(bool)

df["flat_suspect"] = (df["bottom_flat_fraction"] > 0.02) | (df["grey_pixel_fraction"] > 0.05)
df.to_csv(OUT, index=False, encoding="utf-8")

hash_after = {p.name: sha256(p) for p in protected}
assert hash_before == hash_after, "A protected CSV changed!"
assert {p.name for p in ROOT.glob("*.csv")} == set(hash_before) | {OUT.name}
for rel, sig in img_before.items():
    s = (ROOT / rel).stat()
    assert (s.st_size, s.st_mtime_ns) == sig, f"Image changed: {rel}"

print("\nscanned:", len(df))
print("missing:", int((~df["exists"]).sum()), "| decode_failed:", int(df["decode_failed"].sum()))
print("flat_suspect:", int(df["flat_suspect"].sum()))
print("\nTop quantization-table signatures:")
print(df["qtable_sig"].value_counts().head(10))
print("\nquality estimate by top signatures:")
top = df["qtable_sig"].value_counts().head(5).index
print(df[df["qtable_sig"].isin(top)].groupby("qtable_sig")["jpeg_quality_est"].agg(["count", "min", "max"]))
print("\nhas_exif:", int(df["has_exif"].sum()) if "has_exif" in df else "n/a")
print("\nExisting CSV files unchanged: PASS")
print("Images unchanged: PASS")