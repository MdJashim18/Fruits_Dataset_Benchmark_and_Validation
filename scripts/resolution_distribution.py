import os
import pandas as pd
import matplotlib.pyplot as plt

script_dir = os.path.dirname(os.path.abspath(__file__))
metadata_path = os.path.join(script_dir, "metadata.csv")
output_dir = os.path.join(script_dir, "figures")

os.makedirs(output_dir, exist_ok=True)

colors = {
    "Mango": "#E76F51",
    "Lychee": "#2A9D8F",
    "Jackfruit": "#457B9D"
}

metadata = pd.read_csv(metadata_path)

metadata["resolution"] = metadata["resolution"].astype(str)

metadata[["width", "height"]] = (
    metadata["resolution"]
    .str.lower()
    .str.split("x", expand=True)
)

metadata["width"] = pd.to_numeric(metadata["width"], errors="coerce")
metadata["height"] = pd.to_numeric(metadata["height"], errors="coerce")

metadata = metadata.dropna(subset=["width", "height"])

species_mapping = {
    "Jackfruits": "Jackfruit",
    "Mango": "Mango",
    "Lychee": "Lychee"
}

metadata["species_display"] = metadata["species"].replace(species_mapping)

fig, ax = plt.subplots(figsize=(10, 7))

for species in ["Mango", "Lychee", "Jackfruit"]:
    subset = metadata[metadata["species_display"] == species]

    ax.scatter(
        subset["width"],
        subset["height"],
        s=8,
        alpha=0.25,
        color=colors[species],
        label=species
    )

ax.set_xlabel("Image width (pixels)", fontsize=12)
ax.set_ylabel("Image height (pixels)", fontsize=12)
ax.set_title(
    "Distribution of Image Resolutions",
    fontsize=14,
    fontweight="bold"
)

ax.legend(frameon=True)
ax.grid(linestyle="--", alpha=0.35)

plt.tight_layout()

pdf_output = os.path.join(
    output_dir,
    "Fig4_resolution_distribution.pdf"
)

png_output = os.path.join(
    output_dir,
    "Fig4_resolution_distribution.png"
)

plt.savefig(pdf_output, bbox_inches="tight")
plt.savefig(png_output, dpi=300, bbox_inches="tight")
plt.close()

print("Figure 4 created successfully.")
print("Total metadata records:", len(metadata))
print("PDF:", pdf_output)
print("PNG:", png_output)