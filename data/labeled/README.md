# Current evaluation data · human_v2

`active_experiment.json` selects `human_v2` for presentation and default model commands.
All 1,000 sentiment decisions are human annotations by reviewer_A (100 + 900).
Nineteen skips and one pre-existing technical exclusion leave 980 modeling rows.

| File | Role |
|---|---|
| `project_annotations.csv` | All 1,000 human decisions, metadata, manual batch, role and historical teacher diagnostics |
| `human_v2/annotations.csv` | All human decisions; no teacher labels in the model inputs |
| `human_v2/corpus.csv` | 980 usable rows |
| `human_v2/train.csv` | 735 training rows from 147 videos |
| `human_v2/holdout.csv` | 245 test rows from 49 disjoint videos |
| `human_v2/folds.json` | Five folds of the training pool plus separate holdout, seed 2026 |
| `human_v2/predictions_cv.csv` | Eight systems × 735 OOF predictions |
| `human_v2/predictions.csv` | Eight systems × 245 holdout predictions, protocol human_v2 |
| `human_v2/density_word_counts.csv` | Automatic language counts for subgroup analysis |
| `human_v2/experiment.json` | Manual input hashes, immutable data/split hashes and protocol |

The original `human_review/` (100 decisions), `auxiliary_review/`, silver corpora,
silver folds and old predictions remain historical artifacts. Do not mix their
scores with human_v2. Previous presentation exports are under `reports/history/silver_v1/`.
Sentiment is human; word-language and density measurements remain automatic.

## Automatic extension

`expanded_10000/annotations.csv` contains 10,000 new automatic pseudo-labels,
not human annotations. `combined_with_manual.csv` joins them with the original
1,000 manual decisions while preserving sources and the 20 prior exclusions.
`run.json` binds predictions to source/code/package hashes, sampling and the
unchanged holdout check. All 49 holdout videos and all manual IDs are excluded
from the added sample. Automatic rows are outside the current experiment.
