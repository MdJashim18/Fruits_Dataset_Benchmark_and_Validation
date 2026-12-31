from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "metadata_with_damage.csv"
assert not OUT.exists(), "Output already exists"

base = pd.read_csv(ROOT / "metadata_with_integrity.csv")
dmg = pd.read_csv(ROOT / "damage_area.csv")

out = base.merge(dmg, on="relative_path", how="left", validate="one_to_one")
assert len(out) == len(base) == 15062
pd.testing.assert_frame_equal(out[base.columns], base, check_dtype=False)

g = out["grey_block_fraction"]
out["damage_level"] = pd.cut(
    g, bins=[-0.001, 0.01, 0.10, 0.30, 1.0],
    labels=["none", "minor", "moderate", "severe"])
out["include_in_clean_subset"] = (~out["likely_reencoded"]) & (g <= 0.01)

out.to_csv(OUT, index=False, encoding="utf-8")

print(out["damage_level"].value_counts())
print("clean subset:", int(out["include_in_clean_subset"].sum()))
cls = out.groupby(["species", "class_label"]).agg(
    total=("filename", "size"),
    clean=("include_in_clean_subset", "sum"),
    benchmark=("include_in_benchmark", "first"))
print("\nBenchmark classes that fall below 30 in the clean subset:")
print(cls[(cls["benchmark"]) & (cls["clean"] < 30)])
print("\nBase columns unchanged: PASS")