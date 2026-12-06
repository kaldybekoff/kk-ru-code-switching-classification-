# Presentation notebooks: reviewed_v3

The author confirms manual annotation of all 11,000 decisions. There are 10,980 usable
rows: 10,735 training/CV and the preserved 245-row independent manual test.

1. `01_data_and_protocol.ipynb`: corpus, exclusions and video separation.
2. `02_model_comparison.ipynb`: eight systems, paired tests and confidence intervals.
3. `03_error_analysis.ipynb`: errors, classes, density and text length.
4. `04_training_and_demo.ipynb`: TF-IDF retraining and new-comment predictions.

Run from the project root with `.venv/Scripts/python.exe -m src notebooks`.
The four notebooks use reviewed_v3. CV is descriptive; the preserved video-disjoint holdout is the primary evaluation.
The notebooks recreate disposable `reports/` figures and tables.
