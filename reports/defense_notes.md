# Defense Notes · human_v2

## Main presentation narrative

1. The task is three-class sentiment classification of Kazakh–Russian YouTube comments.
2. From 42,497 cleaned comments, 1,000 were sampled across 196 videos. The user manually labeled all of them.
3. After 19 `skip` decisions and one technical exclusion, 980 rows remain: 735 training/CV and 245 test examples.
4. The test has 49 videos absent from training. Four representations are paired with two classifiers.
5. fastText + LR has the highest observed test macro-F1, 0.583, with 0.592 accuracy.
6. Two of 16 comparisons are significant after Holm correction. Interpret the ranking with p-values and video-bootstrap intervals.
7. Show confusion matrices, negative-class behavior and density/length subgroups.

## What to open

- `notebooks/01_data_and_protocol.ipynb`: manual corpus and grouped partitions.
- `notebooks/02_model_comparison.ipynb`: all metrics and statistical tests.
- `notebooks/03_error_analysis.ipynb`: errors and subgroups.
- `notebooks/04_training_and_demo.ipynb`: retraining and the character TF-IDF + LR demo.
- `notebooks/05_automatic_expansion.ipynb`: the separate 10,000-row automatic extension.

Current figures are in `reports/figures/`; CSVs are in `reports/tables/`.
The older PPTX predates human_v2 and contains historical results.

## Questions and answers

**Who annotated the data?** One person: the initial 100 decisions and a blind queue
of 900. Human–human agreement was not measured; the agreed method does not require a second annotator.

**What happened to automatic labels?** They remain historical diagnostics. Current
classifiers train on human labels. The historical teacher's 64.1% agreement with
manual decisions is not the accuracy of the current models.

**Why split by video?** Comments from the same video share topics and vocabulary.
No video crosses the train/holdout boundary or different CV folds.

**Was the transformer fine-tuned?** No. A linear classifier is trained on mean-pooled
embeddings from a frozen encoder.

**Can old and new scores be compared directly?** They are not a paired estimate of
an annotation effect: both labels and partitions changed. The older experiment remains archived.

**How independent is the test?** Its videos are separate from training. Model
configurations come from the prior research stage, so the comparison is retrospective.

## How to describe the larger export

Say: “The project has 1,000 manual decisions. A model trained on human targets produced
10,000 additional automatic pseudo-labels. The combined export has 11,000 decisions
with explicit provenance. Model comparison is evaluated on the human test.”

Do not describe all 11,000 as manual annotations or transfer human-test accuracy to
the new pseudo-labels without manual validation. The extension excludes test videos.
