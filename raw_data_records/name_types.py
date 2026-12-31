import os, sys, re
from collections import Counter

ROOT = sys.argv[1]
c, per_class = Counter(), Counter()
for dp, _, fs in os.walk(ROOT):
    for f in fs:
        if not f.lower().endswith((".jpg", ".jpeg")):
            continue
        if re.match(r"IMG_?\d{8}", f):
            k = "camera_IMG"
        elif f.lower().startswith("photo_"):
            k = "telegram_photo"
        else:
            k = "other"
        c[k] += 1
        per_class[(os.path.basename(dp), k)] += 1

print(c)
print("\nnon-camera per class:")
for (cl, k), n in sorted(per_class.items()):
    if k != "camera_IMG":
        print(cl, k, n)