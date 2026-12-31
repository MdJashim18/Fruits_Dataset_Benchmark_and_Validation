import os
import shutil
import pandas as pd
from PIL import Image, ImageFile

script_dir = os.path.dirname(os.path.abspath(__file__))
metadata_path = os.path.join(script_dir, "metadata.csv")

metadata = pd.read_csv(metadata_path)

backup_dir = os.path.join(
    script_dir,
    "jpeg_backup_before_repair"
)

os.makedirs(backup_dir, exist_ok=True)

already_valid = 0
repaired_records = []
unrecoverable_records = []

for _, row in metadata.iterrows():
    relative_path = str(row["relative_path"])
    image_path = os.path.join(script_dir, relative_path)

    if not os.path.exists(image_path):
        unrecoverable_records.append({
            "species": row["species"],
            "class_label": row["class_label"],
            "filename": row["filename"],
            "relative_path": relative_path,
            "reason": "Missing file"
        })
        continue

    try:
        ImageFile.LOAD_TRUNCATED_IMAGES = False

        with Image.open(image_path) as image:
            image.load()
            image.convert("RGB")

        already_valid += 1
        continue

    except Exception:
        pass

    try:
        ImageFile.LOAD_TRUNCATED_IMAGES = True

        with Image.open(image_path) as image:
            image.load()
            image = image.convert("RGB")

            backup_path = os.path.join(backup_dir, relative_path)
            os.makedirs(os.path.dirname(backup_path), exist_ok=True)

            if not os.path.exists(backup_path):
                shutil.copy2(image_path, backup_path)

            temp_path = image_path + ".repair_temp.jpg"

            image.save(
                temp_path,
                format="JPEG",
                quality=95,
                optimize=True
            )

        ImageFile.LOAD_TRUNCATED_IMAGES = False

        with Image.open(temp_path) as repaired_image:
            repaired_image.load()
            repaired_image.convert("RGB")

        os.replace(temp_path, image_path)

        repaired_records.append({
            "species": row["species"],
            "class_label": row["class_label"],
            "filename": row["filename"],
            "relative_path": relative_path,
            "action": "Recovered truncated JPEG and re-encoded"
        })

        print(f"Repaired: {relative_path}")

    except Exception as error:
        temp_path = image_path + ".repair_temp.jpg"

        if os.path.exists(temp_path):
            os.remove(temp_path)

        unrecoverable_records.append({
            "species": row["species"],
            "class_label": row["class_label"],
            "filename": row["filename"],
            "relative_path": relative_path,
            "reason": f"{type(error).__name__}: {error}"
        })

        print(f"Could not repair: {relative_path}")

ImageFile.LOAD_TRUNCATED_IMAGES = False

repaired_df = pd.DataFrame(repaired_records)
unrecoverable_df = pd.DataFrame(unrecoverable_records)

repaired_path = os.path.join(script_dir, "repaired_jpegs.csv")
unrecoverable_path = os.path.join(
    script_dir,
    "fully_unreadable_after_repair.csv"
)

repaired_df.to_csv(
    repaired_path,
    index=False,
    encoding="utf-8-sig"
)

unrecoverable_df.to_csv(
    unrecoverable_path,
    index=False,
    encoding="utf-8-sig"
)

print("\n=== JPEG Repair Summary ===")
print("Already strictly readable:", already_valid)
print("Recovered and re-encoded:", len(repaired_df))
print("Still fully unreadable:", len(unrecoverable_df))
print("Original backup folder:", backup_dir)
print("Repaired-file report:", repaired_path)
print("Unrecoverable-file report:", unrecoverable_path)