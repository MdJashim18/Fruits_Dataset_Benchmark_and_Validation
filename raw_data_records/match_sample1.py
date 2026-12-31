import os, sys, random, pickle
import cv2, numpy as np
from PIL import Image

V3, RAW = sys.argv[1], sys.argv[2]
NQ = int(sys.argv[3]) if len(sys.argv) > 3 else 20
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
        pts = np.float32([k.pt for k in kp])
        return pts, des.astype(np.float32)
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

jp = (".jpg", ".jpeg")
raw = sorted(f for f in os.listdir(RAW) if f.lower().endswith(jp))
v3 = sorted(f for f in os.listdir(V3) if f.lower().endswith(jp))
print("raw:", len(raw), "| v3:", len(v3))

cache = "raw_cache_" + os.path.basename(RAW.rstrip("/\\")) + ".pkl"
if os.path.exists(cache):
    with open(cache, "rb") as fh:
        rf, bad = pickle.load(fh)
    print("cache loaded:", len(rf))
else:
    rf, bad = {}, []
    for i, f in enumerate(raw, 1):
        r = feats(os.path.join(RAW, f), 800)
        if r is None:
            bad.append(f)
        else:
            rf[f] = r
        if i % 500 == 0:
            print("raw features", i, flush=True)
    with open(cache, "wb") as fh:
        pickle.dump((rf, bad), fh)
print("unreadable raw files:", len(bad), bad[:10])

names = list(rf)
random.seed(1)
ok = 0
for q in random.sample(v3, min(NQ, len(v3))):
    qf = feats(os.path.join(V3, q), 800)
    if qf is None:
        print(q, "-> unreadable")
        continue
    sc = sorted(((score(qf, rf[f]), f) for f in names), reverse=True)
    (s1, f1), (s2, _) = sc[0], sc[1]
    good = s1 >= 20 and s1 >= 2 * max(s2, 1)
    ok += good
    print(f"{q} -> {f1} | inliers {s1} (2nd {s2}) | {'MATCH' if good else 'UNSURE'}", flush=True)
print(f"Matched {ok}/{min(NQ, len(v3))}")