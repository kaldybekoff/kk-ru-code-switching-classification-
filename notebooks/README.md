# Presentation Notebooks · human_v2

The four core notebooks use the current manual data: 1,000 decisions, 980 usable
rows, 735 training/CV and 245 holdout examples. Older versions remain in
`reports/history/silver_v1/`.

1. [Data and protocol](01_data_and_protocol.ipynb): labels, class balance and leakage checks.
2. [Model comparison](02_model_comparison.ipynb): eight systems, metrics, 16 tests and confidence intervals.
3. [Error analysis](03_error_analysis.ipynb): class metrics, confusion matrices, density, length and current errors.
4. [Training and demo](04_training_and_demo.ipynb): retrain four TF-IDF systems and predict new texts.
5. [Automatic expansion](05_automatic_expansion.ipynb): 10,000 new pseudo-labels, confidence diagnostics and the combined export.

Outputs are saved in the `.ipynb` files. Each notebook runs independently from the
repository root or `notebooks/`, without raw/interim inputs or model caches. Select
the project `.venv` Python in VS Code.

```powershell
./.venv/Scripts/python.exe -m pip install -r requirements-notebooks.txt
./.venv/Scripts/python.exe -m src notebooks
```

Notebook 02 uses 10,000 resampling draws and can take a few minutes. `Run All` does
not retrain fastText or XLM-R; full commands are in notebook 04. Density remains an
automatic measurement, while all sentiment targets in human_v2 are manual labels.

Notebook 05 reads the saved expansion, verifies provenance and exclusion of test
videos, and shows confidence and model disagreement. These pseudo-labels do not
replace the manual data in notebooks 01–04 or establish improved model quality.
Original research comments and Kazakh–Russian demo inputs retain their source language.
