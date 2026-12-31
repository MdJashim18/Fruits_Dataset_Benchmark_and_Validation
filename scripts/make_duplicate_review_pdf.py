import os
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from PIL import Image, ImageOps

script_dir = os.path.dirname(os.path.abspath(__file__))

summary_path = os.path.join(
    script_dir,
    "duplicate_group_summary.csv"
)

output_dir = os.path.join(script_dir, "duplicate_review")
os.makedirs(output_dir, exist_ok=True)

pdf_path = os.path.join(
    output_dir,
    "duplicate_groups_review.pdf"
)

summary = pd.read_csv(summary_path)

summary["paths"] = summary["paths"].fillna("")

same_class_groups = summary[
    summary["duplicate_type"] == "Same class"
].copy()

different_class_groups = summary[
    summary["duplicate_type"] == "Different classes"
].copy()

print("Same-class groups:", len(same_class_groups))
print("Different-class groups:", len(different_class_groups))

def load_image(image_path):
    try:
        with Image.open(image_path) as image:
            image = image.convert("RGB")
            image = ImageOps.contain(
                image,
                (450, 450),
                method=Image.Resampling.LANCZOS
            )
            return image
    except Exception:
        return None

with PdfPages(pdf_path) as pdf:
    for group_index, (_, row) in enumerate(
        different_class_groups.iterrows(),
        start=1
    ):
        paths = str(row["paths"]).split(" | ")

        fig, axes = plt.subplots(
            1,
            len(paths),
            figsize=(5 * len(paths), 6)
        )

        if len(paths) == 1:
            axes = [axes]

        fig.suptitle(
            f"Different-Class Duplicate Group {group_index}\n"
            f"SHA-256: {row['sha256']}",
            fontsize=12,
            fontweight="bold"
        )

        for ax, relative_path in zip(axes, paths):
            image_path = os.path.join(script_dir, relative_path)

            image = load_image(image_path)

            if image is not None:
                ax.imshow(image)
            else:
                ax.text(
                    0.5,
                    0.5,
                    "Could not open image",
                    ha="center",
                    va="center"
                )

            folder_parts = relative_path.replace("\\", "/").split("/")

            if len(folder_parts) >= 3:
                species = folder_parts[0]
                class_label = folder_parts[1]
                filename = folder_parts[-1]

                title = (
                    f"Species: {species}\n"
                    f"Class: {class_label}\n"
                    f"File: {filename}"
                )
            else:
                title = relative_path

            ax.set_title(title, fontsize=9)
            ax.axis("off")

        plt.tight_layout(rect=[0, 0, 1, 0.90])
        pdf.savefig(fig, bbox_inches="tight")
        plt.close(fig)

print("Duplicate review PDF created.")
print("PDF:", pdf_path)