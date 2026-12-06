# Kazakh–Russian YouTube comments: sentiment and code switching

Yeskendir Kaldybek and Dilnaz · Final research report · December 2026

## Research questions

This project has two related tasks. Yeskendir classifies the sentiment of Kazakh–Russian YouTube comments as positive, negative or neutral. Dilnaz detects whether a comment switches between the two languages. The tasks use different datasets and labels. We report each experiment separately, then demonstrate a combined screening workflow on Yeskendir's test set.

The three-class sentiment task follows the formulation used by [SentiMix](https://aclanthology.org/2020.semeval-1.100/). We compare sparse word and character features with fastText subword embeddings and a frozen XLM-R encoder. [fastText](https://aclanthology.org/Q17-1010/) motivates a representation that can share information across word forms. [XLM-R](https://aclanthology.org/2020.acl-main.747/) provides a multilingual transformer baseline. These papers motivate the methods; their scores are not directly comparable with our corpus.

## Data and evaluation

Yeskendir confirms manual sentiment annotation of 11,000 comments. The current files record 4,776 positive, 3,212 negative, 2,993 neutral and 19 skip decisions. One additional comment has a technical exclusion. The modeling corpus therefore has 10,980 rows. Training and five-fold cross-validation use 10,735 comments from 147 videos. The frozen test set has 245 comments from 49 different videos. No video appears in both groups. The same test IDs and labels are used for all eight systems.

Word and character TF-IDF are fitted inside each training partition. fastText is trained on eligible unlabeled text from training videos. XLM-R uses frozen representations, with no fine-tuning. Each representation is paired with logistic regression and linear SVM. The fixed three-class metric is macro-F1; we also report accuracy and per-class precision and recall. Paired inference uses video-block permutation and bootstrap procedures, with Holm correction for 16 comparisons.

## Sentiment results

| Representation | Logistic regression macro-F1 | Linear SVM macro-F1 |
|---|---:|---:|
| Word TF-IDF | **0.598** | 0.593 |
| Character TF-IDF | 0.570 | 0.548 |
| fastText | 0.583 | 0.568 |
| Frozen XLM-R | 0.511 | 0.560 |

The highest observed holdout score belongs to word TF-IDF with logistic regression: macro-F1 0.598 and accuracy 0.608. Its class recall is 0.600 for positive, 0.619 for negative and 0.612 for neutral. No pairwise result remains significant after Holm correction. Thus the ranking does not establish that word TF-IDF is generally superior. Cross-validation scores are descriptive; the main comparison uses the video-disjoint test set.

The frozen XLM-R model did not lead the test ranking, so the hypothesis of a clear transformer advantage was not supported. Density subgroup comparisons do not establish the proposed interaction between representation and code-switch density. Each subgroup is small and differs in class mix and length. These hypotheses remain open for a larger independent test.

## Error analysis

The best observed system makes 96 errors on 245 test comments. [The complete catalog](../presentation/error_catalog.csv) lists every error with its reference label, prediction, comment length and density group. Confusion pairs and subgroup metrics are generated in `reports/tables/` by `python -m src compare`. The negative class is particularly difficult: 39 of 63 negative comments are recognized, and its precision is 0.464.

The selected qualitative examples in `annotation/reviewed_v3_error_notes.json` show recurring problems: negation in positive comments, colloquial sports language, mixed sentiment targets, factual corrections and ambiguous neutral boundaries. These observations explain individual cases. They do not measure the prevalence of semantic error types across all 96 errors; that would require a separate coding pass.

## Dilnaz's detection study and combined analysis

Dilnaz's [repository](https://github.com/230103245-Dilnaz/kazakh-russian-code-switching) reports 7,483 collected comments and 6,118 usable binary examples from 37 videos. Its reported grouped cross-validation macro-F1 is 0.711 with code-switch-aware features, versus 0.694 for standard preprocessing. The source repository provides code and aggregate results, but not the private labeled training CSV or a saved trained detector. We therefore do not rerun or reinterpret its reported scores.

Our shared command gives one comment a sentiment prediction and Dilnaz's **preliminary heuristic** code-switch label. On the 245-comment sentiment test set, that screen returns `NO` for 139 comments, `YES` for 95 and `UNCLEAR` for 11. Sentiment macro-F1 within these groups is 0.634, 0.540 and 0.562, respectively. [The aggregate file](../presentation/combined_analysis.json) records the exact grouping. The code-switch screen has not been independently validated on this test set, so these subgroup figures are exploratory and cannot be treated as a measured effect of true code switching.

## Limitations and conclusion

One person supplied the sentiment labels. Dilnaz's `YES/NO` code-switch labels concern another target, so a human–human agreement coefficient for sentiment cannot be calculated from the available files. The reused test set has already informed previous analysis. Results are retrospective and should be checked on a fresh test set. We also lack a complete semantic coding of all errors and a trained detector artifact for the combined workflow.

The project delivers a manually labeled sentiment corpus, a fixed video-disjoint comparison of eight sentiment systems, a full row-level error catalog, and a working preliminary two-output command. The strongest observed test result is a simple word TF-IDF model, but the corrected comparisons do not prove a winner. The two research tracks fit into one analysis framework while retaining separate evidence and limitations.

## Reproduce

Run `python -m src compare` for sentiment tables and figures, `python -m src combined-report` for the combined screening summary, and `python -m src combined "comment"` for one comment. The four presentation notebooks use the same current experiment. Raw comments and private training files from Dilnaz's study are not part of this repository.
