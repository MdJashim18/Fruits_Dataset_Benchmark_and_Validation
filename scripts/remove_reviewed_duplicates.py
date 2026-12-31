import os
import pandas as pd

script_dir = os.path.dirname(os.path.abspath(__file__))

different_path = os.path.join(
    script_dir,
    "different_class_duplicate_decision_sheet.csv"
)

same_path = os.path.join(
    script_dir,
    "same_class_duplicate_decision_sheet.csv"
)

different_df = pd.read_csv(different_path)
same_df = pd.read_csv(same_path)

different_remove = different_df[
    different_df["action_keep_or_remove"]
    .astype(str)
    .str.upper()
    .eq("REMOVE")
].copy()

same_remove = same_df[
    same_df["final_action_keep_or_remove"]
    .astype(str)
    .str.upper()
    .eq("REMOVE")
].copy()

files_to_remove = pd.concat(
    [
        different_remove[["relative_path"]],
        same_remove[["relative_path"]]
    ],
    ignore_index=True
).drop_duplicates()

print("Files marked for removal:", len(files_to_remove))

confirmation = input(
    "Type REMOVE_DUPLICATES to delete reviewed duplicate files: "
)

if confirmation != "REMOVE_DUPLICATES":
    print("Deletion cancelled.")
    raise SystemExit

removed_records = []
missing_records = []

for _, row in files_to_remove.iterrows():
    relative_path = str(row["relative_path"])
    file_path = os.path.join(script_dir, relative_path)

    if os.path.exists(file_path):
        os.remove(file_path)

        removed_records.append({
            "relative_path": relative_path,
            "action": "Removed after duplicate review"
        })

        print(f"Removed: {relative_path}")

    else:
        missing_records.append({
            "relative_path": relative_path,
            "action": "File was already missing"
        })

removed_df = pd.DataFrame(removed_records)
missing_df = pd.DataFrame(missing_records)

removed_path = os.path.join(
    script_dir,
    "removed_reviewed_duplicates.csv"
)

missing_path = os.path.join(
    script_dir,
    "missing_reviewed_duplicates.csv"
)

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

print("\nDuplicate removal completed.")
print("Removed files:", len(removed_df))
print("Already missing files:", len(missing_df))
print("Removal report:", removed_path)