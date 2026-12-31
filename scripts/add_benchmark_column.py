
from pathlib import Path
import hashlib
import pandas as pd

# ============================================================
# CONFIGURATION
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parent

INPUT_FILE = PROJECT_DIR / "metadata.csv"
OUTPUT_FILE = PROJECT_DIR / "metadata_with_benchmark.csv"

MIN_IMAGES_PER_CLASS = 30
EXPECTED_ROWS = 15062

# ============================================================
# HELPER FUNCTION: SHA-256 HASH
# ============================================================

def calculate_sha256(file_path):
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


# ============================================================
# STEP 1: CHECK ORIGINAL FILE
# ============================================================

print("=" * 65)
print("BENCHMARK COLUMN GENERATION")
print("=" * 65)

if not INPUT_FILE.exists():
    raise FileNotFoundError(
        f"Original metadata file not found: {INPUT_FILE}"
    )

if OUTPUT_FILE.exists():
    raise FileExistsError(
        f"Output file already exists: {OUTPUT_FILE}\n"
        "Rename or move the existing output file before running."
    )

original_hash_before = calculate_sha256(INPUT_FILE)

print("\nOriginal metadata found.")
print("Original SHA-256:", original_hash_before)


# ============================================================
# STEP 2: READ ORIGINAL METADATA
# ============================================================

df = pd.read_csv(INPUT_FILE)

print("\nOriginal dataset shape:", df.shape)

if len(df) != EXPECTED_ROWS:
    raise ValueError(
        f"Expected {EXPECTED_ROWS} rows, but found {len(df)}."
    )

required_columns = ["species", "class_label"]

for column in required_columns:
    if column not in df.columns:
        raise ValueError(
            f"Required column missing: {column}"
        )

if "include_in_benchmark" in df.columns:
    raise ValueError(
        "include_in_benchmark already exists in original metadata."
    )

print("Required columns verified.")


# ============================================================
# STEP 3: COUNT IMAGES PER SPECIES AND CLASS
# ============================================================

class_counts = df.groupby(
    ["species", "class_label"]
)["class_label"].transform("size")

# Add benchmark eligibility column
df["include_in_benchmark"] = (
    class_counts >= MIN_IMAGES_PER_CLASS
)

print("\nBenchmark column added.")


# ============================================================
# STEP 4: GENERATE CLASS-WISE SUMMARY
# ============================================================

summary = (
    df.groupby(["species", "class_label"])
    .agg(
        image_count=("class_label", "size"),
        include_in_benchmark=(
            "include_in_benchmark", "first"
        )
    )
    .reset_index()
)

print("\nCLASS-WISE BENCHMARK SUMMARY")
print("=" * 65)

print(summary.to_string(index=False))


# ============================================================
# STEP 5: SAVE AS A NEW FILE
# ============================================================

df.to_csv(
    OUTPUT_FILE,
    index=False,
    encoding="utf-8"
)

print("\nNew metadata saved successfully:")
print(OUTPUT_FILE)


# ============================================================
# STEP 6: VERIFY NEW FILE
# ============================================================

new_df = pd.read_csv(OUTPUT_FILE)

print("\n" + "=" * 65)
print("FINAL VERIFICATION")
print("=" * 65)

print("Original rows:", len(pd.read_csv(INPUT_FILE)))
print("New rows:", len(new_df))

print("\nNew columns:")
print(new_df.columns.tolist())

print("\nBenchmark distribution:")
print(new_df["include_in_benchmark"].value_counts())


# Verify row count
assert len(new_df) == EXPECTED_ROWS

# Verify original columns and values remain unchanged
original_df = pd.read_csv(INPUT_FILE)

pd.testing.assert_frame_equal(
    original_df,
    new_df[original_df.columns],
    check_dtype=False
)

# Verify benchmark values
verification_counts = (
    new_df.groupby(["species", "class_label"])
    .agg(
        image_count=("class_label", "size"),
        benchmark=("include_in_benchmark", "first")
    )
)

assert (
    verification_counts["benchmark"]
    == (
        verification_counts["image_count"]
        >= MIN_IMAGES_PER_CLASS
    )
).all()

# Verify original file has not changed
original_hash_after = calculate_sha256(INPUT_FILE)

assert original_hash_before == original_hash_after

print("\nOriginal file unchanged: PASS")
print("Original columns and values: PASS")
print("Total row count: PASS")
print("Benchmark eligibility: PASS")
print("New output file: PASS")

print("\n" + "=" * 65)
print("ALL VERIFICATIONS PASSED")
print("=" * 65)
