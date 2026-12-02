> Historical experiment. Current results: [human_v2](../../final_report.md).


# Historical Kazakh–Russian Sentiment Experiment · silver_v1

This snapshot predates the completed 900-comment manual queue. Training targets are
automatic silver labels; the main evaluation uses 96 usable human decisions from
100 blind reviews by one person. The complete annotation export at this stage contains
100 human and 900 automatic decisions, with explicit sources.

## Presentation notebooks

1. [Data and protocol](notebooks/01_data_and_protocol.ipynb).
2. [Eight-system comparison](notebooks/02_model_comparison.ipynb).
3. [Error analysis](notebooks/03_error_analysis.ipynb).
4. [Retraining and demo](notebooks/04_training_and_demo.ipynb).

These are historical snapshots. Use the current notebooks at the repository root for
human_v2. Archived notebooks retain old outputs and may use shared export destinations;
do not rerun them over current presentation artifacts.

## Results

| Representation | Classifier | Silver CV macro-F1 | Human accuracy | Human macro precision | Human macro recall | Human macro-F1 |
|---|---|---:|---:|---:|---:|---:|
| Word TF-IDF | logreg | 0.432 | 0.490 | 0.471 | 0.494 | 0.466 |
| Word TF-IDF | svm | 0.402 | 0.438 | 0.408 | 0.425 | 0.407 |
| Character TF-IDF | logreg | 0.561 | 0.594 | 0.583 | 0.581 | 0.564 |
| Character TF-IDF | svm | 0.533 | 0.573 | 0.562 | 0.572 | 0.550 |
| fastText | logreg | 0.574 | 0.562 | 0.427 | 0.450 | 0.427 |
| fastText | svm | 0.571 | 0.552 | 0.458 | 0.454 | 0.445 |
| Frozen XLM-R | logreg | 0.505 | 0.490 | 0.478 | 0.443 | 0.431 |
| Frozen XLM-R | svm | 0.524 | 0.531 | 0.448 | 0.445 | 0.425 |

The highest observed human macro-F1 is 0.564 for character TF-IDF + LR; accuracy is
0.594. No difference is significant after Holm correction over 16 comparisons.
Training contains 557 silver rows, CV has 475 OOF rows and an internal 82-row split
is excluded from CV. The final refit uses all 557 rows. The human holdout is disjoint
by video and has 96 comments from 74 videos.

## Reproduction and structure

Run commands from the repository root. Install `requirements-notebooks.txt` for
lightweight notebook use and `requirements.txt` for the complete model stack.
fastText requires `data/interim/corpus_clean.jsonl` and `batches/manifest.csv`;
XLM-R requires the pinned local checkpoint. Use `PYTHONHASHSEED=2026` for fastText.
All sampled IDs are excluded from fastText pretraining, and the corrected protocol
allows only training videos. The encoder is frozen, mean-pooled and limited to 256 tokens.
TF-IDF is trained inside the split; both classifiers use C=1 and class weights.

`src/collect`, `preprocess`, `annotate`, `features`, `models` and `eval` provide the
reusable pipeline; `src/legacy` contains older pilot and prompt tools. Primary manual
evaluation artifacts are in `data/labeled/human_review`, historical automatic review
artifacts in `auxiliary_review`. Raw/interim data, credentials and model caches stay local.
Reports, figures and tables are retained with this snapshot.

## Limitations

The main sample is density-enriched. Density is dictionary-based, not manual
token-level annotation. One human supplied the reference decisions; the agreed
method does not require a second annotator, and human–human agreement was not measured.
The Cardiff teacher agrees with 62/96 usable manual decisions (κ=0.455). The high-density
human subgroup has only 11 comments. These scores do not establish transformer or
baseline superiority beyond this experimental setting.
