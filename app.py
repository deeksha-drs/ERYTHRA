"""ERYTHRA Gradio interface."""
import os
from collections import Counter
import gradio as gr
import pandas as pd
import core

CSS = """.gradio-container{max-width:1080px!important;margin:auto!important}
#brand{border-left:10px solid #a8324a;padding:4px 16px}
#brand h1{font-size:2.4rem;letter-spacing:.12em;margin:0}"""
DISCLAIMER = 'Research and education prototype. Not for diagnosis. Confidence is the model’s score, not clinical certainty.'
COLS = ['File', 'Status', 'Predicted class', 'Confidence']
METRICS = """| Test set, 3,718 cells | Improved | Baseline |
|---|---|---|
| Accuracy | 0.872 | 0.766 |
| Balanced accuracy | 0.805 | 0.614 |
| Macro F1 | 0.807 | 0.609 |
| Microcyte recall | 0.467 | 0.000 |"""


def build(model_root=None):
    model, name = core.load_model(model_root or os.getenv('ERYTHRA_MODELS', '.'))

    def run(paths):
        if not paths:
            raise gr.Error('Add at least one cell image first.')
        try:
            rows = core.analyse(model, paths)
        except ValueError as e:
            raise gr.Error(str(e))
        ok = [r for r in rows if 'label' in r]
        counts = Counter(r['label'] for r in ok)
        summary = (f'**{len(rows)}** uploaded · **{len(ok)}** analysed · **{len(rows) - len(ok)}** rejected · '
                   f'**{len(ok) - counts["normal"]}** predicted as a class other than normal\n\n'
                   'The model often misses microcytes, so a low microcyte count does not rule them out.')
        table = [[r['file'], r['status'], r.get('label', ''),
                  f"{r['confidence']:.1%}" if 'label' in r else ''] for r in rows]
        gallery = [(r['image'], f"{r['label']} {r['confidence']:.0%}") for r in ok]
        chart = pd.DataFrame({'class': core.CLASSES, 'cells': [counts[c] for c in core.CLASSES]})
        first = ok[0]['probs'] if ok else None
        return summary, chart, gallery, first, table, core.export_csv(rows, name), [r['probs'] for r in ok]

    def pick(probs, event: gr.SelectData):
        return probs[event.index]

    with gr.Blocks(title='ERYTHRA', css=CSS, delete_cache=(3600, 3600),
                   theme=gr.themes.Soft(primary_hue='blue', neutral_hue='slate')) as app:
        gr.HTML('<div id="brand"><h1>ERYTHRA</h1><p>AI-Powered RBC Morphology Analysis</p></div>')
        gr.Markdown(DISCLAIMER)
        state = gr.State([])
        with gr.Tabs() as tabs:
            with gr.Tab('Home', id='home'):
                gr.Markdown('## Classify red blood cell shape from single-cell images\n'
                            'Upload cropped cells, and a neural network assigns each to one of eight morphology classes.\n\n'
                            '1. Crop each cell to 72×72 pixels, the same way as the training data.\n'
                            '2. Upload one or many PNG, JPEG, BMP or TIFF files (1 MB each, 200 at most).\n'
                            '3. Review the predictions and download a CSV.\n\n'
                            'Whole smear images are not supported.')
                start = gr.Button('Analyse cells', variant='primary')
            with gr.Tab('Analyse', id='analyse'):
                files = gr.File(label='Drop single-cell crops here', file_count='multiple',
                                file_types=['.png', '.jpg', '.jpeg', '.bmp', '.tif', '.tiff'])
                with gr.Row():
                    go = gr.Button('Analyse', variant='primary')
                    reset = gr.Button('Reset')
                summary = gr.Markdown()
                chart = gr.BarPlot(x='class', y='cells', title='Predicted class counts',
                                   x_label_angle=-35, sort=core.CLASSES)
                with gr.Row():
                    gallery = gr.Gallery(label='Select a cell to see its probabilities', columns=4)
                    probs = gr.Label(label='Class probabilities', num_top_classes=8)
                table = gr.Dataframe(headers=COLS, interactive=False, wrap=True)
                download = gr.File(label='Results CSV')
            with gr.Tab('Model', id='model'):
                gr.Markdown(f'**Loaded now:** {name} model on {core.DEVICE}.\n\n'
                            'Compact CNN (4 convolution blocks; baseline has 3). Input is a 72×72 RGB crop scaled to 0–1.\n\n'
                            f'**Classes:** {", ".join(core.CLASSES)}\n\n{METRICS}\n\n'
                            '**Limits:** microcyte detection is weak, and every image is forced into one of the eight classes, even if it is not a red cell.')
            with gr.Tab('About', id='about'):
                gr.Markdown('ERYTHRA is a student research project exploring automated RBC morphology classification.\n\n'
                            '**Built with** Python, PyTorch and Gradio.\n\n'
                            '**Intended use:** teaching, demonstration and research. Do not upload patient-identifiable data, '
                            'and do not base any medical decision on its output.')
        outputs = [summary, chart, gallery, probs, table, download, state]
        start.click(lambda: gr.Tabs(selected='analyse'), None, tabs)
        go.click(run, files, outputs)
        files.change(lambda: [None] * 6 + [[]], None, outputs)  # never show stale results
        reset.click(lambda: None, None, files)
        gallery.select(pick, state, probs)
    return app


if __name__ == '__main__':
    build().launch(max_file_size='1mb', share=False, show_error=False)
