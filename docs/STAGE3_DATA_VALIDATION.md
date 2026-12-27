# Stage 3 — Data package integrity validation

**Status: PASS for file integrity and split consistency.**  
**Scope: technical validation only; not clinical label adjudication.**

The supplied manifest and crop archive were checked before CNN training.

## Results

| Check | Result |
|---|---:|
| Manifest rows | 18,627 |
| Unique cell IDs | 18,627 |
| Missing manifest values | 0 |
| Expected morphology classes | 8 / 8 present |
| Crop PNG files in archive | 18,627 |
| Crop files missing from archive | 0 |
| Crop files not listed in manifest | 0 |
| Unreadable/corrupt PNG files | 0 |
| Crops not sized 72 × 72 | 0 |
| Frozen group assignments | 571 |
| Groups missing from frozen split | 0 |
| Manifest/frozen split mismatches | 0 |
| ZIP integrity test | PASS |

The manifest split counts are:

- Training: 13,042
- Validation: 1,867
- Test: 3,718

All crop paths follow `crops/<label>/<cell_id>.png` and match the manifest exactly.

## Interpretation and limitations

These checks establish that the submitted crop archive and manifest are internally complete and consistent with the frozen group split. They do **not** establish that each morphology label is clinically correct. The sampled human label review and guide approval of class-scope decisions remain open.

The Stage 2 background-colour shortcut finding (validation balanced accuracy 0.288 versus chance 0.125 for eight classes) remains an active research risk. The planned colour-augmentation ablation is an investigation, not proof that shortcut learning has been eliminated.

## Training gate

The dataset integrity gate is passed. Proceed to the compact CNN baseline and controlled colour-augmentation experiment using the same frozen split. Select checkpoints using validation macro-F1. Reserve the held-out test split for final evaluation only.

This project is an educational research prototype, not a clinical diagnostic tool.
