# Job NER Extractor

Paste a job post and get its role, technologies, salary and conditions, marked in the text itself and listed as structured data. Works with posts in Portuguese, English, Spanish and French.

**[Open the demo](https://ed7-gamedev.github.io/job-ner-extractor/)**. It runs entirely in the browser, so the text never leaves your device.

## How it works

Each layer handles what it does best, and a merger resolves the overlaps:

1. **Rules** find patterns such as salary, years of experience, contract type, dates and contacts.
2. **Ontology** recognizes known technologies and roles, including aliases in the four languages.
3. **Transformer** (XLM-RoBERTa fine-tuned for NER) looks for entities the first two do not know.

Every entity in the result says which layer found it, with its exact position in the original text.

On the website, the same Python code runs through [Pyodide](https://pyodide.org) and the transformer through [ONNX Runtime Web](https://onnxruntime.ai). The model is large, so it is only downloaded if you ask for it.

## Run it locally

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Open `http://localhost:8000` for the interface or `http://localhost:8000/docs` for the API.

The transformer is loaded from the folder set as `ner.model_path` in `config/settings.yaml`. Without it, rules and ontology still work.

To test from the terminal:

```bash
python infer.py --text "Senior Python Developer, 5 years of experience with Django and AWS. Salary: $5,000 per month."
```

## Tests

```bash
python -m pytest tests
npm ci && npm test
```

## Publishing

Every push to `main` runs the tests and publishes the site (`.github/workflows/site.yml`).

To publish or replace the model, create a release whose tag starts with `model-` (for example, `model-v1`) and attach these files from the trained checkpoint:

- `model.safetensors`
- `config.json`
- `tokenizer.json`
- `tokenizer_config.json`

GitHub Actions converts it to INT8 ONNX, compares its predictions with the original and publishes the site again. If the conversion fails, the site is still published, without the model.

## Project structure

```text
src/            extraction pipeline
config/         labels, source priorities and settings
web/            interface, shared by the website and the local server
scripts/        site build and model conversion
training/       dataset preparation and training notebook
evaluation/     metrics and benchmark
tests/          Python and JavaScript tests
```

To prepare training data, see the [dataset guide](./DATASET_GUIDE.md).
