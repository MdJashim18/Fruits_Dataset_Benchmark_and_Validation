import os
import pandas as pd

script_dir = os.path.dirname(os.path.abspath(__file__))

summary_path = os.path.join(
    script_dir,
    "duplicate_group_summary.csv"
)

summary = pd.read_csv(summary_path)

same_class = summary[
    summary["duplicate_type"] == "Same class"
].copy()

decision_rows = []

for group_number, (_, row) in enumerate(
    same_class.iterrows(),
    start=1
):
    paths = str(row["paths"]).split(" | ")

    for file_number, relative_path in enumerate(paths, start=1):
        folder_parts = relative_path.replace("\\", "/").split("/")

        species = folder_parts[0] if len(folder_parts) > 0 else ""
        class_label = folder_parts[1] if len(folder_parts) > 1 else ""
        filename = folder_parts[-1] if len(folder_parts) > 0 else ""

        default_action = "KEEP" if file_number == 1 else "REMOVE"

        decision_rows.append({
            "group_number": group_number,
            "sha256": row["sha256"],
            "species": species,
            "class_label": class_label,
            "filename": filename,
            "relative_path": relative_path,
            "suggested_action": default_action,
            "final_action_keep_or_remove": "",
            "review_note": ""
        })

decision_df = pd.DataFrame(decision_rows)

output_path = os.path.join(
    script_dir,
    "same_class_duplicate_decision_sheet.csv"
)

decision_df.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig"
)

print("Same-class decision sheet created.")
print("File:", output_path)