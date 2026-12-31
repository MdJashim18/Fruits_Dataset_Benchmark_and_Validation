"""
Inter-annotator agreement (IAA) workflow for the All_Fruits dataset (V3).

Step 1  python iaa_workflow.py sample   --meta All_Fruits/metadata.csv
        -> iaa_subset_key.csv   (filename + original label; keep private)
        -> iaa_sheet_blank.csv  (filename + path only; give a copy to each annotator)
Step 2  Each annotator fills the 'label' column in their own copy, e.g.
        iaa_sheet_A1.csv, iaa_sheet_A2.csv, ... (without seeing the folder name).
        Note: copy the sampled images into one flat folder first, so the class
        folder name does not reveal the label.
Step 3  python iaa_workflow.py score --sheets iaa_sheet_A1.csv iaa_sheet_A2.csv ...
        -> prints Fleiss' kappa, pairwise Cohen's kappa, kappa vs final label,
           per-class agreement; writes iaa_disagreements.csv
"""
import argparse, itertools, shutil, os
import pandas as pd
from sklearn.metrics import cohen_kappa_score
from statsmodels.stats.inter_rater import aggregate_raters, fleiss_kappa

def sample(meta, frac=0.10, min_full=30, seed=42, image_root=None):
    df = pd.read_csv(meta)
    parts = []
    for (sp, cl), g in df.groupby(["species", "class_label"]):
        # rare classes: take every image; others: stratified fraction (at least min_full)
        n = len(g) if len(g) < min_full else max(min_full, round(frac * len(g)))
        parts.append(g.sample(n=n, random_state=seed))
    sub = pd.concat(parts).sample(frac=1, random_state=seed).reset_index(drop=True)
    sub["iaa_id"] = [f"IAA_{i:05d}" for i in range(len(sub))]
    sub[["iaa_id", "filename", "species", "class_label", "relative_path"]].to_csv("iaa_subset_key.csv", index=False)
    blank = sub[["iaa_id", "species"]].copy(); blank["label"] = ""
    blank.to_csv("iaa_sheet_blank.csv", index=False)
    if image_root:  # copy images to a flat, label-free folder named by iaa_id
        os.makedirs("iaa_images", exist_ok=True)
        for _, r in sub.iterrows():
            shutil.copy(os.path.join(image_root, r.relative_path), f"iaa_images/{r.iaa_id}.jpg")
    print(f"Sampled {len(sub)} images across {sub.groupby(['species','class_label']).ngroups} classes")

def score(sheets, key="iaa_subset_key.csv"):
    k = pd.read_csv(key)
    names = [os.path.splitext(os.path.basename(s))[0].replace("iaa_sheet_", "") for s in sheets]
    df = k[["iaa_id", "species", "class_label"]]
    for n, s in zip(names, sheets):
        df = df.merge(pd.read_csv(s)[["iaa_id", "label"]].rename(columns={"label": n}), on="iaa_id")
    for sp, g in df.groupby("species"):
        print(f"\n=== {sp} (n={len(g)}) ===")
        table, _ = aggregate_raters(g[names].to_numpy())
        print(f"Fleiss' kappa ({len(names)} annotators): {fleiss_kappa(table):.3f}")
        for a, b in itertools.combinations(names, 2):
            print(f"Cohen's kappa {a} vs {b}: {cohen_kappa_score(g[a], g[b]):.3f}")
        for a in names:
            print(f"Cohen's kappa {a} vs final label: {cohen_kappa_score(g[a], g['class_label']):.3f}")
        g = g.assign(all_agree=g[names].nunique(axis=1).eq(1))
        print("Per-class full agreement (by final label):")
        print(g.groupby("class_label")["all_agree"].agg(['mean', 'size']).round(3).to_string())
    df[df[names].nunique(axis=1) > 1].to_csv("iaa_disagreements.csv", index=False)
    print("\nDisagreements written to iaa_disagreements.csv")

if __name__ == "__main__":
    p = argparse.ArgumentParser(); sp = p.add_subparsers(dest="cmd", required=True)
    a = sp.add_parser("sample"); a.add_argument("--meta", required=True)
    a.add_argument("--frac", type=float, default=0.10); a.add_argument("--image_root")
    b = sp.add_parser("score"); b.add_argument("--sheets", nargs="+", required=True)
    args = p.parse_args()
    sample(args.meta, args.frac, image_root=args.image_root) if args.cmd == "sample" else score(args.sheets)
