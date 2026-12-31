import sys
import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN

path = sys.argv[1] if len(sys.argv) > 1 else "raw_report.csv"
eps_m = float(sys.argv[2]) if len(sys.argv) > 2 else 150

df = pd.read_csv(path)
print("columns:", list(df.columns))


def find(keys):
    for c in df.columns:
        if any(k in c.lower() for k in keys):
            return c
    return None


lat = find(["latitude", "lat"])
lon = find(["longitude", "lon", "lng"])
if lat is None or lon is None:
    sys.exit("lat/lon column পাওয়া যায়নি, উপরের column list পাঠান")

g = df.dropna(subset=[lat, lon]).copy()
g = g[(g[lat] != 0) | (g[lon] != 0)]
print("GPS সহ raw ছবি:", len(g), "/", len(df))

coords = np.radians(g[[lat, lon]].values)
db = DBSCAN(eps=eps_m / 6371000.0, min_samples=5, metric="haversine").fit(coords)
g["cluster"] = db.labels_
g.to_csv("gps_clusters.csv", index=False)

datecol = find(["date", "time"])
for c, s in g.groupby("cluster"):
    name = "noise" if c == -1 else f"cluster_{c}"
    line = f"{name}: {len(s)} ছবি, কেন্দ্র {s[lat].mean():.5f}, {s[lon].mean():.5f}"
    if datecol:
        d = s[datecol].astype(str)
        line += f", {d.min()[:10]} থেকে {d.max()[:10]}"
    print(line)