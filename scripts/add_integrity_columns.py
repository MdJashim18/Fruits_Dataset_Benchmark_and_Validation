from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "metadata_with_integrity.csv"
assert not OUT.exists(), "Output already exists"

base = pd.read_csv(ROOT / "metadata_with_benchmark.csv")
scan = pd.read_csv(ROOT / "recovery_scan_all.csv")
rev = pd.read_csv(ROOT / "review_sheets" / "review_list.csv")

scan["likely_reencoded"] = scan["qtable_sig"] == "c73b79bf"
scan["flat_region_detected"] = (
    (scan["bottom_flat_fraction"] > 0.02) | (scan["grey_pixel_fraction"] > 0.05)
)
scan = scan[["relative_path", "jpeg_quality_est", "likely_reencoded",
             "flat_region_detected"]]
rev = rev[["relative_path", "visual_result"]].rename(
    columns={"visual_result": "visual_check"})

out = base.merge(scan, on="relative_path", how="left", validate="one_to_one")
out = out.merge(rev, on="relative_path", how="left", validate="one_to_one")
out["visual_check"] = out["visual_check"].fillna("not_reviewed")

assert len(out) == len(base) == 15062
pd.testing.assert_frame_equal(out[base.columns], base, check_dtype=False)
out.to_csv(OUT, index=False, encoding="utf-8")

print(out["likely_reencoded"].value_counts())
print(out["flat_region_detected"].value_counts())
print(out["visual_check"].value_counts())
print(pd.crosstab([out.species, out.class_label],
                  [out.likely_reencoded, out.flat_region_detected]).to_string())
print("Base columns unchanged: PASS")