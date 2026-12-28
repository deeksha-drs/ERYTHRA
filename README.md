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

## Research questions

1. How well does a compact CNN classify the selected eight morphology labels?
2. Does training-time colour augmentation affect validation macro-F1 and minority-class recall?
3. Does the model use stain/background cues rather than cell morphology?
4. What failure modes are visible through class-wise evaluation and Grad-CAM?

## Planned workflow

1. Dataset audit, deduplication, crop generation, EDA and frozen grouped split — Stage 2 prepared.
2. Sampled label review and guide approval of class-scope decisions — pending.
3. Compact CNN baseline and controlled colour-augmentation comparison.
4. Pretrained CNN and imbalance-aware experiments.
5. Held-out test evaluation, Grad-CAM, error analysis and conditional external validation.
6. Smear-image demo, software tests and final documentation.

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
- Human label review and guide approval: pending.
- Stage 3 CNN training: baseline Experiment A completed; best validation macro-F1 0.6718 (epoch 23). Baseline held-out test accuracy 0.766, balanced accuracy 0.614 and macro-F1 0.609. Microcyte test recall was 0.00; the model does not reliably detect microcytes.


## Gradio application (Member B)

The repository includes a Gradio interface and the trained baseline checkpoint.

### Repository layout

```text
app.py
model_package/
  model.py
  cnn_baseline_best.pt
  HANDOFF.md
```

### Run locally or in Colab

Install dependencies from the repository root:

```bash
pip install -r requirements.txt
python app.py
```

The app loads the checkpoint from `model_package/cnn_baseline_best.pt` and runs CPU inference.

**Input requirement:** upload one individual RBC crop of exactly 72 × 72 pixels. The app does not segment a whole-smear image. Do not resize an entire smear to 72 × 72 and treat the resulting output as a valid cell-level prediction.

**Model limitations:** the baseline is a research/education prototype, not a clinical diagnostic system. In the reported test results, microcyte recall was 0.00, so microcytes are not reliably detected. See `model_package/HANDOFF.md` for the inference details.
