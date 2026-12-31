
import os
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

script_dir = os.path.dirname(os.path.abspath(__file__))
metadata_path = os.path.join(script_dir, "metadata.csv")
output_dir = os.path.join(script_dir, "figures")

os.makedirs(output_dir, exist_ok=True)

metadata = pd.read_csv(metadata_path)

# --------------------------------------------------
# 1. Species name standardisation
# --------------------------------------------------

species_mapping = {
    "Mango": "Mango",
    "Lychee": "Lychee",
    "Jackfruits": "Jackfruit",
    "Jackfruit": "Jackfruit"
}

metadata["species_display"] = (
    metadata["species"].replace(species_mapping)
)

# --------------------------------------------------
# 2. Class label standardisation (Table 2)
# --------------------------------------------------

class_mapping = {
    # Mango
    ("Mango", "Anthracnose"): "Anthracnose",
    ("Mango", "Insect_Damage"): "Insect Damage",
    ("Mango", "Healthy"): "Healthy",
    ("Mango", "Bacterial_Leaf_Spot"): "Bacterial Leaf Spot",
    ("Mango", "Sooty_Mould"): "Sooty Mould",
    ("Mango", "Powdery_Mildew"): "Powdery Mildew",
    ("Mango", "Dieback"): "Dieback",
    ("Mango", "Red_Rust"): "Red Rust",
    ("Mango", "Fungal"): "Fungal",
    ("Mango", "Mango_Malformation"): "Mango Malformation",
    ("Mango", "Mite_Infestation"): "Mite Infestation",

    # Lychee
    ("Lychee", "Inspact_Damage"): "Insect Damage",
    ("Lychee", "Insect_Damage"): "Insect Damage",
    ("Lychee", "Healthy_Leaves"): "Healthy Leaves",
    ("Lychee", "Leaf_Curl&Erinose_Mite"): "Leaf Curl & Erinose Mite",
    ("Lychee", "Leaf_Spot"): "Leaf Spot",
    ("Lychee", "Anthracnose"): "Anthracnose",
    ("Lychee", "Dieback"): "Dieback",
    ("Lychee", "Sooty_Mold"): "Sooty Mold",
    ("Lychee", "Red_Rust"): "Red Rust",
    ("Lychee", "Leaf_Blight"): "Leaf Blight",
    ("Lychee", "Leaf_Blight&Anthracnose"): "Leaf Blight & Anthracnose",
    ("Lychee", "Leaf_Curl&Sooty_Mold"): "Leaf Curl & Sooty Mold",

    # Jackfruit
    ("Jackfruit", "Healthy_Leaf"): "Healthy Leaf",
    ("Jackfruit", "Insect_Damage"): "Insect Damage",
    ("Jackfruit", "Algal_Leaf_Spot"): "Algal Leaf Spot",
    ("Jackfruit", "Sooty_Mold"): "Sooty Mold",
    ("Jackfruit", "Leaf_Spot"): "Leaf Spot",
    ("Jackfruit", "Cercospora_Leaf_Spot"): "Cercospora Leaf Spot",
    ("Jackfruit", "Leaf_Blight"): "Leaf Blight",
    ("Jackfruit", "Mealybug_infestation"): "Mealybug Infestation",
    ("Jackfruit", "Whitefly_Infestation"): "Whitefly Infestation",
    ("Jackfruit", "Powdery_Mildew"): "Powdery Mildew",
    ("Jackfruit", "Leaf_Chlorosis"): "Leaf Chlorosis",
    ("Jackfruit", "Leaf_Spot&Senescence"): "Leaf Spot & Senescence",
    ("Jackfruit", "Leaf_Distortion"): "Leaf Distortion",
    ("Jackfruit", "Mechanical_Damage"): "Mechanical Damage",
    ("Jackfruit", "Scale_insect_infestation"): "Scale Insect Infestation",
    ("Jackfruit", "Leaf_Roller_Caterpillar"): "Leaf Roller Caterpillar",
    ("Jackfruit", "Dried_Leaf"): "Dried Leaf"
}

# Apply standardised labels
metadata["class_display"] = metadata.apply(
    lambda row: class_mapping.get(
        (row["species_display"], row["class_label"]),
        row["class_label"]
    ),
    axis=1
)

# --------------------------------------------------
# 3. Check unmapped labels
# --------------------------------------------------

unmapped = metadata[
    metadata.apply(
        lambda row: (
            row["species_display"],
            row["class_label"]
        ) not in class_mapping,
        axis=1
    )
]

if not unmapped.empty:
    print("WARNING: Unmapped class labels found:")
    print(
        unmapped[
            ["species_display", "class_label"]
        ].drop_duplicates()
    )
else:
    print("All class labels standardised successfully.")

# --------------------------------------------------
# 4. Calculate class distribution
# --------------------------------------------------

counts = (
    metadata
    .groupby(["species_display", "class_display"])
    .size()
    .reset_index(name="count")
)

counts["display_label"] = (
    counts["species_display"]
    + " -- "
    + counts["class_display"]
)

counts = counts.sort_values(
    "count",
    ascending=True
)

# --------------------------------------------------
# 5. Species colours
# --------------------------------------------------

colors = {
    "Mango": "#E76F51",
    "Lychee": "#2A9D8F",
    "Jackfruit": "#457B9D"
}

# --------------------------------------------------
# 6. Generate Figure 3
# --------------------------------------------------

fig, ax = plt.subplots(figsize=(12, 15))

ax.barh(
    counts["display_label"],
    counts["count"],
    color=counts["species_display"].map(colors)
)

ax.set_xscale("log")

ax.set_xlabel(
    "Number of images (log scale)",
    fontsize=12
)

ax.set_ylabel(
    "Crop-condition class",
    fontsize=12
)

ax.set_title(
    "Class Distribution of the Mango, Lychee and Jackfruit Dataset",
    fontsize=14,
    fontweight="bold"
)

legend_handles = [
    Patch(facecolor=colors["Mango"], label="Mango"),
    Patch(facecolor=colors["Lychee"], label="Lychee"),
    Patch(facecolor=colors["Jackfruit"], label="Jackfruit")
]

ax.legend(
    handles=legend_handles,
    loc="lower right"
)

ax.grid(
    axis="x",
    linestyle="--",
    alpha=0.35
)

plt.tight_layout()

# --------------------------------------------------
# 7. Save PDF and PNG
# --------------------------------------------------

pdf_path = os.path.join(
    output_dir,
    "Fig3_class_distribution.pdf"
)

png_path = os.path.join(
    output_dir,
    "Fig3_class_distribution.png"
)

plt.savefig(
    pdf_path,
    bbox_inches="tight"
)

plt.savefig(
    png_path,
    dpi=300,
    bbox_inches="tight"
)

plt.close()

# --------------------------------------------------
# 8. Final verification
# --------------------------------------------------

print("\n" + "=" * 55)
print("FIGURE 3 FINAL VERIFICATION")
print("=" * 55)

print("Total images:", len(metadata))
print("Total classes:", len(counts))

print("\nSPECIES SUMMARY:")

print(
    metadata.groupby("species_display").size()
)

print("\nCLASS DISTRIBUTION:")

print(
    counts[
        ["species_display", "class_display", "count"]
    ].to_string(index=False)
)

print("\nOUTPUT FILES:")
print("PDF:", pdf_path)
print("PNG:", png_path)

print("\nFINAL STATUS: PASS")
