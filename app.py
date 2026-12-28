import sys
import gradio as gr
import torch
from PIL import Image

MODEL_DIR = "model_package"
MODEL_PATH = f"{MODEL_DIR}/cnn_baseline_best.pt"
sys.path.insert(0, MODEL_DIR)

from model import load_model, predict, CLASS_NAMES

APP_TITLE = "RBC Morphology Classification"
RBC_CLASSES = CLASS_NAMES
device = "cpu"
model = load_model(MODEL_PATH, device=device)


def classify_rbc(image):
    if image is None:
        return None, "Please upload an RBC image.", "Not available"

    try:
        image = image.convert("RGB")
        width, height = image.size

        if image.size != (72, 72):
            return (
                image,
                f"Invalid image dimensions: {width} x {height}\n"
                "Please upload an individual RBC crop of exactly 72 x 72 pixels.",
                "Classification not performed."
            )

        probabilities = predict(model, image)
        predicted_class = max(probabilities, key=probabilities.get)
        confidence = probabilities[predicted_class] * 100
        sorted_probabilities = sorted(
            probabilities.items(), key=lambda item: item[1], reverse=True
        )

        result_text = (
            f"Predicted morphology: {predicted_class}\n"
            f"Confidence: {confidence:.2f}%\n\n"
            "Class probabilities:\n"
        )
        for name, probability in sorted_probabilities:
            result_text += f"{name}: {probability * 100:.2f}%\n"

        status = (
            "Image validation successful!\n"
            f"Image dimensions: {width} x {height}\n"
            "Image mode: RGB\n"
            f"Available classes: {len(RBC_CLASSES)}\n"
            "Model status: Loaded successfully\n"
            "Prediction: Completed"
        )
        return image, status, result_text

    except Exception as error:
        return None, f"Image processing error: {str(error)}", "Classification failed."


with gr.Blocks(title=APP_TITLE) as demo:
    gr.Markdown("# RBC Morphology Classification")
    gr.Markdown(
        "Upload an individual 72 x 72 pixel Red Blood Cell crop "
        "to classify its morphology using a trained CNN."
    )

    with gr.Row():
        with gr.Column():
            image_input = gr.Image(type="pil", label="Upload Individual RBC Crop")
            classify_button = gr.Button("Classify RBC", variant="primary")
        with gr.Column():
            image_preview = gr.Image(label="Image Preview")
            status_output = gr.Textbox(
                label="Image Validation and Model Status", lines=7
            )
            prediction_output = gr.Textbox(
                label="Classification Result", lines=12
            )

    gr.Markdown("### Supported morphology classes")
    gr.Markdown(", ".join(RBC_CLASSES))
    gr.Markdown(
        "**Disclaimer:** This is an educational research prototype, "
        "not a clinical diagnostic system. Predictions may be inaccurate."
    )

    classify_button.click(
        fn=classify_rbc,
        inputs=image_input,
        outputs=[image_preview, status_output, prediction_output]
    )


if __name__ == "__main__":
    demo.launch(share=True)
