import os
import shutil

script_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(script_dir)

release_root = os.path.join(
    parent_dir,
    "All_Fruits_V3"
)

if os.path.exists(release_root):
    print("Release folder already exists:")
    print(release_root)
    print("Delete or rename it before running this script again.")
    raise SystemExit

os.makedirs(release_root)

folders_to_copy = [
    "Mango",
    "Lychee",
    "Jackfruits"
]

files_to_copy = [
    "metadata.csv",
    "generate_metadata_csv.py"
]

for folder_name in folders_to_copy:
    source = os.path.join(script_dir, folder_name)
    destination = os.path.join(release_root, folder_name)

    shutil.copytree(source, destination)

    print("Copied folder:", folder_name)

for file_name in files_to_copy:
    source = os.path.join(script_dir, file_name)
    destination = os.path.join(release_root, file_name)

    shutil.copy2(source, destination)

    print("Copied file:", file_name)

readme_text = """# Mango, Lychee and Jackfruit Leaf Disease Dataset

## Version
Version 3

## Dataset summary
- Total images: 15,062
- Mango images: 7,609
- Lychee images: 5,445
- Jackfruit images: 2,008
- Total classes: 39
- Image format: JPEG

## Folder structure
The dataset contains three species folders:
- Mango
- Lychee
- Jackfruits

Each species folder contains crop-condition class directories.

## Metadata
metadata.csv contains one record per image with:
- filename
- species
- class_label
- resolution
- capture_date
- file_size_kb
- relative_path

## Quality control
During quality control, 1,087 JPEG files with incomplete or unreadable data
streams were identified. Of these, 1,085 files were recovered and re-encoded,
and two fully unreadable files were removed. Exact duplicate analysis
identified 78 duplicate groups; redundant and conflicting duplicate copies
were excluded from the final release. All 15,062 JPEG images in Version 3
were validated through full pixel decoding, and no exact duplicate image
groups remained.

## Licence
Creative Commons Attribution 4.0 International (CC BY 4.0).
"""

readme_path = os.path.join(release_root, "README.md")

with open(readme_path, "w", encoding="utf-8") as file:
    file.write(readme_text)

print("Created README.md")
print("\nV3 release folder created successfully:")
print(release_root)