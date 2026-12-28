"""CompactRBC_CNN, copied from the Stage 3 training notebook (Experiment A, baseline)."""
import torch
from torch import nn
from torchvision import transforms
from PIL import Image

CLASS_NAMES = [
    "normal", "macrocyte", "microcyte", "spherocyte",
    "target", "ovalocyte_elliptocyte", "schistocyte", "hypochromia"
]


class ConvBlock(nn.Module):
    def __init__(self, in_ch, out_ch):
        super().__init__()
        self.block = nn.Sequential(
            nn.Conv2d(in_ch, out_ch, kernel_size=3, padding=1, bias=False),
            nn.BatchNorm2d(out_ch),
            nn.ReLU(inplace=True),
            nn.MaxPool2d(2)
        )

    def forward(self, x):
        return self.block(x)


class CompactRBC_CNN(nn.Module):
    def __init__(self, n_classes=8):
        super().__init__()
        self.features = nn.Sequential(
            ConvBlock(3, 32), ConvBlock(32, 64), ConvBlock(64, 128)
        )
        self.pool = nn.AdaptiveAvgPool2d(1)
        self.classifier = nn.Sequential(
            nn.Flatten(), nn.Dropout(0.30), nn.Linear(128, 64),
            nn.ReLU(inplace=True), nn.Dropout(0.20), nn.Linear(64, n_classes)
        )

    def forward(self, x):
        return self.classifier(self.pool(self.features(x)))


def load_model(path="cnn_baseline_best.pt", device="cpu"):
    ckpt = torch.load(path, map_location=device)
    assert ckpt["class_names"] == CLASS_NAMES
    model = CompactRBC_CNN(len(CLASS_NAMES)).to(device)
    model.load_state_dict(ckpt["model_state_dict"])
    return model.eval()


to_tensor = transforms.ToTensor()


def predict(model, image: Image.Image):
    """image must be a single-cell 72x72 crop, not a whole smear."""
    if image.size != (72, 72):
        raise ValueError(f"Expected a 72x72 single-cell crop, got {image.size}")
    x = to_tensor(image.convert("RGB")).unsqueeze(0)
    x = x.to(next(model.parameters()).device)
    with torch.no_grad():
        probs = model(x).softmax(1)[0]
    return {name: float(p) for name, p in zip(CLASS_NAMES, probs)}
