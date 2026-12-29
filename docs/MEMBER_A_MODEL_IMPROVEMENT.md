# Member A — CNN Model Improvement and Evaluation

**Contributor:** Deeksha (Member A)  
**Project:** RBC Morphology Abnormality Detection Using Machine Learning  
**Date:** 29 December 2026

## Work completed

- Developed and compared improved CNN training candidates against the baseline model.
- Selected the `deeper_aug` candidate using validation macro-F1.
- Evaluated the selected model on the held-out test set and compared it with the baseline.
- Preserved the original baseline checkpoint separately.
- Prepared the improved model artifacts for handover to Member B for Gradio integration.

## Eight classification classes

0. normal
1. macrocyte
2. microcyte
3. spherocyte
4. target
5. ovalocyte_elliptocyte
6. schistocyte
7. hypochromia

## Held-out test results

| Metric | Baseline | Improved model |
|---|---:|---:|
| Accuracy | 76.63% | 87.22% |
| Balanced accuracy | 61.39% | 80.46% |
| Macro-F1 | 0.6093 | 0.8069 |

The improved model increased test accuracy by approximately 10.60 percentage points and macro-F1 by approximately 0.198.

## Class-wise test results — improved model

| Class | Precision | Recall | F1-score | Support |
|---|---:|---:|---:|---:|
| normal | 0.881 | 0.893 | 0.887 | 1251 |
| macrocyte | 0.722 | 0.905 | 0.803 | 126 |
| microcyte | 0.614 | 0.467 | 0.531 | 92 |
| spherocyte | 0.870 | 0.949 | 0.908 | 689 |
| target | 0.930 | 0.914 | 0.922 | 536 |
| ovalocyte_elliptocyte | 0.925 | 0.852 | 0.887 | 635 |
| schistocyte | 0.792 | 0.704 | 0.746 | 179 |
| hypochromia | 0.794 | 0.752 | 0.773 | 210 |

## Handover artifacts

The improved checkpoint is named `cnn_improved_v1.pt` and uses the improved architecture in `model_v1.py`. These model artifacts are stored/shared separately through the project Google Drive because trained checkpoint files are binary artifacts and should not be added through this text-file commit.

**Integration note:** Member B should load the improved architecture and checkpoint together, preserve the eight-class order above, and verify the 72 × 72 RGB preprocessing before final Gradio testing.

## Remaining validation note

Microcyte recall (0.467) and schistocyte recall (0.704) remain comparatively lower than the other classes. These limitations should be acknowledged in the project report.
