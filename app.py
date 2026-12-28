import sys
import gradio as gr
import torch
from PIL import Image

# Model location in the repository
MODEL_DIR = "model_package"
MODEL_PATH = f"{MODEL_DIR}/cnn_baseline_best.pt"

sys.path.insert(0, MODEL_DIR)

from model import load_model, predict, CLASS_NAMES

# Project configuration
APP_TITLE = "RBC Morphology Classification"
RBC_CLASSES = CLASS_NAMES
TARGET_SIZE = (72, 72)

# Load the trained model once when the app starts.
device = "cpu"
model = load_model(MODEL_PATH, device=device)


def preprocess_image(image):
    """
    Convert an uploaded individual RBC image to RGB and resize it
    to the 72x72 input size required by the trained CNN.
    """
    if image is None:
        raise ValueError("Please upload an RBC image.")

    original_size = image.size
    image = image.convert("RGB")

    # Resize to the model's required input dimensions.
    # LANCZOS gives good downsampling quality.
    image = image.resize(TARGET_SIZE, Image.Resampling.LANCZOS)

    return image, original_size


def classify_rbc(image):
    if image is None:
        return None, "Please upload an individual RBC image.", "Not available"

    try:
        processed_image, original_size = preprocess_image(image)

        # Run trained CNN using the same RGB [0,1] preprocessing
        # expected by Member A's model.py.
        probabilities = predict(model, processed_image)

        predicted_class = max(probabilities, key=probabilities.get)
        confidence = probabilities[predicted_class] * 100

        sorted_probabilities = sorted(
            probabilities.items(),
            key=lambda item: item[1],
            reverse=True
        )

        result_text = (
            f"Predicted morphology: {predicted_class}\n"
            f"Confidence: {confidence:.2f}%\n\n"
            "Class probabilities:\n"
        )

        for name, probability in sorted_probabilities:
            result_text += f"{name}: {probability * 100:.2f}%\n"

        status = (
            "Image processing successful!\n"
            f"Original dimensions: {original_size[0]} x {original_size[1]}\n"
            "Converted image mode: RGB\n"
            "Model input dimensions: 72 x 72\n"
            f"Available classes: {len(RBC_CLASSES)}\n"
            "Model status: Loaded successfully\n"
            "Prediction: Completed"
        )

        return processed_image, status, result_text

    except Exception as error:
        return (
            None,
            f"Image processing error: {str(error)}",
            "Classification failed."
        )


with gr.Blocks(title=APP_TITLE) as demo:

    gr.Markdown("# RBC Morphology Classification")

    gr.Markdown(
        "Upload an image containing an individual Red Blood Cell. "
        "The app converts it to RGB and resizes it to 72 x 72 pixels "
        "before classification."
    )

    with gr.Row():

        with gr.Column():
            image_input = gr.Image(
                type="pil",
                label="Upload Individual RBC Image"
            )

            classify_button = gr.Button(
                "Classify RBC",
                variant="primary"
            )

        with gr.Column():
            image_preview = gr.Image(
                label="72 x 72 Model Input Preview"
            )

            status_output = gr.Textbox(
                label="Image Processing and Model Status",
                lines=7
            )

            prediction_output = gr.Textbox(
                label="Classification Result",
                lines=12
            )

    gr.Markdown("### Supported morphology classes")
    gr.Markdown(", ".join(RBC_CLASSES))

    gr.Markdown(
        "**Important:** Upload an image containing one individual RBC, "
        "not an entire blood-smear field. Resizing a whole smear does not "
        "isolate a cell and can produce misleading predictions."
    )

    gr.Markdown(
        "**Disclaimer:** This is an educational research prototype, "
        "not a clinical diagnostic system. Predictions may be inaccurate."
    )

    classify_button.click(
        fn=classify_rbc,
        inputs=image_input,
        outputs=[
            image_preview,
            status_output,
            prediction_output
        ]
    )


if __name__ == "__main__":
    demo.launch(share=True)
