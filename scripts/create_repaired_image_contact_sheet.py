import os
import random
import pandas as pd
import matplotlib.pyplot as plt
from PIL import Image, ImageOps

script_dir = os.path.dirname(os.path.abspath(__file__))
repaired_path = os.path.join(script_dir, "repaired_jpegs.csv")
output_dir = os.path.join(script_dir, "figures")

os.makedirs(output_dir, exist_ok=True)

repaired = pd.read_csv(repaired_path)

if repaired.empty:
    print("No repaired image was found.")
    raise SystemExit

sample_size = min(25, len(repaired))
sample = repaired.sample(n=sample_size, random_state=42)

fig, axes = plt.subplots(5, 5, figsize=(15, 15))
axes = axes.flatten()

for ax, (_, row) in zip(axes, sample.iterrows()):
    image_path = os.path.join(script_dir, row["relative_path"])

    try:
        with Image.open(image_path) as image:
            image = image.convert("RGB")
            image = ImageOps.fit(
                image,
                (300, 300),
                method=Image.Resampling.LANCZOS
            )

        ax.imshow(image)
        ax.set_title(
            f'{row["species"]}\n{row["class_label"]}',
            fontsize=8
        )
        ax.axis("off")

    except Exception:
        ax.text(
            0.5,
            0.5,
            "Could not display",
            ha="center",
            va="center"
        )
        ax.axis("off")

for ax in axes[len(sample):]:
    ax.axis("off")

plt.tight_layout()

output_path = os.path.join(
    output_dir,
    "repaired_images_visual_check.pdf"
)

plt.savefig(output_path, bbox_inches="tight")
plt.close()

print("Visual inspection file created:")
print(output_path)