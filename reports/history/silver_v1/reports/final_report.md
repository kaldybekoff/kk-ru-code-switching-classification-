> Historical experiment. Current results: [human_v2](../../../final_report.md).


# Kazakh–Russian YouTube Sentiment Classification · silver_v1

Yeskendir Kaldybek · historical report for Weeks 1–15

## Summary and research question

Word/character TF-IDF, fastText and frozen XLM-R are each paired with two linear
classifiers. fastText + LR leads grouped silver CV (0.574); character TF-IDF + LR
leads the human holdout (0.564). No comparison is significant after Holm correction
over 16 tests at 0.05. The research question asks how representation affects positive,
negative and neutral classification, and whether the differences vary with mixing density.

The literature covers code-switching and multilingual representations. KazNERD and
KazParC concern NER and translation; density-stratified YouTube sentiment evaluation
complements review-based and language-identification resources.

## Data, models and evaluation

The main raw pool has 51,425 unique comments; 42,497 remain after deduplication,
spam filtering and anonymization. Author fields are removed, URLs/mentions replaced
by placeholders, whitespace normalized and comments without letters excluded. Emoji
are retained during cleaning; word representations select alphabetic tokens.

The sample has 1,000 comments: 150 uniform and 850 density-enriched. Sentiment training
labels are automatic. An independently blind human subset supplies the main evaluation;
agreement and Cohen's κ are reported with their limitations.

Word TF-IDF uses 1–2 grams; character TF-IDF uses within-word 3–5 grams. fastText
averages token vectors, fitted separately on unlabeled training-video text. Frozen
XLM-R averages contextual embeddings. Both linear classifiers use class weights.
Final classifiers train on 557 silver comments; five folds provide 475 OOF predictions.
The main human holdout has 96 comments from 74 video-disjoint sources. TF-IDF is fitted
inside each training partition. Paired tests swap whole video blocks; 10,000 draws,
video-bootstrap intervals and Holm correction cover 16 comparisons. CV is descriptive.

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

A constant majority label gives accuracy 0.479 and macro-F1 0.216 on this holdout.
Character TF-IDF + LR exceeds fastText + LR by 0.137 macro-F1, with Holm p=0.600.
The point-estimate ranking describes this sample rather than established superiority.

## Error analysis

Character TF-IDF + LR recognizes 8/16 negative comments; word TF-IDF recognizes 9,
fastText 0 and XLM-R 3. fastText predicts neutral for 15 negatives; XLM-R does so for
12. Good positive-class accuracy coexists with this negative-class bias.

Reviewed character-TF-IDF errors include a short wish for happiness, informal Kazakh
spelling, slang, context-dependent emoji and mixed sentiment. One row is mainly Uzbek,
exposing a language-filter boundary. The leader remains unchanged on the shared
human/automatic-review subset. Selected cases illustrate mechanisms, not prevalence.

Frozen language counts support density analysis for 83 comments. Character TF-IDF + LR
scores 0.624 in `mono`, 0.626 in `low`, 0.459 in `med` and 0.361 in `high`. The high
group has 11 examples, including two negatives. The ≤6-word group has only one negative.
These composition differences limit cross-group conclusions. The archived XLM-R PCA
is illustrative; its first two components explain 37.2% of variance.

## Hypotheses and limitations

| Hypothesis | Historical finding |
|---|---|
| H1: frozen XLM-R has higher macro-F1 | Not supported; character TF-IDF leads the point estimates on both reviews. |
| H2: the transformer advantage decreases with mixing | The XLM-R − character-TF-IDF gap changes from −0.143 in `mono` to +0.022 in `high`; it does not establish a stable decrease. |
| H3: fastText degrades less as mixing rises | The `mono`→`high` drop is about 0.263 for fastText and character TF-IDF, versus 0.104 for word TF-IDF; LR point estimates do not support H3. |

Automatic-label noise, a small human test, different subgroup composition and
dictionary errors on names, borrowings and related languages limit the conclusions.
Density-enriched proportions describe the sample rather than natural prevalence.
The experiment compares frozen representations with linear probes. The collaborator's
preprocessing comparison is separate. Reproduction uses frozen partitions and saved
predictions; raw comments and working annotation sheets remain local.
