from pathlib import Path
import hashlib
import pandas as pd


# ============================================================
# CONFIGURATION
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parent

INPUT_FILE = PROJECT_DIR / "metadata.csv"
RECOVERED_FILE = PROJECT_DIR / "image_metadata.csv"
OUTPUT_FILE = PROJECT_DIR / "metadata_with_benchmark.csv"

MIN_IMAGES_PER_CLASS = 30
EXPECTED_ROWS = 15062
KEY = ["species", "class_label", "filename"]


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def calculate_sha256(file_path):
    sha256 = hashlib.sha256()
    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            sha256.update(chunk)
    return sha256.hexdigest()


def to_date(series):
    """Normalise '2025:12:18 09:41:52' or '2025-12-18T09:41:52' to '2025-12-18'."""
    s = series.astype(str).str[:10].str.replace(":", "-", regex=False)
    return pd.to_datetime(s, errors="coerce").dt.strftime("%Y-%m-%d")


# ============================================================
# STEP 1: CHECK FILES
# ============================================================

print("=" * 65)
print("BENCHMARK + CAPTURE METADATA + SITE ID GENERATION")
print("=" * 65)

for path in (INPUT_FILE, RECOVERED_FILE):
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

if OUTPUT_FILE.exists():
    raise FileExistsError(
        f"Output file already exists: {OUTPUT_FILE}\n"
        "Rename or move the existing output file before running."
    )

original_hash_before = calculate_sha256(INPUT_FILE)
print("\nOriginal SHA-256:", original_hash_before)


# ============================================================
# STEP 2: READ FILES AND VALIDATE
# ============================================================

df = pd.read_csv(INPUT_FILE)
rec = pd.read_csv(RECOVERED_FILE)

print("Original dataset shape:", df.shape)
print("Recovered metadata shape:", rec.shape)

if len(df) != EXPECTED_ROWS:
    raise ValueError(f"Expected {EXPECTED_ROWS} rows, but found {len(df)}.")

for column in ["species", "class_label", "filename", "capture_date"]:
    if column not in df.columns:
        raise ValueError(f"Required column missing in metadata.csv: {column}")

for column in ["species", "class", "v3_file", "capture_datetime", "device_model",
               "match_quality", "site_id", "site_source"]:
    if column not in rec.columns:
        raise ValueError(f"Required column missing in image_metadata.csv: {column}")

for column in ["include_in_benchmark", "device_model", "site_id", "site_source",
               "metadata_match_quality"]:
    if column in df.columns:
        raise ValueError(f"{column} already exists in original metadata.")

print("Required columns verified.")


# ============================================================
# STEP 3: BENCHMARK ELIGIBILITY
# ============================================================

class_counts = df.groupby(["species", "class_label"])["class_label"].transform("size")
df["include_in_benchmark"] = class_counts >= MIN_IMAGES_PER_CLASS
print("\nBenchmark column added.")


# ============================================================
# STEP 4: PREPARE RECOVERED METADATA AND MERGE
# ============================================================

rec = rec.rename(columns={"class": "class_label", "v3_file": "filename"})
rec["recovered_date"] = to_date(rec["capture_datetime"])
rec = rec.rename(columns={"match_quality": "metadata_match_quality"})
rec = rec[KEY + ["recovered_date", "device_model", "metadata_match_quality",
                 "site_id", "site_source"]]

if rec.duplicated(KEY).any():
    raise ValueError("Recovered metadata has duplicate (species, class_label, filename) keys.")

merged = df.merge(rec, on=KEY, how="left", validate="one_to_one")
assert len(merged) == EXPECTED_ROWS
assert (merged["filename"].values == df["filename"].values).all()

original_capture = df["capture_date"].copy()
has_old = original_capture.notna()

conflicts = (
    has_old
    & merged["recovered_date"].notna()
    & (to_date(original_capture) != merged["recovered_date"])
)
print("\nExisting capture_date values:", int(has_old.sum()))
print("Existing values that differ from recovered date:", int(conflicts.sum()))

# Existing values are kept; only missing cells are filled. All dates are YYYY-MM-DD.
df["capture_date"] = to_date(original_capture.where(has_old, merged["recovered_date"]))
df["device_model"] = merged["device_model"]
df["metadata_match_quality"] = merged["metadata_match_quality"]
df["site_id"] = merged["site_id"].fillna("Unknown")
df["site_source"] = merged["site_source"].fillna("unknown")

print("Capture date, device model and site ID columns added.")


# ============================================================
# STEP 5: CLASS-WISE SUMMARY
# ============================================================

summary = (
    df.groupby(["species", "class_label"])
    .agg(
        image_count=("class_label", "size"),
        include_in_benchmark=("include_in_benchmark", "first"),
    )
    .reset_index()
)

print("\nCLASS-WISE BENCHMARK SUMMARY")
print("=" * 65)
print(summary.to_string(index=False))


# ============================================================
# STEP 6: SAVE AS A NEW FILE
# ============================================================

df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8")
print("\nNew metadata saved successfully:")
print(OUTPUT_FILE)


# ============================================================
# STEP 7: VERIFY NEW FILE
# ============================================================

new_df = pd.read_csv(OUTPUT_FILE)
original_df = pd.read_csv(INPUT_FILE)

print("\n" + "=" * 65)
print("FINAL VERIFICATION")
print("=" * 65)

print("Original rows:", len(original_df))
print("New rows:", len(new_df))
print("\nNew columns:")
print(new_df.columns.tolist())

print("\nBenchmark distribution:")
print(new_df["include_in_benchmark"].value_counts())

print("\ncapture_date available:", int(new_df["capture_date"].notna().sum()))
print("device_model available:", int(new_df["device_model"].notna().sum()))
print("\nsite_source distribution:")
print(new_df["site_source"].value_counts())
print("\nmetadata_match_quality distribution:")
print(new_df["metadata_match_quality"].value_counts(dropna=False))

assert len(new_df) == EXPECTED_ROWS

# Original columns (except capture_date) must be unchanged
unchanged_columns = [c for c in original_df.columns if c != "capture_date"]
pd.testing.assert_frame_equal(
    original_df[unchanged_columns],
    new_df[unchanged_columns],
    check_dtype=False,
)

# Existing capture_date values must be preserved (compared as normalised dates)
old_mask = original_df["capture_date"].notna()
assert (
    new_df.loc[old_mask, "capture_date"].astype(str).values
    == to_date(original_df.loc[old_mask, "capture_date"]).values
).all()

# Benchmark values
verification_counts = (
    new_df.groupby(["species", "class_label"])
    .agg(
        image_count=("class_label", "size"),
        benchmark=("include_in_benchmark", "first"),
    )
)
assert (
    verification_counts["benchmark"]
    == (verification_counts["image_count"] >= MIN_IMAGES_PER_CLASS)
).all()

# Original file must not have changed
assert calculate_sha256(INPUT_FILE) == original_hash_before

print("\nOriginal file unchanged: PASS")
print("Original columns and values: PASS")
print("Existing capture_date preserved: PASS")
print("Total row count: PASS")
print("Benchmark eligibility: PASS")
print("New output file: PASS")

print("\n" + "=" * 65)
print("ALL VERIFICATIONS PASSED")
print("=" * 65)