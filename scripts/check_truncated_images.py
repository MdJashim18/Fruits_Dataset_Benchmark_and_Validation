import os
import pandas as pd
from PIL import Image, ImageFile

script_dir = os.path.dirname(os.path.abspath(__file__))
metadata_path = os.path.join(script_dir, "metadata.csv")

metadata = pd.read_csv(metadata_path)

strict_readable = 0
recoverable_count = 0
fully_unreadable_count = 0

recoverable_records = []
fully_unreadable_records = []

for _, row in metadata.iterrows():
    relative_path = str(row["relative_path"])
    image_path = os.path.join(script_dir, relative_path)

    if not os.path.exists(image_path):
        fully_unreadable_count += 1

        fully_unreadable_records.append({
            "species": row["species"],
            "class_label": row["class_label"],
            "filename": row["filename"],
            "relative_path": relative_path,
            "strict_error": "File does not exist",
            "recovery_error": "File does not exist"
        })
        continue

    try:
        ImageFile.LOAD_TRUNCATED_IMAGES = False

        with Image.open(image_path) as image:
            image.load()
            image.convert("RGB")

        strict_readable += 1

    except Exception as strict_error:
        try:
            ImageFile.LOAD_TRUNCATED_IMAGES = True

            with Image.open(image_path) as image:
                image.load()
                image.convert("RGB")

            recoverable_count += 1

            recoverable_records.append({
                "species": row["species"],
                "class_label": row["class_label"],
                "filename": row["filename"],
                "relative_path": relative_path,
                "strict_error": f"{type(strict_error).__name__}: {strict_error}"
            })

        except Exception as recovery_error:
            fully_unreadable_count += 1

            fully_unreadable_records.append({
                "species": row["species"],
                "class_label": row["class_label"],
                "filename": row["filename"],
                "relative_path": relative_path,
                "strict_error": f"{type(strict_error).__name__}: {strict_error}",
                "recovery_error": f"{type(recovery_error).__name__}: {recovery_error}"
            })

ImageFile.LOAD_TRUNCATED_IMAGES = False

recoverable_df = pd.DataFrame(recoverable_records)
unreadable_df = pd.DataFrame(fully_unreadable_records)

recoverable_path = os.path.join(
    script_dir,
    "truncated_but_recoverable.csv"
)

unreadable_path = os.path.join(
    script_dir,
    "fully_unreadable_images.csv"
)

recoverable_df.to_csv(
    recoverable_path,
    index=False,
    encoding="utf-8-sig"
)

unreadable_df.to_csv(
    unreadable_path,
    index=False,
    encoding="utf-8-sig"
)

print("JPEG recovery analysis completed.")
print("Strictly readable images:", strict_readable)
print("Truncated but recoverable images:", recoverable_count)
print("Fully unreadable images:", fully_unreadable_count)
print("Recoverable list:", recoverable_path)
print("Fully unreadable list:", unreadable_path)