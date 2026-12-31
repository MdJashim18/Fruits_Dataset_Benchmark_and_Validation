import os, sys, csv, random, shutil
from collections import defaultdict

ROOT = sys.argv[1]
N = int(sys.argv[2]) if len(sys.argv) > 2 else 500
SEED = 42
random.seed(SEED)
SKIP = {"figures", "jpeg_backup_before_repair", "iaa_sample"}

items = defaultdict(list)
for sp in sorted(os.listdir(ROOT)):
    sp_path = os.path.join(ROOT, sp)
    if not os.path.isdir(sp_path) or sp in SKIP:
        continue
    for cl in sorted(os.listdir(sp_path)):
        cl_path = os.path.join(sp_path, cl)
        if not os.path.isdir(cl_path):
            continue
        for f in sorted(os.listdir(cl_path)):
            if f.lower().endswith((".jpg", ".jpeg")):
                items[(sp, cl)].append(os.path.join(cl_path, f))

total = sum(len(v) for v in items.values())
chosen = []
for (sp, cl), files in items.items():
    quota = min(len(files), max(5, round(N * len(files) / total)))
    for p in random.sample(files, quota):
        chosen.append((sp, cl, p))

random.shuffle(chosen)
out = os.path.join(ROOT, "iaa_sample")
img_dir = os.path.join(out, "images")
os.makedirs(img_dir, exist_ok=True)

key_rows, tmpl_rows = [], []
for i, (sp, cl, p) in enumerate(chosen, 1):
    img_id = f"IAA_{i:04d}"
    shutil.copy2(p, os.path.join(img_dir, img_id + ".jpg"))
    key_rows.append([img_id, sp, cl, os.path.relpath(p, ROOT)])
    tmpl_rows.append([img_id, sp, ""])

with open(os.path.join(out, "key_SECRET.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["image_id", "species", "original_label", "relative_path"])
    w.writerows(key_rows)
with open(os.path.join(out, "annotator_template.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["image_id", "species", "label"])
    w.writerows(tmpl_rows)
with open(os.path.join(out, "allowed_labels.txt"), "w", encoding="utf-8") as f:
    for (sp, cl) in sorted(items):
        f.write(f"{sp}\t{cl}\n")

print("Sample size:", len(chosen), "| saved in:", out)