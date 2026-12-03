# Presentation notebooks: reviewed_v3

The current corpus contains 11,000 reviewed decisions, including 1,000 independent
manual and 10,000 model-assisted human-reviewed decisions. There are 10,980 usable
rows: 10,735 training/CV and the preserved 245-row independent manual test.

1. `01_data_and_protocol.ipynb`: corpus, provenance, exclusions and video separation.
2. `02_model_comparison.ipynb`: eight systems, paired tests and confidence intervals.
3. `03_error_analysis.ipynb`: errors, classes, density and text length.
4. `04_training_and_demo.ipynb`: TF-IDF retraining and new-comment predictions.
5. `05_automatic_expansion.ipynb`: historical generation and review provenance.

Run from the project root with `.venv/Scripts/python.exe -m src notebooks`.
The first four notebooks use reviewed_v3. Notebook 05 explicitly distinguishes
historical generation metrics from the new training results. CV on the extension
is descriptive because its teacher-assisted labels predate the CV partitions.
The notebooks recreate disposable `reports/` figures and tables.
