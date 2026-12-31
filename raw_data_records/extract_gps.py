import os
import sys
import pandas as pd
from PIL import Image

root = sys.argv[1] if len(sys.argv) > 1 else "E:/All_Fruits"


def to_deg(v, ref):
    d = float(v[0]) + float(v[1]) / 60 + float(v[2]) / 3600
    return -d if ref in ("S", "W") else d


rows = []
for dp, _, files in os.walk(root):
    for f in files:
        if not f.lower().endswith((".jpg", ".jpeg")):
            continue
        p = os.path.join(dp, f)
        rel = os.path.relpath(p, root).replace("\\", "/")
        lat = lon = dt = model = None
        try:
            ex = Image.open(p).getexif()
            model = ex.get(0x0110)
            sub = ex.get_ifd(0x8769)
            dt = sub.get(0x9003) or ex.get(0x0132)
            g = ex.get_ifd(0x8825)
            if g and 2 in g and 4 in g:
                lat = to_deg(g[2], g.get(1))
                lon = to_deg(g[4], g.get(3))
        except Exception:
            pass
        rows.append({"path": rel, "filename": f, "lat": lat, "lon": lon,
                     "datetime": dt, "model": model})

out = pd.DataFrame(rows)
out.to_csv("raw_gps.csv", index=False)
print("মোট ছবি:", len(out), "| GPS সহ:", out["lat"].notna().sum())
print(out.groupby(out["path"].str.split("/").str[0])["lat"].apply(lambda s: s.notna().sum()))