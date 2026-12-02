# Automatic Corpus Extension: 10,000 Comments

fastText + logistic regression, trained on the user's manual targets, labeled the
new comments. These are automatic pseudo-labels rather than additional manual
annotations or an independent quality evaluation. The human_v2 experiment is unchanged.

## Volume and provenance

- Manual decisions: 1,000; 980 are usable for modeling.
- New automatic decisions: 10,000.
- Combined export: 11,000 decisions, retaining the 20 previous manual/technical exclusions.
- Eligible pool: 31,575 new comments from training videos.
- Selected videos: 147. All 49 holdout videos are excluded.
- Uniform sampling uses seed 2026; labels and confidence were not used in selection.

Previously manual IDs and normalized text duplicates are excluded. This is a sample
of the existing cleaned pool on training videos, not a new YouTube download or a
prevalence estimate across all videos. Unlabeled text from these videos may have
been used in unsupervised fastText pretraining; there are no new manual targets.

| Automatic label | Count |
|---|---:|
| pos | 4298 |
| neg | 2960 |
| neu | 2742 |

Automatic language counts identify 7,678 monolingual texts, 2,311 with nonzero mixing,
and 11 without an assigned group. The extension is not 10,000 necessarily mixed
texts. Density subgroup analysis requires at least five assigned words; 8,071 rows
meet that rule. Other rows stay in the full export with an explicit eligibility flag.

## Model and validation

Training uses 735 manual targets. The previously studied fastText + LR configuration
was selected; the separate set of 245 manual test targets is excluded from training.
The refitted model exactly reproduced the saved human_v2 predictions: accuracy 0.592
and macro-F1 0.583. These are earlier human-test metrics, not accuracy measured on
the new 10,000 pseudo-labels.

New rows have `label_source=automatic_model` and model version
`human_v2_fasttext_logreg_debdbfa237ef`. All three class probabilities and the text SHA-256 are retained.
Probabilities are uncalibrated: a score of 0.8 is not an established 80% probability
that a prediction is correct.

Character TF-IDF + LR provides a second-representation diagnostic. The models agree
on 6,780 of 10,000 rows. Low model confidence is flagged on 7,217 rows: maximum
probability < 0.6 or a gap < 0.15 between the two highest probabilities. A review
priority is set for 7,434 rows because of low confidence, model disagreement or no
assigned language words. These diagnostic flags do not themselves establish label
correctness or create a requirement for a second human annotator.

## Files

- [10,000 new automatic labels](../data/labeled/expanded_10000/annotations.csv).
- [Combined 11,000 decisions](../data/labeled/expanded_10000/combined_with_manual.csv).
- [Review-priority metadata](../data/labeled/expanded_10000/review_priorities.csv).
- [Settings, versions and hashes](../data/labeled/expanded_10000/run.json).

Every automatic row has `include_in_current_experiment=False`. These rows have not
been added to the eight-system training comparison and do not replace the manual
holdout. More pseudo-labels do not establish better models. Training on this extension
would be a separate experiment evaluated against the manual holdout.

## Reproduce

```powershell
$env:PYTHONHASHSEED = '2026'
./.venv/Scripts/python.exe -u -m src expand --count 10000
```

A repeat call with unchanged inputs verifies hashes and preserves existing files.
A different sample needs a separate `--out-dir`. Rebuilding needs the local cleaned
corpus, manifest and full model environment. Notebook 05 reads the saved output.
