import os
import shutil
import pandas as pd

script_dir = os.path.dirname(os.path.abspath(__file__))

summary_path = os.path.join(
    script_dir,
    "duplicate_group_summary.csv"
)

quarantine_root = os.path.join(
    script_dir,
    "duplicate_quarantine",
    "same_class_duplicates"
)

os.makedirs(quarantine_root, exist_ok=True)

summary = pd.read_csv(summary_path)

same_class_groups = summary[
    summary["duplicate_type"] == "Same class"
].copy()

print("Same-class duplicate groups found:", len(same_class_groups))

move_plan = []

for group_number, (_, row) in enumerate(
    same_class_groups.iterrows(),
    start=1
):
    paths = sorted(str(row["paths"]).split(" | "))

    keep_path = paths[0]
    remove_paths = paths[1:]

    print(f"\nGroup {group_number}")
    print("KEEP:", keep_path)

    for relative_path in remove_paths:
        print("MOVE TO QUARANTINE:", relative_path)

        move_plan.append({
            "group_number": group_number,
            "sha256": row["sha256"],
            "keep_path": keep_path,
            "quarantine_path": relative_path,
            "reason": "Exact duplicate in the same species-class folder"
        })

plan_df = pd.DataFrame(move_plan)

plan_path = os.path.join(
    script_dir,
    "same_class_duplicate_move_plan.csv"
)

plan_df.to_csv(
    plan_path,
    index=False,
    encoding="utf-8-sig"
)

print("\nFiles planned for quarantine:", len(plan_df))
print("Plan file:", plan_path)

confirmation = input(
    "\nType QUARANTINE_SAME_CLASS to move these duplicate files: "
)

if confirmation != "QUARANTINE_SAME_CLASS":
    print("Operation cancelled. No file was moved.")
    raise SystemExit

moved_records = []
missing_records = []

for _, row in plan_df.iterrows():
    relative_path = str(row["quarantine_path"])

    source_path = os.path.join(
        script_dir,
        relative_path
    )

    destination_path = os.path.join(
        quarantine_root,
        relative_path
    )

    if os.path.exists(source_path):
        os.makedirs(
            os.path.dirname(destination_path),
            exist_ok=True
        )

        shutil.move(
            source_path,
            destination_path
        )

        moved_records.append({
            "group_number": row["group_number"],
            "kept_file": row["keep_path"],
            "moved_file": relative_path,
            "quarantine_location": destination_path
        })

        print("Moved:", relative_path)

    else:
        missing_records.append({
            "group_number": row["group_number"],
            "missing_file": relative_path
        })

moved_df = pd.DataFrame(moved_records)
missing_df = pd.DataFrame(missing_records)

moved_path = os.path.join(
    script_dir,
    "same_class_duplicates_quarantined.csv"
)

missing_path = os.path.join(
    script_dir,
    "same_class_duplicates_missing.csv"
)

moved_df.to_csv(
    moved_path,
    index=False,
    encoding="utf-8-sig"
)

missing_df.to_csv(
    missing_path,
    index=False,
    encoding="utf-8-sig"
)

print("\nSame-class duplicate quarantine completed.")
print("Files moved:", len(moved_df))
print("Files missing:", len(missing_df))
print("Quarantine folder:", quarantine_root)
print("Move report:", moved_path)