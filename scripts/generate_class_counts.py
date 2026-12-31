import os
import pandas as pd

script_dir = os.path.dirname(os.path.abspath(__file__))
metadata_path = os.path.join(script_dir, "metadata.csv")

metadata = pd.read_csv(metadata_path)

class_counts = (
    metadata
    .groupby(["species", "class_label"])
    .size()
    .reset_index(name="image_count")
    .sort_values(
        ["species", "image_count"],
        ascending=[True, False]
    )
)

output_path = os.path.join(
    script_dir,
    "final_class_distribution.csv"
)

class_counts.to_csv(
    output_path,
    index=False,
    encoding="utf-8-sig"
)

species_counts = (
    metadata
    .groupby("species")
    .size()
)

print("Final class distribution created.")
print("\nSpecies-wise totals:")
print(species_counts.to_string())

print("\nTotal images:", len(metadata))
print(
    "Total classes:",
    metadata.groupby(["species", "class_label"]).ngroups
)

print("\nCSV:", output_path)