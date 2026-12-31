import os
import hashlib
import pandas as pd

script_dir = os.path.dirname(os.path.abspath(__file__))
metadata_path = os.path.join(script_dir, "metadata.csv")

metadata = pd.read_csv(metadata_path)

hash_to_paths = {}

for _, row in metadata.iterrows():
    relative_path = str(row["relative_path"])
    image_path = os.path.join(script_dir, relative_path)

    if not os.path.exists(image_path):
        continue

    with open(image_path, "rb") as file:
        file_hash = hashlib.sha256(file.read()).hexdigest()

    hash_to_paths.setdefault(file_hash, []).append(relative_path)

duplicate_groups = {
    file_hash: paths
    for file_hash, paths in hash_to_paths.items()
    if len(paths) > 1
}

records = []

for file_hash, paths in duplicate_groups.items():
    for path in paths:
        records.append({
            "sha256": file_hash,
            "relative_path": path,
            "duplicate_group_size": len(paths)
        })

duplicates_df = pd.DataFrame(records)

output_path = os.path.join(
    script_dir,
    "exact_duplicate_groups.csv"
)

duplicates_df.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig"
)

print("Exact duplicate check completed.")
print("Total images checked:", len(metadata))
print("Duplicate groups:", len(duplicate_groups))
print("Duplicate report:", output_path)