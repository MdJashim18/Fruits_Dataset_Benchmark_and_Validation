from pathlib import Path
import hashlib
import numpy as np
import pandas as pd
from PIL import Image, ImageFile

ImageFile.LOAD_TRUNCATED_IMAGES = True
ROOT = Path(__file__).resolve().parent
SRC = ROOT / "metadata_with_integrity.csv"
OUT = ROOT / "damage_area.csv"
B = 8
assert SRC.exists() and not OUT.exists()


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def block_fractions(path):
    with Image.open(path) as im:
        im.draft("RGB", (im.size[0] // 4, im.size[1] // 4))
        arr = np.asarray(im.convert("RGB"), dtype=np.float32)
    h, w = (arr.shape[0] // B) * B, (arr.shape[1] // B) * B
    blk = arr[:h, :w].reshape(h // B, B, w // B, B, 3)
    std = blk.transpose(0, 2, 1, 3, 4).reshape(h // B, w // B, -1).std(axis=2)
    mean = blk.mean(axis=(1, 3))
    flat = std < 2.5
    grey = flat & (np.abs(mean - 128) <= 6).all(axis=2)
    white = flat & (mean >= 245).all(axis=2)
    black = flat & (mean <= 10).all(axis=2)
    n = flat.size
    return grey.sum() / n, white.sum() / n, black.sum() / n


protected = list(ROOT.glob("*.csv"))
before = {p.name: sha256(p) for p in protected}

meta = pd.read_csv(SRC)
rows = []
for i, rel in enumerate(meta["relative_path"], 1):
    try:
        g, w, k = block_fractions(ROOT / rel)
        rows.append((rel, round(g, 4), round(w, 4), round(k, 4)))
    except Exception as e:
        rows.append((rel, None, None, None))
    if i % 1000 == 0:
        print("processed", i, flush=True)

res = pd.DataFrame(rows, columns=["relative_path", "grey_block_fraction",
                                  "white_block_fraction", "black_block_fraction"])
res.to_csv(OUT, index=False, encoding="utf-8")

after = {p.name: sha256(p) for p in protected}
assert before == after, "A protected CSV changed!"

m = meta[["relative_path", "likely_reencoded", "visual_check"]].merge(
    res, on="relative_path")
print("\nfailed to measure:", int(m["grey_block_fraction"].isna().sum()))
for name, g in m.groupby("likely_reencoded"):
    print("\nlikely_reencoded =", name)
    print(g["grey_block_fraction"].describe(percentiles=[.5, .9, .99]))
print("\nimages with grey_block_fraction > 0.01:")
print((m["grey_block_fraction"] > 0.01).groupby(m["likely_reencoded"]).sum())
print("\nExisting CSV files unchanged: PASS")