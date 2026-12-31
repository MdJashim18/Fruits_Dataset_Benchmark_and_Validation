import sys
import pandas as pd

M, RAW, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
MAXMIN = float(sys.argv[4]) if len(sys.argv) > 4 else 10

m = pd.read_csv(M)
r = pd.read_csv(RAW)
r["exif_model"] = r["exif_model"].fillna("").astype(str).str.replace("\x00", "", regex=False).str.strip()
r["ts"] = pd.to_datetime(r["ts_from_name"], errors="coerce")
r = r.drop_duplicates("filename").set_index("filename")

def info(f):
    if isinstance(f, str) and f in r.index:
        x = r.loc[f]
        return x["ts"], x["exif_model"], bool(x["has_gps"]), x["session_id"]
    return pd.NaT, "", False, None

rows = []
for _, x in m.iterrows():
    use, quality = None, x["status"]
    if x["status"] == "MATCH":
        use = x["best_raw"]
    elif x["status"] == "AMBIGUOUS":
        t1, t2 = info(x["best_raw"])[0], info(x["second_raw"])[0]
        if pd.notna(t1) and pd.notna(t2) and abs((t1 - t2).total_seconds()) <= MAXMIN * 60:
            use, quality = x["best_raw"], "AMBIGUOUS_CLOSE"
        else:
            quality = "AMBIGUOUS_FAR"
    ts, model, gps, sess = info(use) if use else (pd.NaT, "", False, None)
    rows.append({
        "species": x["species"], "class": x["class"], "v3_file": x["v3_file"],
        "raw_file": use or "",
        "capture_datetime": ts.isoformat() if pd.notna(ts) else "",
        "device_model": model, "has_gps": gps if use else "",
        "raw_session": sess if sess is not None else "",
        "match_quality": quality, "inliers": x["inliers"],
    })

o = pd.DataFrame(rows)
o.to_csv(OUT, index=False)
print(o["match_quality"].value_counts())
print("with capture date:", (o["capture_datetime"] != "").sum(), "/", len(o))
print("with device model:", (o["device_model"] != "").sum())
print("with GPS:", (o["has_gps"] == True).sum())
print(pd.crosstab(o["class"], o["match_quality"]))