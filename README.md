# ERYTHRA
### AI-Powered Red Blood Cell (RBC) Morphology Classification

[![GitHub Release](https://img.shields.io/github/v/release/deeksha-drs/RBC-Classification-)](https://github.com/deeksha-drs/RBC-Classification-/releases/tag/v1.0.0) [![License](https://img.shields.io/badge/License-not%20specified-lightgrey)](https://github.com/deeksha-drs/RBC-Classification-)

**Latest release:** [ERYTHRA v1.0.0 – Initial Release](https://github.com/deeksha-drs/RBC-Classification-/releases/tag/v1.0.0) · **Model checkpoint:** [cnn_improved_v1.pt](https://github.com/deeksha-drs/RBC-Classification-/releases/download/v1.0.0/cnn_improved_v1.pt)

ERYTHRA is a student research and education prototype that uses a compact convolutional neural network (CNN) to classify **single-cell red blood cell image crops** into eight morphology classes.

> **Research and education only. Not a clinical diagnostic system.** Model confidence is a score, not clinical certainty. Do not use outputs for diagnosis, treatment, or other medical decisions.

## Application preview

Application screenshots will be added here after the final Gradio interface screenshots are supplied:
- Home / upload screen
- Prediction results and class-probability view
- Model information screen

## Features

- Classifies one or multiple single-cell RBC crops.
- Supports PNG, JPEG, BMP and TIFF images.
- Validates image type, file size and dimensions before inference.
- Displays predicted class, confidence, predicted-class counts and per-image probabilities.
- Exports prediction results as a CSV file.
- Tries the improved CNN checkpoint first and falls back to the baseline checkpoint if the improved checkpoint is unavailable or cannot be loaded.

## Eight supported classes

1. `normal`
2. `macrocyte`
3. `microcyte`
4. `spherocyte`
5. `target`
6. `ovalocyte_elliptocyte`
7. `schistocyte`
8. `hypochromia`

The current mapping combines the source ovalocyte and elliptocyte labels. The current dataset does not provide a sickle-cell class; sickle-cell classification is therefore outside the project's scope.

## Model evaluation

The held-out test split contains 3,718 cell images.

| Metric | Baseline CNN | Improved CNN |
|---|---:|---:|
| Accuracy | 76.63% | **87.22%** |
| Balanced accuracy | 61.39% | **80.46%** |
| Macro-F1 | 0.6093 | **0.8069** |

The improved model was selected using validation macro-F1 and then evaluated on the held-out test set. The improved model's microcyte recall remains limited (0.467), so predictions for this class require particular caution. These results describe this dataset split and do not establish patient-level or clinical generalization.

## Repository structure

```text
.
├── app.py                 # Gradio user interface
├── core.py                # Model architecture, loading, validation and inference
├── requirements.txt       # Python dependencies
├── models/
│   ├── cnn_improved_v1.pt # Improved model checkpoint (download separately)
│   └── cnn_baseline_best.pt # Optional baseline checkpoint
├── docs/
│   ├── MEMBER_A_MODEL_IMPROVEMENT.md
│   ├── STAGE3_DATA_VALIDATION.md
│   └── STAGE3_PROTOCOL.md
└── README.md
```

The trained model checkpoint is distributed as an asset of the [v1.0.0 GitHub Release](https://github.com/deeksha-drs/RBC-Classification-/releases/tag/v1.0.0), rather than being committed to the source repository. Download it using the instructions below and place it in a local `models/` directory. The application searches recursively under the model directory.

## Setup and run locally

### 1. Clone the repository

```bash
git clone https://github.com/deeksha-drs/RBC-Classification-.git
cd RBC-Classification-
```

### 2. Create and activate a virtual environment

**Windows (PowerShell):**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

For GPU-enabled PyTorch, install the PyTorch build appropriate for your CUDA version using the official PyTorch installation selector. CPU inference is supported as well.

### 4. Download the trained model checkpoint

The improved checkpoint is attached to the public [ERYTHRA v1.0.0 release](https://github.com/deeksha-drs/RBC-Classification-/releases/tag/v1.0.0). Download it into the `models/` directory using the command for your operating system.

**Windows (PowerShell):**

```powershell
New-Item -ItemType Directory -Force -Path models
Invoke-WebRequest -Uri "https://github.com/deeksha-drs/RBC-Classification-/releases/download/v1.0.0/cnn_improved_v1.pt" -OutFile "models/cnn_improved_v1.pt"
```

**macOS / Linux:**

```bash
mkdir -p models
curl -L "https://github.com/deeksha-drs/RBC-Classification-/releases/download/v1.0.0/cnn_improved_v1.pt" -o "models/cnn_improved_v1.pt"
```

After downloading, the file should be available at:

```text
models/cnn_improved_v1.pt
```

The application can optionally use `cnn_baseline_best.pt` as a fallback if that file is supplied separately. The improved checkpoint above is the model included with the v1.0.0 release.

### 5. Launch ERYTHRA

```bash
python app.py
```

Open the local Gradio URL printed in the terminal (usually `http://127.0.0.1:7860`).

## Using the application

1. Open the **Home** tab and select **Analyse cells**.
2. In the **Analyse** tab, upload one or more cropped RBC images.
3. Each image must be a **72 × 72 pixel single-cell crop**. Whole-smear images are not supported.
4. Supported formats: PNG, JPG/JPEG, BMP and TIFF.
5. Each file must be at most 1 MB; up to 200 images can be processed per batch.
6. Select **Analyse** to run inference.
7. Review the predicted class, confidence, predicted-class count chart and per-image results.
8. Select a cell in the gallery to inspect its class probabilities.
9. Download the CSV results if needed.

The model assigns every valid uploaded image to one of the eight classes. It does not independently verify that an upload is a red blood cell, so non-RBC images may also receive a class prediction.

## Technical overview

- **Interface:** Gradio
- **Deep learning:** PyTorch
- **Image handling:** Pillow and NumPy
- **Result table/chart:** pandas and Gradio components
- **Input:** RGB, 72 × 72 pixels, values scaled to 0–1
- **Architecture:** compact CNN with convolution blocks, batch normalization, ReLU and max pooling, followed by adaptive average pooling and a fully connected classifier
- **Inference:** improved checkpoint preferred; baseline fallback supported

## Research scope and limitations

Primary dataset: Chula-RBC-12, pinned in the research workflow to commit `fa130f48135d79bbd69f8e540b533511017d6896`.

Reported dataset preparation:
- 18,627 labelled single-cell crops across eight classes.
- Split: 13,042 training, 1,867 validation and 3,718 test images.
- Crops are 72 × 72 pixels.
- Grouped by smear image and duplicate/near-duplicate groups.
- 22 identical image pairs handled and 38 conflicting cells removed.
- Stage 2 validation reported 9/9 tests passing.

Important research limitations:
- Patient and slide identifiers were unavailable, so patient-level independence cannot be established.
- A background-colour-only probe indicated stain/background shortcut risk; further background and Grad-CAM analysis remains important.
- Microcyte recall is relatively low (0.467); schistocyte recall is also lower than several other classes (0.704).
- Some source dataset fields are partially annotated and elliptocyte examples occur in a relatively small image subset.
- The application forces each valid input into one of the eight classes, including images that may not be RBCs.

## Reproducibility

- Keep the frozen grouped split unchanged for model comparisons.
- Apply data augmentation to training data only.
- Use validation data for model/checkpoint selection.
- Reserve the test split for final evaluation.
- Report macro-F1, balanced accuracy and per-class metrics alongside accuracy.
- Preserve seeds, configurations, checkpoints, training histories and evaluation outputs.
- Do not claim patient-level validation without patient identifiers.

## Data handling and citation

Do not commit raw datasets, generated cell crops, patient-identifiable data or large model checkpoints without checking their licensing, privacy, size and redistribution implications. Cite the Chula-RBC-12 dataset and its associated publication in academic outputs, and preserve the dataset version and preprocessing configuration.

## Disclaimer

ERYTHRA is intended for teaching, demonstration and research only. Do not upload patient-identifiable information. Do not use its predictions or confidence scores to make medical decisions.
