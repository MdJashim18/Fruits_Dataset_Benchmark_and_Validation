import os
import pandas as pd

script_dir = os.path.dirname(os.path.abspath(__file__))
csv_path = os.path.join(
    script_dir,
    "fully_unreadable_after_repair.csv"
)

unrecoverable = pd.read_csv(csv_path)

print("Files scheduled for deletion:", len(unrecoverable))

confirmation = input(
    "Type REMOVE to permanently remove these files from the working dataset: "
)

if confirmation != "REMOVE":
    print("Deletion cancelled.")
    raise SystemExit

removed_records = []
missing_records = []

for _, row in unrecoverable.iterrows():
    relative_path = str(row["relative_path"])
    image_path = os.path.join(script_dir, relative_path)

    if os.path.exists(image_path):
        os.remove(image_path)

        removed_records.append({
            "species": row["species"],
            "class_label": row["class_label"],
            "filename": row["filename"],
            "relative_path": relative_path,
            "action": "Removed because file was unrecoverable"
        })

        print(f"Removed: {relative_path}")

    else:
        missing_records.append({
            "species": row["species"],
            "class_label": row["class_label"],
            "filename": row["filename"],
            "relative_path": relative_path,
            "action": "Already missing"
        })

removed_df = pd.DataFrame(removed_records)
missing_df = pd.DataFrame(missing_records)

removed_path = os.path.join(script_dir, "removed_unrecoverable_images.csv")
missing_path = os.path.join(script_dir, "missing_unrecoverable_images.csv")

removed_df.to_csv(
    removed_path,
    index=False,
    encoding="utf-8-sig"
)

missing_df.to_csv(
    missing_path,
    index=False,
    encoding="utf-8-sig"
)

print("\nRemoval completed.")
print("Removed files:", len(removed_df))
print("Already missing files:", len(missing_df))
print("Removal report:", removed_path)