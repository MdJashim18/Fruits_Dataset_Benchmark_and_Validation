import os, sys, csv, time, pickle
from collections import Counter
import cv2, numpy as np
from PIL import Image

V3_ROOT, RAW_ROOT, SPECIES, OUT = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
LIMIT = int(sys.argv[5]) if len(sys.argv) > 5 else 0
JP = (".jpg", ".jpeg")
sift = cv2.SIFT_create(nfeatures=500)
bf = cv2.BFMatcher(cv2.NORM_L2)

def feats(path, side):
    try:
        im = Image.open(path)
        im.draft("RGB", (side, side))
        im = im.convert("L")
        im.thumbnail((side, side))
        kp, des = sift.detectAndCompute(np.array(im), None)
        if des is None or len(kp) < 2:
            return None
        return np.float32([k.pt for k in kp]), des.astype(np.float32)
    except Exception:
        return None

def score(q, r):
    (pq, dq), (pr, dr) = q, r
    good = [m for m in bf.knnMatch(dq, dr, k=2)
            if len(m) == 2 and m[0].distance < 0.75 * m[1].distance]
    if len(good) < 8:
        return 0
    src = np.float32([pq[m[0].queryIdx] for m in good]).reshape(-1, 1, 2)
    dst = np.float32([pr[m[0].trainIdx] for m in good]).reshape(-1, 1, 2)
    _, mask = cv2.findHomography(src, dst, cv2.RANSAC, 5.0)
    return int(mask.sum()) if mask is not None else 0

raw_dir = os.path.join(RAW_ROOT, SPECIES)
raw_files = []
for dp, _, fs in os.walk(raw_dir):
    for f in sorted(fs):
        if f.lower().endswith(JP):
            raw_files.append((f, os.path.join(dp, f)))
print("raw files:", len(raw_files), flush=True)

cache = f"raw_cache_{SPECIES}.pkl"
if os.path.exists(cache):
    with open(cache, "rb") as fh:
        rf, bad = pickle.load(fh)
    print("cache loaded:", len(rf), flush=True)
else:
    rf, bad = {}, []
    t0 = time.time()
    for i, (f, p) in enumerate(raw_files, 1):
        r = feats(p, 800)
        if r is None:
            bad.append(f)
        else:
            rf[f] = r
        if i % 500 == 0:
            print(f"raw features {i}/{len(raw_files)}  {time.time() - t0:.0f}s", flush=True)
    with open(cache, "wb") as fh:
        pickle.dump((rf, bad), fh)
print("unreadable raw files:", len(bad), bad[:10], flush=True)

names = list(rf)
t0 = time.time()
flann = cv2.FlannBasedMatcher(dict(algorithm=1, trees=4), dict(checks=32))
flann.add([rf[n][1] for n in names])
flann.train()
print(f"index built in {time.time() - t0:.0f}s", flush=True)

v3_dir = os.path.join(V3_ROOT, SPECIES)
v3 = []
for cl in sorted(os.listdir(v3_dir)):
    cp = os.path.join(v3_dir, cl)
    if os.path.isdir(cp):
        for f in sorted(os.listdir(cp)):
            if f.lower().endswith(JP):
                v3.append((cl, f, os.path.join(cp, f)))
if LIMIT:
    step = max(1, len(v3) // LIMIT)
    v3 = v3[::step][:LIMIT]
print("V3 images to match:", len(v3), flush=True)

t0 = time.time()
with open(OUT, "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["species", "class", "v3_file", "best_raw", "inliers",
                "second_raw", "second_inliers", "status"])
    for i, (cl, f, p) in enumerate(v3, 1):
        qf = feats(p, 800)
        if qf is None:
            w.writerow([SPECIES, cl, f, "", 0, "", 0, "UNREADABLE"])
            continue
        votes = Counter(m.imgIdx for m in flann.match(qf[1]))
        cand = [names[j] for j, _ in votes.most_common(5)]
        sc = sorted(((score(qf, rf[n]), n) for n in cand), reverse=True)
        s1, f1 = sc[0]
        s2, f2 = sc[1] if len(sc) > 1 else (0, "")
        if s1 >= 20 and s1 >= 2 * max(s2, 1):
            st = "MATCH"
        elif s1 >= 30:
            st = "AMBIGUOUS"
        else:
            st = "NONE"
        w.writerow([SPECIES, cl, f, f1, s1, f2, s2, st])
        fh.flush()
        if i % 100 == 0:
            print(f"{i}/{len(v3)}  {(time.time() - t0) / i:.2f}s per image", flush=True)
print("done")