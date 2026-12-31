import os, re, sys, csv
from collections import Counter
from datetime import date

ROOT = sys.argv[1]
SKIP = {"figures", "jpeg_backup_before_repair", "iaa_sample"}
pat = re.compile(r"(20\d{2})[-_]?(\d{2})[-_]?(\d{2})")
lo, hi = date(2025, 9, 1), date(2026, 6, 30)

rows, kinds = [], Counter()
for sp in sorted(os.listdir(ROOT)):
    sp_path = os.path.join(ROOT, sp)
    if not os.path.isdir(sp_path) or sp in SKIP:
        continue
    for cl in sorted(os.listdir(sp_path)):
        cl_path = os.path.join(sp_path, cl)
        if not os.path.isdir(cl_path):
            continue
        for f in sorted(os.listdir(cl_path)):
            if not f.lower().endswith((".jpg", ".jpeg")):
                continue
            d = ""
            m = pat.search(f)
            if m:
                try:
                    dt = date(int(m[1]), int(m[2]), int(m[3]))
                    if lo <= dt <= hi:
                        d = dt.isoformat()
                except ValueError:
                    pass
            kind = "date_in_name" if d else ("IMG_prefix" if f.upper().startswith("IMG") else "other")
            kinds[kind] += 1
            rows.append([sp, cl, f, d, kind])

with open("filename_dates.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["species", "class_label", "filename", "date_from_name", "kind"])
    w.writerows(rows)

print("Total:", len(rows))
for k, v in kinds.most_common():
    print(f"{k}: {v}")
print("\nSample names:")
for r in rows[::max(1, len(rows) // 20)]:
    print(r[2])