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
    "different_class_duplicates"
)

os.makedirs(quarantine_root, exist_ok=True)

summary = pd.read_csv(summary_path)

different_class_groups = summary[
    summary["duplicate_type"] == "Different classes"
].copy()

print("Different-class duplicate groups found:", len(different_class_groups))
print("\nFor each group:")
print("  - Enter the number of the correct image/class to KEEP")
print("  - Type s to skip the group")
print("  - Type a to quarantine all copies if the label is uncertain")
print()

decision_records = []

for group_number, (_, row) in enumerate(
    different_class_groups.iterrows(),
    start=1
):
    paths = sorted(str(row["paths"]).split(" | "))

    print("\n" + "=" * 80)
    print(f"GROUP {group_number}")
    print(f"SHA-256: {row['sha256']}")
    print("=" * 80)

    valid_paths = []

    for index, relative_path in enumerate(paths, start=1):
        image_path = os.path.join(
            script_dir,
            relative_path
        )

        print(f"\n[{index}] {relative_path}")

        if os.path.exists(image_path):
            valid_paths.append(relative_path)

            try:
                os.startfile(image_path)
            except Exception:
                print("Could not open image automatically.")
        else:
            print("File is missing.")

    if not valid_paths:
        print("No valid file exists in this group. Skipping.")
        continue

    choice = input(
        "\nChoose KEEP file number, s = skip, a = quarantine all: "
    ).strip().lower()

    if choice == "s":
        for relative_path in valid_paths:
            decision_records.append({
                "group_number": group_number,
                "sha256": row["sha256"],
                "relative_path": relative_path,
                "decision": "SKIPPED",
                "note": "Manual review pending"
            })

        print("Group skipped.")
        continue

    if choice == "a":
        for relative_path in valid_paths:
            decision_records.append({
                "group_number": group_number,
                "sha256": row["sha256"],
                "relative_path": relative_path,
                "decision": "QUARANTINE",
                "note": "All copies removed because label was uncertain"
            })

        print("All files in this group marked for quarantine.")
        continue

    try:
        keep_index = int(choice) - 1

        if keep_index < 0 or keep_index >= len(paths):
            raise ValueError

        keep_path = paths[keep_index]

    except ValueError:
        print("Invalid choice. Group skipped.")

        for relative_path in valid_paths:
            decision_records.append({
                "group_number": group_number,
                "sha256": row["sha256"],
                "relative_path": relative_path,
                "decision": "SKIPPED",
                "note": "Invalid manual choice"
            })

        continue

    for relative_path in valid_paths:
        if relative_path == keep_path:
            decision = "KEEP"
            note = "Selected as the correct species-class assignment"
        else:
            decision = "QUARANTINE"
            note = f"Duplicate copy removed; kept {keep_path}"

        decision_records.append({
            "group_number": group_number,
            "sha256": row["sha256"],
            "relative_path": relative_path,
            "decision": decision,
            "note": note
        })

decision_df = pd.DataFrame(decision_records)

decision_path = os.path.join(
    script_dir,
    "different_class_duplicate_interactive_decisions.csv"
)

decision_df.to_csv(
    decision_path,
    index=False,
    encoding="utf-8-sig"
)

print("\nInteractive review completed.")
print("Decision file:", decision_path)

quarantine_candidates = decision_df[
    decision_df["decision"] == "QUARANTINE"
].copy()

print("Files marked for quarantine:", len(quarantine_candidates))

confirmation = input(
    "\nType QUARANTINE_DIFFERENT_CLASS to move selected files: "
)

if confirmation != "QUARANTINE_DIFFERENT_CLASS":
    print("Quarantine cancelled. No file was moved.")
    raise SystemExit

moved_records = []

for _, row in quarantine_candidates.iterrows():
    relative_path = str(row["relative_path"])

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
            "relative_path": relative_path,
            "quarantine_location": destination_path,
            "note": row["note"]
        })

        print("Moved:", relative_path)

moved_df = pd.DataFrame(moved_records)

moved_path = os.path.join(
    script_dir,
    "different_class_duplicates_quarantined.csv"
)

moved_df.to_csv(
    moved_path,
    index=False,
    encoding="utf-8-sig"
)

print("\nDifferent-class duplicate quarantine completed.")
print("Files moved:", len(moved_df))
print("Move report:", moved_path)
print("Quarantine folder:", quarantine_root)