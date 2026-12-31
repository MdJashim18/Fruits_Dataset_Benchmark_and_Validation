import os
import pandas as pd

script_dir = os.path.dirname(os.path.abspath(__file__))
metadata_path = os.path.join(script_dir, "metadata.csv")

metadata = pd.read_csv(metadata_path)

print("Metadata row count:", len(metadata))
print("Unique species:", metadata["species"].nunique())
print(
    "Unique species-class combinations:",
    metadata.groupby(["species", "class_label"]).ngroups
)

print("\nSpecies-wise image count:")
print(metadata.groupby("species").size().to_string())