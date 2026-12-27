# Stage 3 — CNN baseline and colour-shortcut experiment

## Objective

Establish a reproducible compact-CNN baseline and test whether modest training-time colour augmentation changes performance. The Stage 2 background-only probe (balanced accuracy 0.288 vs 0.125 chance) is a shortcut warning, not proof that every CNN prediction uses colour.

## Data contract

Input manifest must include:

- `cell_id`
- `image`
- `group`
- `label`
- `split`

Frozen split file: `splits/group_split.csv`, columns `group`, `split`.

Crop path convention: `data/processed/crops/<label>/<cell_id>.png`.

Every crop must be readable and exactly 72 × 72 pixels. The manifest must contain exactly the eight configured labels and train/val/test splits. The notebook must verify that manifest group assignments exactly match the frozen split file and that no group overlaps splits.

## Experiment A — baseline

- Compact 3-block CNN, from scratch.
- RGB input, values scaled by ToTensor to [0,1].
- Cross-entropy loss, AdamW optimiser.
- Fixed seed 42 for this initial pilot.
- Early stopping/model selection on validation macro-F1.
- No class weighting or sampling in this initial baseline.

## Experiment B — colour augmentation

Identical model, split, optimiser, seed, batch size and training protocol. Apply modest colour jitter to training crops only. Validation and test crops remain unmodified. No geometric transforms or rescaling, since size differences carry information for macrocyte/microcyte labels.

## Evaluation

Select the run using validation macro-F1. Evaluate the selected checkpoint once on the held-out test set. Report:

- accuracy and balanced accuracy
- macro precision, macro recall and macro-F1
- per-class precision, recall, F1 and support
- confusion matrix
- train/validation loss and validation macro-F1 histories

## Interpretation cautions

- This one-seed run is a pilot, not a robust final comparison.
- Compare minority-class recall, not just accuracy.
- Colour augmentation may remove nuisance stain information but can also erase meaningful cues; it is not automatically beneficial.
- Do not claim shortcut learning is solved from this ablation alone. Further work should examine background masking, cell-only/segmented inputs and Grad-CAM, with careful controls.
- Reserve the test set for final reporting after model selection.
- State that no patient identifiers were available; image-group split does not prove patient-level independence.
- This is an educational research prototype, not a clinical diagnostic system.
