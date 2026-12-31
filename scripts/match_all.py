import os, sys, csv, time, pickle
from collections import Counter
import cv2, numpy as np
from PIL import Image

V3, RAW, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
LIMIT = int(sys.argv[4]) if len(sys.argv) > 4 else 0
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

cache = "raw_cache_" + os.path.basename(RAW.rstrip("/\\")) + ".pkl"
with open(cache, "rb") as fh:
    rf, bad = pickle.load(fh)
names = list(rf)
print("raw features:", len(names), flush=True)

t0 = time.time()
flann = cv2.FlannBasedMatcher(dict(algorithm=1, trees=4), dict(checks=32))
flann.add([rf[n][1] for n in names])
flann.train()
print(f"index built in {time.time() - t0:.0f}s", flush=True)

v3 = sorted(f for f in os.listdir(V3) if f.lower().endswith((".jpg", ".jpeg")))
if LIMIT:
    v3 = v3[:LIMIT]

t0 = time.time()
with open(OUT, "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["v3_file", "best_raw", "inliers", "second_raw", "second_inliers", "status"])
    for i, q in enumerate(v3, 1):
        qf = feats(os.path.join(V3, q), 800)
        if qf is None:
            w.writerow([q, "", 0, "", 0, "UNREADABLE"])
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
        w.writerow([q, f1, s1, f2, s2, st])
        fh.flush()
        if i % 50 == 0:
            print(f"{i}/{len(v3)}  {(time.time() - t0) / i:.2f}s per image", flush=True)
print("done")