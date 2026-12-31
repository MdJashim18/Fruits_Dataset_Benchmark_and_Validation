import os
import pandas as pd

script_dir = os.path.dirname(os.path.abspath(__file__))
report_path = os.path.join(script_dir, "image_integrity_report.csv")

report = pd.read_csv(report_path)

if report.empty:
    print("No unreadable or missing image was found.")
    raise SystemExit

summary = (
    report
    .groupby(["species", "class_label", "status"])
    .size()
    .reset_index(name="affected_images")
    .sort_values(
        ["species", "affected_images"],
        ascending=[True, False]
    )
)

summary_path = os.path.join(script_dir, "image_integrity_summary.csv")
summary.to_csv(summary_path, index=False, encoding="utf-8-sig")

species_summary = (
    report
    .groupby("species")
    .size()
    .reset_index(name="affected_images")
)

species_summary_path = os.path.join(
    script_dir,
    "image_integrity_species_summary.csv"
)

species_summary.to_csv(
    species_summary_path,
    index=False,
    encoding="utf-8-sig"
)

print("Integrity analysis completed.")
print("\nAffected images by species:")
print(species_summary.to_string(index=False))

print("\nTop affected classes:")
print(summary.head(25).to_string(index=False))

print("\nSaved files:")
print(summary_path)
print(species_summary_path)