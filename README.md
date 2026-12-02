# Kazakh–Russian Code-Switched Sentiment Classification

**Current experiment: human_v2. All 1,000 sampled comments were manually annotated by the user.**
The initial 100 labels were combined with the completed blind queue of 900.
Nineteen `skip` decisions and one pre-existing technical exclusion remain outside modeling.
The 980 usable rows are split into **735 training/CV examples and 245 holdout examples**, with disjoint videos.

Highest observed test macro-F1: **fastText + logistic regression, 0.583; accuracy, 0.592**.
Two of 16 paired comparisons are significant after Holm correction. Both involve
the low macro-F1 of XLM-R + SVM. The difference between fastText + LR and XLM-R + LR
is not statistically significant (Holm p = 1.000).

## Open for the presentation

| Notebook | Contents |
|---|---|
| [01 · Data and protocol](notebooks/01_data_and_protocol.ipynb) | Manual corpus, class distributions, frozen partitions and video-leakage checks |
| [02 · Model comparison](notebooks/02_model_comparison.ipynb) | Eight systems, CV/holdout metrics, precision/recall/F1, intervals and tests |
| [03 · Error analysis](notebooks/03_error_analysis.ipynb) | Confusion matrices, negative class, density, length and actual errors |
| [04 · Training and demo](notebooks/04_training_and_demo.ipynb) | TF-IDF retraining, frozen-prediction checks and new comments |
| [05 · Automatic expansion](notebooks/05_automatic_expansion.ipynb) | 10,000 automatic labels, provenance, confidence and the 11,000-row combined export |

[Final report](reports/final_report.md) · [Error analysis](reports/error_analysis.md) ·
[Manual annotation completion](reports/annotation_completion.md) ·
[Project plan](PROJECT_PLAN.md) · [Defense notes](reports/defense_notes.md)

## Results using human labels

| Representation | Classifier | CV macro-F1 | Accuracy | Macro precision | Macro recall | Test macro-F1 |
|---|---|---:|---:|---:|---:|---:|
| Word TF-IDF | logreg | 0.479 | 0.514 | 0.492 | 0.491 | 0.489 |
| Word TF-IDF | svm | 0.462 | 0.514 | 0.479 | 0.473 | 0.475 |
| Character TF-IDF | logreg | 0.553 | 0.563 | 0.529 | 0.531 | 0.528 |
| Character TF-IDF | svm | 0.554 | 0.567 | 0.523 | 0.512 | 0.508 |
| fastText | logreg | 0.562 | 0.592 | 0.595 | 0.597 | 0.583 |
| fastText | svm | 0.573 | 0.596 | 0.577 | 0.585 | 0.578 |
| Frozen XLM-R | logreg | 0.497 | 0.576 | 0.577 | 0.579 | 0.566 |
| Frozen XLM-R | svm | 0.342 | 0.531 | 0.578 | 0.429 | 0.404 |

CV reports pooled out-of-fold predictions for 735 training comments. The final linear
classifiers are refitted on all 735 rows and evaluated on 245 comments from 49 other
videos. Scores use three fixed classes and macro-F1. Read the point-estimate ranking
alongside paired tests and confidence intervals.

## Run

```powershell
python -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements-notebooks.txt
./.venv/Scripts/python.exe -m src notebooks
./.venv/Scripts/python.exe -m src compare
./.venv/Scripts/python.exe -m src demo 'Керемет, өте қызықты шығарылым болды!'
./.venv/Scripts/python.exe -m unittest discover -s tests -v
```

The notebooks run independently without raw/interim data, YouTube access or model
caches. Select `.venv/Scripts/python.exe` as the kernel. Notebook 04 actually retrains
four TF-IDF systems. The full fastText/XLM-R grid runs separately:

```powershell
./.venv/Scripts/python.exe -m pip install -r requirements.txt
$env:PYTHONHASHSEED = '2026'
$env:HF_HUB_OFFLINE = '1'
New-Item -ItemType Directory -Force data/interim/rerun | Out-Null
./.venv/Scripts/python.exe -m src cv --fasttext-training-videos --labeled data/labeled/human_v2/corpus.csv --folds data/labeled/human_v2/folds.json --reps tfidf_word tfidf_char xlmr fasttext --clf logreg svm --out data/interim/rerun/human_v2_cv.csv
./.venv/Scripts/python.exe -m src train --fasttext-training-videos --train data/labeled/human_v2/train.csv --test data/labeled/human_v2/holdout.csv --protocol human_v2 --reps tfidf_word tfidf_char xlmr fasttext --clf logreg svm --out data/interim/rerun/human_v2_holdout.csv
```

fastText needs the local cleaned corpus and uses only training-video text, excluding
all sampled IDs. XLM-R uses a pinned checkpoint, 256-token truncation and mean pooling,
with no fine-tuning. TF-IDF is fitted inside each training partition. The demo uses
character TF-IDF + LR. Classifiers use `C=1`, class weights and seed 2026.

## Structure

```text
notebooks/                          # five executed notebooks
src/collect/                        # YouTube collection
src/preprocess/                     # cleaning, sampling and density
src/annotate/                       # manual queues, imports and automatic-label history
src/features/                       # four text representations
src/models/                         # cross-validation, holdout training and demo
src/eval/                           # metrics, statistics, analysis and validation
src/legacy/                         # historical pilot tools
data/labeled/human_v2/              # current manual data, frozen partitions and predictions
data/labeled/project_annotations.csv # all 1,000 manual decisions and label provenance
data/labeled/expanded_10000/         # separate automatic extension and combined export
reports/figures/                    # current slide-ready PNGs
reports/tables/                     # current CSVs, tests and input hashes
reports/history/silver_v1/          # previous experiment snapshots
```

The former `corpus_silver*`, `folds_silver.json`, `human_review/` and `auxiliary_review/`
remain historical artifacts. The new version has different training labels and splits;
the change in scores is not a paired estimate of the effect of manual annotation.
`data/labeled/active_experiment.json` selects the current experiment.

## Limitations

One person supplied all manual sentiment labels. A second annotator is not required
by the agreed protocol, and human–human agreement was not measured. Density is automatic,
and the main sample is enriched for language mixing. Model configurations come from
the previous stage, so this holdout comparison is retrospective and exploratory.
Credentials, original downloads and the working annotation queue stay local.
Original Kazakh–Russian comments and example inputs remain in their source languages.

## Additional 10,000 automatic labels

A model trained on human labels annotated **10,000 new comments** from training videos.
The combined export has **11,000 decisions: 1,000 human + 10,000 automatic**.
The new labels have not been added to the current model-comparison experiment and do
not change its evaluation metrics.

[Combined 11,000-row export](data/labeled/expanded_10000/combined_with_manual.csv) ·
[10,000 new labels](data/labeled/expanded_10000/annotations.csv) ·
[Expansion report and limitations](reports/automatic_expansion.md) ·
[Notebook 05](notebooks/05_automatic_expansion.ipynb)

All 49 holdout videos and original manual IDs are excluded. fastText + LR uses 735
manual training targets. Outputs retain probabilities, label source, text hashes and
disagreement with character TF-IDF. Confidence is uncalibrated; 7,217 rows have low
model confidence under the stated diagnostic threshold.

```powershell
$env:PYTHONHASHSEED = '2026'
./.venv/Scripts/python.exe -u -m src expand --count 10000
```
