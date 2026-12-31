# An Annotated Image Dataset of Mango, Lychee, and Jackfruit Leaf Diseases from the Chittagong Hill Tracts of Bangladesh

## Related resources

| Resource | Link |
|---|---|
| Images and original metadata (Mendeley Data, Version 3, published 6 October 2026) | [https://doi.org/10.17632/94srbmydkw.3](https://doi.org/10.17632/94srbmydkw.3) |
| Code and supplementary files (this repository, archived on Zenodo) | https://doi.org/[[ZENODO DOI]] |
| Paper (Scientific Data) | [[PAPER DOI / "under review"]] |

The image files are distributed only through Mendeley Data (Version 3). This repository holds the code, quality-control records, extended metadata, split definitions, annotation-agreement sheets and baseline outputs. It does not contain images. The Mendeley record is unchanged.

## Dataset summary

15,062 smartphone-captured RGB leaf images from government-managed gardens and additional field sites in Rangamati Hill District, Bangladesh. Data collection began in October 2025 and ended in  June 2026.

| Species | Images | Classes |
|---|---|---|
| Mango | 7,609 | 11 |
| Lychee | 5,445 | 11 |
| Jackfruit | 2,008 | 17 |
| Total | 15,062 | 39 |

Class sizes are highly imbalanced, from 2,675 images (`Mango/Anthracnose`) to 3 (`Mango/Mite_Infestation`, `Jackfruits/Dried_Leaf`). The full list is in `final_class_distribution.csv`.

## Collection period and timestamps

Collection started in October 2025. The original capture files for part of the early collection were removed before the metadata were recovered, so the images derived from them cannot be matched to an original capture. For these images, `capture_date`, `device_model` and `site_id` are missing or unreliable. Recoverable capture dates in the released metadata therefore start on 2025-11-30 and end on 2026-06-09, and they do not describe the whole collection period. Do not use `capture_date` to infer when an image was collected without checking `metadata_match_quality`.

## Relation to Version 3

The Mendeley Version 3 record states that image-level device identifiers were not recorded at collection time. The device, timestamp and site fields in this repository were recovered afterwards by matching released images to the original captures that still existed (see `image_metadata.csv`). They are therefore partial and of varying reliability (see "Metadata coverage"). The images and `metadata.csv` in Version 3 are unchanged.

## Folder structure of the Mendeley archive (Version 3)

```text
All_Fruits/
├── Jackfruits/
│   └── <class>/
│       └── *.jpg
├── Lychee/
│   └── <class>/
│       └── *.jpg
├── Mango/
│   └── <class>/
│       └── *.jpg
└── metadata.csv
```

The Jackfruit folder is named `Jackfruits`. Folder names are kept exactly as in Version 3 and contain some inconsistencies (see "Known naming inconsistencies").

## Contents of this repository

| Path | Description |
|---|---|
| `metadata.csv` | Original Version 3 metadata, one row per image |
| `metadata_extended.csv` | `metadata.csv` plus acquisition, benchmark, integrity and damage fields |
| `final_class_distribution.csv` | Number of images per class |
| `image_metadata.csv` | Matching of each image to its original capture (raw file, timestamp, device, site, match quality, feature-match inliers) |
| `split_groups.csv` | [[DESCRIBE: group id and split assignment, and which experiment it belongs to]] |
| `damage_area.csv` | Per-image grey, white and black block fractions |
| `quality_control_report.md` | Narrative quality-control report |
| `qc/` | Integrity, recovery and duplicate-removal records |
| `iaa/` | Inter-annotator agreement sheets and disagreement lists |
| `splits/` | Train, validation and test lists used for the baseline |
| `baseline/` | Baseline metrics and predictions |
| `scripts/` | Code used to build, check and evaluate the dataset |
| `raw_data_records/` | [[DESCRIBE]] |
| `figures/` | Figures and table sources used in the paper |

## Metadata

### `metadata.csv` (Version 3)

`filename`, `species`, `class_label`, `resolution`, `capture_date`, `file_size_kb`, `relative_path`.

### `metadata_extended.csv`

All Version 3 columns, plus:

| Column | Meaning |
|---|---|
| `include_in_benchmark` | Whether the image is in the 32-class baseline (classes with more than 30 images) |
| `device_model` | Phone model recovered from the matched original capture |
| `metadata_match_quality` | `MATCH`, `AMBIGUOUS_CLOSE`, `AMBIGUOUS_FAR` or `NONE` |
| `site_id` | Anonymised site (`Site_00`–`Site_11`) or `Unknown` |
| `site_source` | How the site was derived: `gps`, `gps_ambiguous_match`, `date_inferred` or `unknown` |
| `jpeg_quality_est` | Estimated JPEG quality from quantisation tables; an estimate, not the actual save setting |
| `likely_reencoded` | Heuristic flag for re-encoded files (1,081 images); not a verified record of which files were repaired |
| `flat_region_detected` | Flat (uniform) region detected in the image |
| `visual_check` | Result of manual visual inspection, where available |
| `grey_block_fraction`, `white_block_fraction`, `black_block_fraction` | Fraction of 8×8 blocks, computed at quarter resolution, that are uniform grey, white or black; a proxy, not a pixel-level measure of damage |
| `damage_level` | Category derived from the block fractions |
| `include_in_clean_subset` | Whether the image is in the subset free of detected damage |
| `manual_grey_confirmed` | Manual confirmation of grey-region damage |

### Metadata coverage

| Field | Images | Share |
|---|---|---|
| Capture date and device available | 12,165 | 80.8% |
| Match quality `MATCH` | 9,201 | 61.1% |
| `AMBIGUOUS_CLOSE` | 3,030 | 20.1% |
| `AMBIGUOUS_FAR` | 68 | 0.5% |
| `NONE` | 2,763 | 18.3% |
| Site known | 5,954 | 39.5% |
| Site `Unknown` | 9,108 | 60.5% |

Site sources: `gps` 2,318; `date_inferred` 2,961; `gps_ambiguous_match` 675. We recommend filtering on `metadata_match_quality == "MATCH"` when device or timestamp is needed. No GPS coordinates are released; sites are anonymised.

## Quality control

- All 15,062 final JPEG files were opened through full pixel decoding.
- 1,087 JPEG files with incomplete or unreadable data streams were identified. 1,085 recoverable files were repaired by re-encoding; two fully unreadable files were removed.
- The heuristic flag `likely_reencoded` marks 1,081 images, four fewer than the 1,085 repaired files; the difference is not explained.
- Exact duplicates (78 groups initially) were resolved using SHA-256 hashing, and no exact duplicate groups remain. Different-class duplicates were quarantined; records are in `qc/`.
- 23 files carry `Copy` in their names; their original filenames are not in the dataset.
- Repaired images can show uniform grey regions where data were lost. In a manual sample of 150 images, 140 showed a grey region and 10 were ok. The 1% grey-block threshold detected 116 of the grey regions and missed 24. Attribution of damage to the recovery step is not confirmed.

## Annotation

Images were annotated by four contributors and reviewed by an agriculture officer. Labels represent expert-reviewed visual field assessments and are not laboratory-confirmed pathogen identifications. Inter-annotator agreement was measured on a subset ([[N images, annotators, kappa]]); sheets and disagreements are in `iaa/`.

## Baseline benchmark

- Model: EfficientNet-B0, ImageNet-pretrained, 15 epochs, seed 42.
- Data: 32 classes with more than 30 images; stratified 70/15/15 split (train 10,492; validation 2,248; test 2,249).
- Model selection: best validation macro-F1 at epoch 14 (0.6405).

| Metric (test) | Value |
|---|---|
| Accuracy | 0.6527 (bootstrap 95% CI 0.6341–0.6714) |
| Macro-F1 | 0.6433 (95% CI 0.5948–0.6711) |
| Weighted-F1 | 0.6533 |
| Majority-class baseline accuracy | 0.1787 (`Mango/Anthracnose`, 402 of 2,249) |

CPU re-evaluation reproduced accuracy 0.6527 and macro-F1 0.6436. Test-time augmentation gave accuracy 0.6683 and macro-F1 0.6445; this small gain was not tested for significance and is reported as an optional extra.

The split is by image, not by site or tree, and site and tree identifiers are missing for most images, so near-duplicate views of the same plant can appear in different splits. The reported results may be optimistic and should be read as a reference baseline, not a bound on achievable performance.

## Known limitations

- Acquisition metadata is partial (see coverage); 60.5% of images have no site.
- Original capture files for part of the early collection (from October 2025) were removed, so those images lack timestamps, device and site information.
- `date_inferred` and `gps_ambiguous_match` sites are inferred, not measured.
- Some recovered images contain grey regions; see Quality control.
- Class imbalance is severe; some classes have fewer than 10 images and were excluded from the baseline.
- A 75-image confusion audit by a single annotator, with label and prediction visible, found that most errors were model errors, with some suspect or mild labels; it is indicative only.
- Data come from one region.

## Known naming inconsistencies

Names are kept as in Version 3 for compatibility: `Lychee/Inspact_Damage` (typo for Insect), `Mango/Sooty_Mould` versus `Sooty_Mold` elsewhere, and inconsistent capitalisation of `infestation` in `Jackfruits/`. `Mango/Fungal` is a general category, not a specific disease.

## Reproducing the results

[[ORDER OF SCRIPTS, e.g. 1) scripts/make_split.py  2) scripts/train_baseline.py  3) scripts/evaluate.py]]

Environment: Python [[VERSION]], PyTorch [[VERSION]], torchvision [[VERSION]], pandas [[VERSION]]. Download the images from Mendeley Data and set [[PATH VARIABLE]].

## Citation

If you use this dataset, please cite the paper ([[CITATION]]) and the dataset:

Uddin, M. J., Mahmud, T., Jewel, S. S., Shawon, N. A., Tripura, A. (2026). An Annotated Image Dataset of Mango, Lychee, and Jackfruit Leaf Diseases from the Chittagong Hill Tracts of Bangladesh, Version 3. Mendeley Data. https://doi.org/10.17632/94srbmydkw.3

Code and supplementary files: https://doi.org/[[ZENODO DOI]].

## Licence

Creative Commons Attribution 4.0 International (CC BY 4.0) for the data. Code licence: [[MIT / Apache-2.0, add a LICENSE file]].

## Contact

[[Mohammad Jashim Uddin, mdjashimuddinjnn22990@gmail.com]]
