# RBC Morphology Abnormality Classification

A reproducible research prototype for classifying selected red blood cell (RBC) morphologies from single-cell image crops using deep learning.

> **Research/education only — not a clinical diagnostic system.** Model outputs must not be used for patient diagnosis or treatment.

## Research scope

Eight provisional Chula-RBC-12 classes:

- `normal`
- `macrocyte`
- `microcyte`
- `spherocyte`
- `target`
- `ovalocyte_elliptocyte`
- `schistocyte`
- `hypochromia`

The current mapping merges ovalocyte and elliptocyte source labels. Chula-RBC-12 does not provide a sickle-cell class, so sickle-cell classification is outside this dataset's current scope. These decisions and the guide's approval status must be reported transparently.

## Stage 2 dataset preparation (reported results)

Primary dataset: Chula-RBC-12, pinned to commit `fa130f48135d79bbd69f8e540b533511017d6896`.

- 18,627 labelled single-cell crops across eight classes.
- Crops are 72 × 72 pixels, preserving native pixel scale.
- Split: 13,042 train, 1,867 validation, 3,718 test.
- Grouped by smear image and duplicate/near-duplicate groups.
- 22 identical image pairs handled; 38 conflicting cells removed.
- 9/9 Stage 2 tests reported passing.

The Stage 2 report identifies a significant stain/background shortcut risk: a background-colour-only probe reached 0.288 validation balanced accuracy, against 0.125 chance for eight classes. This risk motivates the colour-augmentation ablation and later background/Grad-CAM checks.

**Important limitations:** no patient or slide identifiers were available, so patient-level independence cannot be established. Some Chula fields are only partially annotated. Elliptocyte source labels occur in a relatively small image subset.

## Stage 3 CNN training and held-out test evaluation

A compact CNN baseline was evaluated and compared with deeper CNN training candidates. The candidate named `deeper_aug` was selected using validation macro-F1. The selected model was then evaluated on the held-out test split.

### Held-out test results

| Metric | Baseline CNN | Improved CNN (`deeper_aug`) |
|---|---:|---:|
| Accuracy | 76.63% | **87.22%** |
| Balanced accuracy | 61.39% | **80.46%** |
| Macro-F1 | 0.6093 | **0.8069** |

The improved model increased test accuracy by approximately 10.60 percentage points and macro-F1 by approximately 0.198. The held-out test set contains 3,718 images.

### Improved model: per-class test results

| Class | Precision | Recall | F1-score | Support |
|---|---:|---:|---:|---:|
| normal | 0.881 | 0.893 | 0.887 | 1,251 |
| macrocyte | 0.722 | 0.905 | 0.803 | 126 |
| microcyte | 0.614 | 0.467 | 0.531 | 92 |
| spherocyte | 0.870 | 0.949 | 0.908 | 689 |
| target | 0.930 | 0.914 | 0.922 | 536 |
| ovalocyte_elliptocyte | 0.925 | 0.852 | 0.887 | 635 |
| schistocyte | 0.792 | 0.704 | 0.746 | 179 |
| hypochromia | 0.794 | 0.752 | 0.773 | 210 |

**Remaining model limitations:** microcyte recall (0.467) and schistocyte recall (0.704) remain lower than several other classes. These class-wise errors and the Stage 2 stain/background shortcut risk should be discussed in the final analysis. The results are from this dataset split and do not establish clinical or patient-level generalization.

### Model artifacts and integration

The improved checkpoint is named `cnn_improved_v1.pt`, with its architecture and inference implementation in `model_v1.py`. These artifacts are shared through the project Google Drive for application integration; the binary checkpoint is not stored in this repository. The Gradio integration and end-to-end application testing are in progress.

## Research questions

1. How well does a compact CNN classify the selected eight morphology labels?
2. Does training-time colour augmentation affect validation macro-F1 and minority-class recall?
3. Does the model use stain/background cues rather than cell morphology?
4. What failure modes are visible through class-wise evaluation and Grad-CAM?

## Planned workflow

1. Dataset audit, deduplication, crop generation, EDA and frozen grouped split — Stage 2 prepared.
2. Sampled label review and guide approval of class-scope decisions — pending.
3. Compact CNN baseline and improved/colour-augmentation candidate comparison — completed; `deeper_aug` selected using validation macro-F1.
4. Held-out test evaluation and baseline comparison — completed; results reported above.
5. Background/Grad-CAM checks, further error analysis and conditional external validation — pending.
6. Gradio integration, end-to-end software tests and final documentation — in progress.

## Reproducibility principles

- Preserve the frozen split for all model comparisons.
- Apply augmentation to training data only.
- Use validation data for checkpoint and model selection.
- Use the test set only for final evaluation.
- Report macro-F1, balanced accuracy and per-class precision/recall/F1, not accuracy alone.
- Save seeds, configurations, checkpoints, training histories and metric files.
- Do not claim patient-level validation without patient identifiers.

## Google Colab data layout

The Stage 3 notebook expects this layout in the project folder:

```text
config.yaml
splits/group_split.csv
data/processed/manifest.csv
data/processed/crops/<class>/<cell_id>.png
results/stage3/
```

The Stage 2 ZIP supplied during project review includes code, splits, review sheets, figures and reports. It does **not** include the processed manifest or individual cell-crop files; these remain on the researcher's computer and must be supplied to Colab separately. Do not bypass the notebook's dataset integrity checks.

## Data handling and citation

Keep the raw dataset and generated crops outside Git unless their licensing, size and redistribution implications have been checked. Cite the Chula-RBC-12 dataset and its associated paper in all academic outputs. Preserve source dataset version and processing configuration.

## Project status

- Stage 1 research foundation: documented.
- Stage 2 preprocessing, EDA, frozen split and tests: reported complete.
- Stage 3 CNN baseline and improved model comparison: completed.
- Held-out test evaluation against baseline: completed.
- Improved model artifacts shared through project Drive: completed.
- Human label review and guide approval: pending.
- Background/Grad-CAM checks and further error analysis: pending.
- Gradio integration and end-to-end testing: in progress.
