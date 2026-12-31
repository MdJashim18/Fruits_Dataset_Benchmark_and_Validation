import os
import pandas as pd
from PIL import Image

script_dir = os.path.dirname(os.path.abspath(__file__))
metadata_path = os.path.join(script_dir, "metadata.csv")

metadata = pd.read_csv(metadata_path)

readable_count = 0
unreadable_count = 0
unreadable_records = []

for _, row in metadata.iterrows():
    relative_path = str(row["relative_path"])
    image_path = os.path.join(script_dir, relative_path)

    if not os.path.exists(image_path):
        unreadable_count += 1
        unreadable_records.append({
            "species": row["species"],
            "class_label": row["class_label"],
            "filename": row["filename"],
            "relative_path": relative_path,
            "status": "Missing file",
            "error": "File does not exist"
        })
        continue

    try:
        with Image.open(image_path) as image:
            image.load()
            image.convert("RGB")

        readable_count += 1

    except Exception as error:
        unreadable_count += 1
        unreadable_records.append({
            "species": row["species"],
            "class_label": row["class_label"],
            "filename": row["filename"],
            "relative_path": relative_path,
            "status": "Unreadable file",
            "error": f"{type(error).__name__}: {error}"
        })

report_df = pd.DataFrame(unreadable_records)

report_path = os.path.join(script_dir, "image_integrity_report.csv")
log_path = os.path.join(script_dir, "image_integrity_check.txt")

report_df.to_csv(report_path, index=False, encoding="utf-8-sig")

with open(log_path, "w", encoding="utf-8") as file:
    file.write("=== Strict Image Integrity Check ===\n\n")
    file.write(f"Total metadata records: {len(metadata)}\n")
    file.write(f"Strictly readable images: {readable_count}\n")
    file.write(f"Unreadable or missing images: {unreadable_count}\n")
    file.write(f"Report file: {report_path}\n")

print("Strict image integrity check completed.")
print("Total images:", len(metadata))
print("Strictly readable:", readable_count)
print("Unreadable or missing:", unreadable_count)
print("Report:", report_path)
print("Log:", log_path)