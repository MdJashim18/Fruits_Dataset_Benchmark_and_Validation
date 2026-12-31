import sys
import numpy as np
import pandas as pd

THR = float(sys.argv[1]) if len(sys.argv) > 1 else 0.95
MIN_N = 20

def day(s):
    s = s.astype(str).str[:10].str.replace(":", "-", regex=False)
    return pd.to_datetime(s, errors="coerce").dt.date

cl = pd.read_csv("E:/All_Fruits/gps_clusters.csv")
cl["species"] = cl["path"].str.split("/").str[0]
cl["date"] = day(cl["datetime"])
cl = cl.drop_duplicates(["species", "filename"])

inferred = {}
for (sp, d), g in cl.groupby(["species", "date"]):
    top = g["cluster"].value_counts()
    if len(g) >= MIN_N and top.iloc[0] / len(g) >= THR:
        inferred[(sp, d)] = int(top.index[0])
print("তারিখ থেকে অনুমানযোগ্য (species, date) -> cluster:")
for k, v in sorted(inferred.items(), key=str):
    print(" ", k, "->", v)

files = ["mango_metadata.csv", "lychee_metadata.csv", "jackfruits_metadata.csv"]
md = pd.concat([pd.read_csv(f) for f in files], ignore_index=True)
md = md.merge(
    cl[["species", "filename", "lat", "lon", "cluster"]].rename(columns={"filename": "raw_file"}),
    on=["species", "raw_file"], how="left")
md["date"] = day(md["capture_datetime"])

ok = md["match_quality"].isin(["MATCH", "AMBIGUOUS_CLOSE"])
has = md["cluster"].notna() & ok
md["site_cluster"] = np.nan
md["site_source"] = "unknown"
md.loc[has, "site_cluster"] = md.loc[has, "cluster"]
md.loc[has & (md["match_quality"] == "MATCH"), "site_source"] = "gps"
md.loc[has & (md["match_quality"] == "AMBIGUOUS_CLOSE"), "site_source"] = "gps_ambiguous_match"

inf = pd.Series([inferred.get(k) for k in zip(md["species"], md["date"])], index=md.index)
m = ok & ~has & inf.notna()
md.loc[m, "site_cluster"] = inf[m].astype(float)
md.loc[m, "site_source"] = "date_inferred"

md["site_id"] = md["site_cluster"].map(lambda c: f"Site_{int(c):02d}" if pd.notna(c) else "Unknown")

cols = ["species", "class", "v3_file", "raw_file", "capture_datetime", "device_model",
        "match_quality", "inliers", "site_id", "site_source"]
md[cols].to_csv("image_metadata.csv", index=False)
md[cols + ["lat", "lon"]].to_csv("image_metadata_private.csv", index=False)

print("\nmoট ছবি:", len(md))
print(pd.crosstab(md["species"], md["site_source"], margins=True))
print("\nতারিখ পার্স হয়নি:", md.loc[ok, "date"].isna().sum())