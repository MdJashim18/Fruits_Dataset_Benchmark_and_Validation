import os, sys, csv, re
from datetime import datetime
from collections import Counter
from PIL import Image
from PIL.ExifTags import TAGS

ROOT = sys.argv[1]
GAP = int(sys.argv[2]) if len(sys.argv) > 2 else 600
pat = re.compile(r"^IMG_?(20\d{2})(\d{2})(\d{2})_?(\d{2})(\d{2})(\d{2})")

rows = []
for dp, _, fs in os.walk(ROOT):
    for f in fs:
        if not f.lower().endswith((".jpg", ".jpeg")):
            continue
        p = os.path.join(dp, f)
        m = pat.match(f)
        ts = None
        if m:
            try:
                ts = datetime(*map(int, m.groups()))
            except ValueError:
                ts = None
        model, dto, gps = "", "", False
        try:
            ex = Image.open(p).getexif()
            d = {TAGS.get(k, k): v for k, v in ex.items()}
            model = str(d.get("Model", "")).strip()
            sub = ex.get_ifd(0x8769)
            dto = str(sub.get(0x9003, d.get("DateTime", "")))
            gps = bool(ex.get_ifd(0x8825))
        except Exception:
            pass
        rel = os.path.relpath(dp, ROOT).split(os.sep)
        rows.append([rel[0] if rel else "", rel[1] if len(rel) > 1 else "",
                     f, ts.isoformat() if ts else "", model, dto, gps])

rows.sort(key=lambda r: (r[3] == "", r[3]))
out, prev, sid = [], None, 0
for r in rows:
    if not r[3]:
        out.append(r + [""])
        continue
    t = datetime.fromisoformat(r[3])
    if prev is None or (t - prev).total_seconds() > GAP:
        sid += 1
    prev = t
    out.append(r + [sid])

with open("raw_report.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["species", "class", "filename", "ts_from_name", "exif_model",
                "exif_datetime", "has_gps", "session_id"])
    w.writerows(out)

print("Images:", len(rows))
print("With name timestamp:", sum(1 for r in rows if r[3]))
print("With EXIF model:", sum(1 for r in rows if r[4]))
print("With GPS:", sum(1 for r in rows if r[6]))
print("Sessions (gap >", GAP, "s):", sid)
print("\nBy date:")
for d, c in sorted(Counter(r[3][:10] for r in rows if r[3]).items()):
    print(d, c)
print("\nModels:", Counter(r[4] for r in rows).most_common(5))