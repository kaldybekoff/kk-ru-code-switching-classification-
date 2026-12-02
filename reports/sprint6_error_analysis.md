> Historical experiment. Current results: [human_v2](final_report.md).

# Sprint 6. Model and error analysis

This analysis uses the main evaluation set of 96 comments from 74 videos. Every macro-F1 score is averaged over the positive, negative and neutral classes.

## Profiles of the eight systems

| Representation | Classifier | Macro-F1 | Errors | Negative examples recognized |
|---|---|---:|---:|---:|
| Word TF-IDF | logreg | 0.466 | 49/96 | 9/16 |
| Word TF-IDF | svm | 0.407 | 54/96 | 7/16 |
| Character TF-IDF | logreg | 0.564 | 39/96 | 8/16 |
| Character TF-IDF | svm | 0.550 | 41/96 | 9/16 |
| fastText | logreg | 0.427 | 42/96 | 0/16 |
| fastText | svm | 0.445 | 43/96 | 1/16 |
| XLM-R | logreg | 0.431 | 49/96 | 3/16 |
| XLM-R | svm | 0.425 | 45/96 | 1/16 |

### Confusion matrices for logistic regression

Each cell gives the prediction counts in `pos / neg / neu` order for the reference class.

| Representation | Reference pos | Reference neg | Reference neu |
|---|---:|---:|---:|
| Word TF-IDF | 26 / 10 / 10 | 1 / 9 / 6 | 11 / 11 / 12 |
| Character TF-IDF | 26 / 7 / 13 | 1 / 8 / 7 | 3 / 8 / 23 |
| fastText | 31 / 1 / 14 | 1 / 0 / 15 | 5 / 6 / 23 |
| XLM-R | 20 / 4 / 22 | 1 / 3 / 12 | 5 / 5 / 24 |

## Code-switching density

Frozen word counts assign a density group to 83 of 96 texts. 2 rows have no frozen counts; the other excluded rows have fewer than five assigned words. They all remain in the overall metrics. Subgroup results are descriptive. Language shares are estimated by a dictionary; some groups are small and differ in class composition.

| Group | n | Videos | pos/neg/neu | Word TF-IDF | Character TF-IDF | fastText | XLM-R |
|---|---:|---:|---:|---:|---:|---:|---:|
| mono | 24 | 24 | 16/3/5 | 0.437 | 0.624 | 0.479 | 0.481 |
| low | 28 | 28 | 10/6/12 | 0.494 | 0.626 | 0.427 | 0.430 |
| med | 20 | 19 | 8/3/9 | 0.459 | 0.459 | 0.408 | 0.341 |
| high | 11 | 11 | 5/2/4 | 0.333 | 0.361 | 0.216 | 0.383 |

## Comment length

Length is taken from the corpus before density grouping. The group boundaries support descriptive comparison. Class composition is shown for every group.

| Group | n | Videos | pos/neg/neu | Word TF-IDF | Character TF-IDF | fastText | XLM-R |
|---|---:|---:|---:|---:|---:|---:|---:|
| ≤6 words | 21 | 21 | 11/1/9 | 0.418 | 0.502 | 0.577 | 0.509 |
| 7–15 words | 52 | 42 | 26/10/16 | 0.445 | 0.592 | 0.370 | 0.347 |
| ≥16 words | 23 | 19 | 9/5/9 | 0.489 | 0.476 | 0.409 | 0.548 |

## Qualitative review

This review covers 12 selected character TF-IDF errors with logistic regression. Reference labels and predictions are preserved. The examples illustrate error mechanisms. Estimating their prevalence would require coding all errors under a shared protocol. The public descriptions shorten the original comments.

| Case | Label | Prediction | Observation | Evidence in the text |
|---:|---|---|---|---|
| 2 | pos | neg | Negation and contrast | The author describes tears as courage. The wording includes 'не слабость' (not weakness). |
| 6 | pos | neu | Language mixing | The author praises the ad-free podcast. The phrase 'тыңдауға кайф' conveys enjoyment. |
| 9 | neu | neg | Informal punctuation | A question about buying clothes ends with '?!' and a Kazakh form of address. |
| 13 | pos | neu | Quotation and ambiguity | The author quotes a statement about Kazakhs; the attitude is mainly conveyed by context. |
| 17 | neg | neu | Informal spelling | Criticism of the host contains elongated vowels in 'бәлеее' and 'қайтааа'. |
| 21 | pos | neu | Language-scope boundary | The words are mostly Uzbek. This is one of the rows previously skipped by Codex. |
| 26 | pos | neg | Slang | The slang word 'ЖЁСТКООО' and laughter accompany clear praise. |
| 48 | neu | pos | Mixed sentiment | A compliment about appearance appears alongside criticism of makeup in this episode. |
| 51 | pos | neg | Emoji and context | Tears and a broken-heart emoji accompany 'так мило' (so sweet). |
| 60 | neg | neu | Mixing and morphology | The criticism embeds the Russian verb 'хайповать' in a Kazakh construction. |
| 87 | pos | neg | Short text | In five words the author calls someone easygoing and comfortable to be around, adding 😍. |
| 89 | pos | neg | Short text and spelling variation | A Kazakh wish for happiness omits distinctive Kazakh letters. |

The case number is the position in the sorted ID list of the 96 evaluation rows. [Metrics and statistical tests](sprint5_human_review.md)

Reproduce from the repository root

```powershell
python -m src.eval.error_analysis
```
