import os
import pandas as pd

script_dir = os.path.dirname(os.path.abspath(__file__))

duplicate_path = os.path.join(
    script_dir,
    "exact_duplicate_groups.csv"
)

duplicates = pd.read_csv(duplicate_path)

if duplicates.empty:
    print("No exact duplicate group was found.")
    raise SystemExit

duplicates["species"] = (
    duplicates["relative_path"]
    .str.replace("\\", "/", regex=False)
    .str.split("/")
    .str[0]
)

duplicates["class_label"] = (
    duplicates["relative_path"]
    .str.replace("\\", "/", regex=False)
    .str.split("/")
    .str[1]
)

group_summary = (
    duplicates
    .groupby("sha256")
    .agg(
        duplicate_group_size=("relative_path", "count"),
        species_count=("species", "nunique"),
        class_count=("class_label", "nunique"),
        paths=("relative_path", lambda x: " | ".join(x))
    )
    .reset_index()
)

group_summary["duplicate_type"] = "Same class"

group_summary.loc[
    group_summary["class_count"] > 1,
    "duplicate_type"
] = "Different classes"

group_summary = group_summary.sort_values(
    ["duplicate_type", "duplicate_group_size"],
    ascending=[True, False]
)

same_class = group_summary[
    group_summary["duplicate_type"] == "Same class"
]

different_classes = group_summary[
    group_summary["duplicate_type"] == "Different classes"
]

all_summary_path = os.path.join(
    script_dir,
    "duplicate_group_summary.csv"
)

same_class_path = os.path.join(
    script_dir,
    "duplicate_same_class.csv"
)

different_class_path = os.path.join(
    script_dir,
    "duplicate_different_classes.csv"
)

group_summary.to_csv(
    all_summary_path,
    index=False,
    encoding="utf-8-sig"
)

same_class.to_csv(
    same_class_path,
    index=False,
    encoding="utf-8-sig"
)

different_classes.to_csv(
    different_class_path,
    index=False,
    encoding="utf-8-sig"
)

print("Duplicate analysis completed.")
print("Total duplicate groups:", len(group_summary))
print("Same-class duplicate groups:", len(same_class))
print("Different-class duplicate groups:", len(different_classes))
print("\nOutput files:")
print(all_summary_path)
print(same_class_path)
print(different_class_path)