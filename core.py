"""ERYTHRA model loading, validation, inference and export (no UI code)."""
import csv, tempfile
from pathlib import Path
import numpy as np, torch
from PIL import Image
from torch import nn

CLASSES = ['normal', 'macrocyte', 'microcyte', 'spherocyte',
           'target', 'ovalocyte_elliptocyte', 'schistocyte', 'hypochromia']
SIZE, MAX_BYTES, MAX_FILES = (72, 72), 1_000_000, 200
FILES = {'improved': 'cnn_improved_v1.pt', 'baseline': 'cnn_baseline_best.pt'}
DEVICE = 'cuda' if torch.cuda.is_available() else 'cpu'


class ConvBlock(nn.Module):
    def __init__(self, i, o):
        super().__init__()
        self.block = nn.Sequential(nn.Conv2d(i, o, 3, padding=1, bias=False),
                                   nn.BatchNorm2d(o), nn.ReLU(inplace=True), nn.MaxPool2d(2))

    def forward(self, x):
        return self.block(x)


class RBCNet(nn.Module):
    def __init__(self, blocks):
        super().__init__()
        ch = [3, 32, 64, 128, 128][:blocks + 1]
        self.features = nn.Sequential(*[ConvBlock(a, b) for a, b in zip(ch[:-1], ch[1:])])
        self.pool = nn.AdaptiveAvgPool2d(1)
        self.classifier = nn.Sequential(nn.Flatten(), nn.Dropout(0.30), nn.Linear(128, 64),
                                        nn.ReLU(inplace=True), nn.Dropout(0.20), nn.Linear(64, 8))

    def forward(self, x):
        return self.classifier(self.pool(self.features(x)))


def _read(path):
    safe = [np._core.multiarray.scalar, np.dtype, np.dtypes.Float64DType]
    with torch.serialization.safe_globals(safe):
        return torch.load(path, map_location=DEVICE, weights_only=True)


def load_model(root):
    """Return (model, name). Tries the improved model first, then the baseline."""
    problems = []
    for name, filename in FILES.items():
        found = sorted(Path(root).rglob(filename))
        if not found:
            problems.append(f'{filename}: not found')
            continue
        try:
            ck = _read(found[0])
            if ck['class_names'] != CLASSES:
                raise ValueError('class order differs')
            model = RBCNet(ck.get('blocks', 3)).to(DEVICE)
            model.load_state_dict(ck['model_state_dict'])
            return model.eval(), name
        except Exception as e:
            problems.append(f'{filename}: could not load ({type(e).__name__})')
    raise RuntimeError('No usable model. ' + '; '.join(problems))


def read_crop(path):
    """Validate one upload and return it as RGB, or raise ValueError with a readable reason."""
    if Path(path).stat().st_size > MAX_BYTES:
        raise ValueError('File is larger than 1 MB')
    try:
        with Image.open(path) as im:
            if im.format not in {'PNG', 'JPEG', 'BMP', 'TIFF'}:
                raise ValueError('Unsupported format')
            if im.size != SIZE:
                raise ValueError(f'Needs a 72×72 single-cell crop, got {im.width}×{im.height}')
            return im.convert('RGB')
    except ValueError:
        raise
    except Exception:
        raise ValueError('Not a readable image')


@torch.inference_mode()
def analyse(model, paths):
    """One code path for single and batch input. A bad file never stops the rest."""
    if len(paths) > MAX_FILES:
        raise ValueError(f'Upload at most {MAX_FILES} images at a time')
    rows, good = [], []
    for p in paths:
        row = {'file': Path(p).name, 'status': 'ok'}
        try:
            good.append((row, read_crop(p)))
        except (ValueError, OSError) as e:
            row['status'] = str(e) if isinstance(e, ValueError) else 'Could not open file'
        rows.append(row)
    for i in range(0, len(good), 64):
        chunk = good[i:i + 64]
        x = torch.from_numpy(np.stack([np.array(im) for _, im in chunk]))
        x = x.permute(0, 3, 1, 2).float().div(255).to(DEVICE)
        for (row, im), pr in zip(chunk, model(x).softmax(1).cpu().tolist()):
            k = int(np.argmax(pr))
            row.update(label=CLASSES[k], confidence=pr[k], probs=dict(zip(CLASSES, pr)), image=im)
    return rows


def export_csv(rows, model_name):
    f = tempfile.NamedTemporaryFile('w', newline='', suffix='.csv', prefix='erythra_', delete=False)
    with f:
        w = csv.writer(f)
        w.writerow(['file', 'status', 'predicted_class', 'confidence_percent', 'model'])
        for r in rows:
            name = "'" + r['file'] if r['file'].startswith(('=', '+', '-', '@')) else r['file']
            conf = f"{r['confidence'] * 100:.2f}" if 'label' in r else ''
            w.writerow([name, r['status'], r.get('label', ''), conf, model_name])
    return f.name
