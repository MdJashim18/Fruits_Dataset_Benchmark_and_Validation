import os
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

os.makedirs("figures", exist_ok=True)

data = [
    ("Mango", "Anthracnose", 2675),
    ("Mango", "Insect Damage", 1795),
    ("Mango", "Healthy", 957),
    ("Mango", "Bacterial Leaf Spot", 709),
    ("Mango", "Sooty Mould", 477),
    ("Mango", "Powdery Mildew", 390),
    ("Mango", "Dieback", 349),
    ("Mango", "Red Rust", 249),
    ("Mango", "Fungal", 32),
    ("Mango", "Mango Malformation", 11),
    ("Mango", "Mite Infestation", 3),

    ("Lychee", "Insect Damage", 1757),
    ("Lychee", "Healthy Leaves", 791),
    ("Lychee", "Leaf Curl & Erinose Mite", 695),
    ("Lychee", "Leaf Spot", 577),
    ("Lychee", "Anthracnose", 555),
    ("Lychee", "Dieback", 380),
    ("Lychee", "Sooty Mold", 346),
    ("Lychee", "Red Rust", 159),
    ("Lychee", "Leaf Blight", 90),
    ("Lychee", "Leaf Blight & Anthracnose", 76),
    ("Lychee", "Leaf Curl & Sooty Mold", 54),

    ("Jackfruit", "Healthy Leaf", 505),
    ("Jackfruit", "Insect Damage", 367),
    ("Jackfruit", "Algal Leaf Spot", 233),
    ("Jackfruit", "Sooty Mold", 202),
    ("Jackfruit", "Leaf Spot", 178),
    ("Jackfruit", "Cercospora Leaf Spot", 174),
    ("Jackfruit", "Leaf Blight", 78),
    ("Jackfruit", "Mealybug Infestation", 66),
    ("Jackfruit", "Whitefly Infestation", 41),
    ("Jackfruit", "Powdery Mildew", 39),
    ("Jackfruit", "Leaf Chlorosis", 38),
    ("Jackfruit", "Leaf Spot & Senescence", 37),
    ("Jackfruit", "Leaf Distortion", 26),
    ("Jackfruit", "Mechanical Damage", 21),
    ("Jackfruit", "Leaf Roller Caterpillar", 15),
    ("Jackfruit", "Scale Insect Infestation", 8),
    ("Jackfruit", "Dried Leaf", 3),
]

df = pd.DataFrame(data, columns=["species", "class_label", "count"])
df["display_label"] = df["species"] + " — " + df["class_label"]
df = df.sort_values("count", ascending=True)

colors = {
    "Mango": "#E76F51",
    "Lychee": "#2A9D8F",
    "Jackfruit": "#457B9D"
}

bar_colors = df["species"].map(colors)

fig, ax = plt.subplots(figsize=(12, 15))
ax.barh(df["display_label"], df["count"], color=bar_colors)

ax.set_xscale("log")
ax.set_xlabel("Number of images (log scale)", fontsize=12)
ax.set_ylabel("Crop-condition class", fontsize=12)
ax.set_title("Class Distribution of the Mango, Lychee and Jackfruit Dataset",
             fontsize=14, fontweight="bold")

legend_handles = [
    Patch(facecolor=colors["Mango"], label="Mango"),
    Patch(facecolor=colors["Lychee"], label="Lychee"),
    Patch(facecolor=colors["Jackfruit"], label="Jackfruit")
]

ax.legend(handles=legend_handles, loc="lower right", frameon=True)
ax.grid(axis="x", linestyle="--", alpha=0.35)
plt.tight_layout()

plt.savefig("figures/Fig3_class_distribution.pdf", bbox_inches="tight")
plt.savefig("figures/Fig3_class_distribution.png", dpi=300, bbox_inches="tight")
plt.close()