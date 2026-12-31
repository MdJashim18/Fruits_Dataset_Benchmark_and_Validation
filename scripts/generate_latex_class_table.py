import os
import pandas as pd

script_dir = os.path.dirname(os.path.abspath(__file__))
metadata_path = os.path.join(script_dir, "metadata.csv")

metadata = pd.read_csv(metadata_path)

species_display = {
    "Mango": "Mango",
    "Lychee": "Lychee",
    "Jackfruits": "Jackfruit"
}

class_display = {
    "Inspact_Damage": "Insect Damage",
    "Healthy_Leaves": "Healthy Leaves",
    "Healthy_Leaf": "Healthy Leaf",
    "Algal_Leaf_Spot": "Algal Leaf Spot",
    "Bacterial_Leaf_Spot": "Bacterial Leaf Spot",
    "Cercospora_Leaf_Spot": "Cercospora Leaf Spot",
    "Dried_Leaf": "Dried Leaf",
    "Insect_Damage": "Insect Damage",
    "Leaf_Blight": "Leaf Blight",
    "Leaf_Blight&Anthracnose": "Leaf Blight \\& Anthracnose",
    "Leaf_Chlorosis": "Leaf Chlorosis",
    "Leaf_Curl&Erinose_Mite": "Leaf Curl \\& Erinose Mite",
    "Leaf_Curl&Sooty_Mold": "Leaf Curl \\& Sooty Mold",
    "Leaf_Distortion": "Leaf Distortion",
    "Leaf_Roller_Caterpillar": "Leaf Roller Caterpillar",
    "Leaf_Spot": "Leaf Spot",
    "Leaf_Spot&Senescence": "Leaf Spot \\& Senescence",
    "Mango_Malformation": "Mango Malformation",
    "Mealybug_infestation": "Mealybug Infestation",
    "Mechanical_Damage": "Mechanical Damage",
    "Mite_Infestation": "Mite Infestation",
    "Powdery_Mildew": "Powdery Mildew",
    "Red_Rust": "Red Rust",
    "Scale_insect_infestation": "Scale Insect Infestation",
    "Sooty_Mold": "Sooty Mold",
    "Sooty_Mould": "Sooty Mould",
    "Whitefly_Infestation": "Whitefly Infestation"
}

species_order = ["Mango", "Lychee", "Jackfruits"]

rows = []

for species in species_order:
    subset = metadata[metadata["species"] == species]

    class_counts = (
        subset
        .groupby("class_label")
        .size()
        .sort_values(ascending=False)
    )

    for class_label, count in class_counts.items():
        display_species = species_display.get(species, species)
        display_class = class_display.get(
            class_label,
            class_label.replace("_", " ")
        )

        rows.append(
            f"{display_species} & {display_class} & {count:,}\\\\"
        )

    display_species = species_display.get(species, species)

    rows.append(
        f"\\textit{{{display_species} total}} & "
        f"\\textit{{{len(class_counts)} classes}} & "
        f"\\textit{{{len(subset):,}}}\\\\"
    )

    rows.append("\\midrule")

rows.append(
    f"\\textbf{{All species}} & "
    f"\\textbf{{{metadata.groupby(['species', 'class_label']).ngroups} classes}} & "
    f"\\textbf{{{len(metadata):,}}}\\\\"
)

output_path = os.path.join(
    script_dir,
    "final_table2_rows.tex"
)

with open(output_path, "w", encoding="utf-8") as file:
    file.write("\n".join(rows))

print("LaTex table rows created successfully.")
print("File:", output_path)
print("Final total images:", len(metadata))
print(
    "Final total classes:",
    metadata.groupby(["species", "class_label"]).ngroups
)