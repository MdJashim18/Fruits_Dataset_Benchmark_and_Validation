
import pandas as pd
from pathlib import Path

FILE = Path("metadata_with_benchmark.csv")

if not FILE.exists():
    raise FileNotFoundError(FILE)

df = pd.read_csv(FILE)

print("=" * 60)
print("BENCHMARK METADATA VERIFICATION")
print("=" * 60)

print("\nTotal images:", len(df))

print(
    "Total classes:",
    df.groupby(["species", "class_label"]).ngroups
)

print("\nBenchmark distribution:")
print(df["include_in_benchmark"].value_counts())

summary = (
    df.groupby(["species", "class_label"])
    .agg(
        image_count=("class_label", "size"),
        include_in_benchmark=(
            "include_in_benchmark", "first"
        )
    )
    .reset_index()
)

print("\nRARE CLASSES (Below 30 images):")

rare = summary[summary["image_count"] < 30]

print(rare.to_string(index=False))

assert len(df) == 15062
assert summary.shape[0] == 39

assert (
    summary["include_in_benchmark"]
    == (summary["image_count"] >= 30)
).all()

print("\n" + "=" * 60)
print("ALL VERIFICATIONS PASSED")
print("=" * 60)
