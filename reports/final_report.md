# Kazakh–Russian Comment Sentiment Classification · human_v2

Yeskendir Kaldybek · current results after completing manual annotation

## Results overview

The experiment compares word TF-IDF, character TF-IDF, fastText and frozen XLM-R,
each with logistic regression and linear SVM. All current training and evaluation
targets are human labels. fastText + LR has the highest observed test macro-F1,
**0.583**, with **0.592 accuracy**. After 10,000 video-block permutations and Holm
correction, 2 of 16 paired comparisons have p < 0.05.

## Data and label provenance

Collection produced 53,257 unique comments including the early pilot download.
After excluding children's gaming sources, the main raw pool contains 51,425 comments;
42,497 remain after cleaning. The project sample contains 1,000 comments from 196 videos.

The user manually labeled the initial 100 comments and then a blind queue of 900
without model suggestions. Totals: 478 `pos`, 252 `neg`, 251 `neu` and 19 `skip`.
One pre-existing technical exclusion contains download artifacts. Its negative manual
label is retained in the complete export, but the row remains outside modeling.
There are 980 usable rows. Each target has `label_source=human` and
`annotator_id=reviewer_A`. The hashes of both manual input files are recorded.

## Protocol

The training/CV pool contains 735 rows from 147 videos. The holdout contains 245 rows
from 49 different videos. The partition was frozen before running the new models:
seed 2026, 200 grouped candidates, sentiment × density balance and a target holdout
share of 25%. Model scores were not used to choose the partition.

Each TF-IDF vocabulary is fitted on its training partition. fastText uses unlabeled
text only from training videos and excludes every sampled ID. Frozen XLM-R uses a
pinned encoder, mean pooling and a 256-token limit; encoder weights are not trained.
The shared linear classifiers use `C=1`, class weights and seed 2026.

The primary metric is macro-F1 over three fixed classes. Holdout inference uses paired
permutations and bootstrap resampling of whole video groups, 10,000 draws per pair,
95% percentile intervals and Holm correction over 16 prespecified comparisons.
McNemar is an auxiliary accuracy diagnostic. CV is descriptive because training folds
overlap. Representation configurations come from the previous stage, so the comparison
is retrospective and exploratory.

## Metrics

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

The highest pooled CV macro-F1 is 0.573 for fastText + SVM. The main test contains
115 positive, 63 negative and 67 neutral examples. Notebook 02 also reports a
constant classifier using the training-set majority label.

[Full paired tests and intervals](tables/paired_tests.csv) ·
[Error and subgroup report](error_analysis.md) · [Error-analysis notebook](../notebooks/03_error_analysis.ipynb)

The significant Holm-adjusted comparisons are fastText + SVM versus XLM-R + SVM
(Δ macro-F1 = +0.174, p = 0.0195) and XLM-R + LR versus XLM-R + SVM
(Δ = +0.162, p = 0.0144). fastText + LR exceeds XLM-R + LR by only 0.017,
with Holm p = 1.000. Its point-estimate lead over that system is not statistically established.

## Research hypotheses

| Hypothesis | Finding under this protocol |
|---|---|
| H1: frozen XLM-R performs best overall | Not supported: fastText + LR has the highest observed score (0.583), versus 0.566 for XLM-R + LR; their difference is not significant after Holm correction. |
| H2: the transformer's advantage decreases with mixing density | Not supported by the descriptive pattern. The XLM-R − fastText LR gap changes from −0.053 in `mono` to +0.089 in `high`, where XLM-R scores 0.655. |
| H3: fastText loses less quality as mixing increases | Not supported by the descriptive endpoints: the `mono` → `high` decline is 0.060 for fastText + LR, 0.013 for character TF-IDF and 0.004 for word TF-IDF. |

Density analysis covers 227 of 245 test rows. The `high` group has 31 examples:
14 positive, 9 negative and 8 neutral. Differences in subgroup macro-F1 are not causal
effects: length, topics and class composition also differ. No separate statistical
test of the representation-by-density interaction was performed; subgroup tables remain descriptive.

[PCA of frozen XLM-R embeddings](embedding_pca.png) illustrates these 227 texts.
The first two components explain 44.1% of variance. The projection is an illustration,
not an evaluation of the classifier.

## Limitations and reproduction

All manual decisions come from one person; independent human–human agreement was not
measured. Density is dictionary-based rather than manually labeled token by token.
The sample is enriched for mixed text, and comments may be contextually ambiguous.
Historical automatic labels are retained for diagnosis and are not current training
targets. They agree with 629 of 981 non-`skip` manual decisions: 64.1%, κ = 0.457.
That agreement is not the accuracy of the final classifiers.

Previous reports, tables and notebooks remain in `reports/history/silver_v1/`.
Their partitions differ from human_v2, so score differences cannot be attributed
directly to manual relabeling. See the [README](../README.md) for commands, and
`data/labeled/human_v2/experiment.json` plus `reports/tables/input_sha256.json`
for versions and source hashes.

## Additional automatic corpus extension

After the main comparison, fastText + LR trained on 735 manual targets annotated
10,000 additional comments. The combined export contains 11,000 decisions with
explicit sources. All holdout videos were excluded from the extension. The new
pseudo-labels have not been manually evaluated: the earlier 0.592 accuracy belongs
to the human test, not to these 10,000 rows. The extension has not been used to
retrain the eight systems and does not change their reported metrics.
[Expansion report](automatic_expansion.md) · [Notebook 05](../notebooks/05_automatic_expansion.ipynb)
