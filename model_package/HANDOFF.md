# RBC CNN handoff

## Files
- `cnn_baseline_best.pt`: trained checkpoint; expected in `model_package/`.
- `model.py`: architecture, class order, preprocessing, load_model() and predict().
- `app.py`: Gradio application integrating the trained CNN.

## Class order
normal, macrocyte, microcyte, spherocyte, target, ovalocyte_elliptocyte, schistocyte, hypochromia

## Preprocessing
Single-cell 72x72 crop, RGB, torchvision ToTensor() (0-1). No mean/std normalisation and no augmentation at inference. Whole-smear images must be cropped into individual cells first; do not simply resize a smear.

## Training status
Selected baseline Experiment A, best validation macro-F1 0.6718 (epoch 23). Test accuracy 0.766, balanced accuracy 0.614, macro-F1 0.609. Microcyte test recall was 0.00; the model does not reliably detect microcytes.

## Intended use
Educational/research prototype only. Not for clinical diagnosis.
