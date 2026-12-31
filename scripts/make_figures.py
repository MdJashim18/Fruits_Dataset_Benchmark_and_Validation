from PIL import Image, ImageOps
import random
import matplotlib.pyplot as plt
import os

plt.rcParams["font.family"] = "serif"
plt.rcParams["font.serif"] = ["Times New Roman", "DejaVu Serif"]

dataset_root = os.path.dirname(os.path.abspath(__file__))
output_dir = os.path.join(dataset_root, "figures")
os.makedirs(output_dir, exist_ok=True)

selected_classes = {
    "Mango": [
        ("Anthracnose", "Anthracnose"),
        ("Bacterial_Leaf_Spot", "Bacterial Leaf Spot"),
        ("Powdery_Mildew", "Powdery Mildew"),
        ("Insect_Damage", "Insect Damage"),
        ("Healthy", "Healthy")
    ],
    "Lychee": [
        ("Anthracnose", "Anthracnose"),
        ("Leaf_Curl&Erinose_Mite", "Leaf Curl & Erinose Mite"),
        ("Leaf_Spot", "Leaf Spot"),
        ("Inspact_Damage", "Insect Damage"),
        ("Healthy_Leaves", "Healthy")
    ],
    "Jackfruits": [
        ("Algal_Leaf_Spot", "Algal Leaf Spot"),
        ("Cercospora_Leaf_Spot", "Cercospora Leaf Spot"),
        ("Sooty_Mold", "Sooty Mold"),
        ("Mealybug_infestation", "Mealybug Infestation"),
        ("Healthy_Leaf", "Healthy")
    ]
}

bad_images = []


def load_valid_image(folder_path):
    image_files = [
        filename for filename in os.listdir(folder_path)
        if filename.lower().endswith((".jpg", ".jpeg"))
    ]

    random.shuffle(image_files)

    for filename in image_files:
        image_path = os.path.join(folder_path, filename)

        try:
            with Image.open(image_path) as image:
                image.load()
                image = ImageOps.exif_transpose(image)
                image = image.convert("RGB")
                image = ImageOps.fit(
                    image,
                    (400, 400),
                    method=Image.Resampling.LANCZOS
                )
                return image, image_path

        except Exception as error:
            bad_images.append(f"{image_path} | {type(error).__name__}: {error}")
            print(f"Skipping unreadable image: {image_path}")

    raise RuntimeError(
        f"No readable JPG/JPEG image was found in:\n{folder_path}"
    )


fig, axes = plt.subplots(3, 5, figsize=(18, 10.5))
fig.subplots_adjust(hspace=0.28, wspace=0.06)

for row, (species_folder, classes) in enumerate(selected_classes.items()):
    for col, (folder_name, display_name) in enumerate(classes):
        ax = axes[row, col]

        folder_path = os.path.join(
            dataset_root,
            species_folder,
            folder_name
        )

        if not os.path.exists(folder_path):
            raise FileNotFoundError(
                f"Folder not found:\n{folder_path}\n\n"
                f"Check the exact species and class folder names."
            )

        image, used_path = load_valid_image(folder_path)

        ax.imshow(image)
        ax.set_title(display_name, fontsize=15, pad=8)
        ax.axis("off")

        print(f"Selected: {used_path}")

    axes[row, 0].text(
        -0.10, 0.5,
        species_folder,
        transform=axes[row, 0].transAxes,
        ha="right",
        va="center",
        fontsize=26,
        fontweight="bold"
    )

pdf_output = os.path.join(output_dir, "Fig2_sample_images.pdf")
png_output = os.path.join(output_dir, "Fig2_sample_images.png")
bad_output = os.path.join(output_dir, "broken_images.txt")

plt.savefig(pdf_output, bbox_inches="tight")
plt.savefig(png_output, dpi=300, bbox_inches="tight")
plt.close()

with open(bad_output, "w", encoding="utf-8") as file:
    if bad_images:
        file.write("\n".join(bad_images))
    else:
        file.write("No unreadable image was encountered during Figure 2 generation.\n")

print("\nFigure 2 created successfully.")
print("PDF:", pdf_output)
print("PNG:", png_output)
print("Broken-image log:", bad_output)
print(f"Unreadable images encountered during this run: {len(bad_images)}")