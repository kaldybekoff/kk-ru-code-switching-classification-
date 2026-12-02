> Historical experiment. Current results: [human_v2](../../../final_report.md).


# Historical Defense Notes · silver_v1

## Narrative

1. Compare four text representations and two linear classifiers for three-class Kazakh–Russian sentiment.
2. Sample 1,000 of 42,497 cleaned comments. Train on 557 silver comments and evaluate mainly on 96 manual targets.
3. Split by video; fit TF-IDF inside each partition, fastText on unlabeled training-video text and XLM-R as a frozen encoder.
4. fastText + LR leads silver CV (0.574); character TF-IDF + LR leads the human holdout (0.564). No comparison passes 0.05 after Holm.
5. Show class errors: fastText + LR calls 15/16 negative comments neutral. Character TF-IDF errors include short wishes, informal spelling and mixed sentiment.
6. The high-density group has 11 examples and two negatives; conclusions remain descriptive.

Open the four archived notebooks for data, comparison, errors and a retraining demo.
For current results, use the root notebooks instead. The historical terminal demo
uses character TF-IDF + LR on a quoted Kazakh–Russian comment. It shows a predicted
class; saved predictions support metric reproduction.

Macro-F1 gives equal weight to each class; the test has 46 positives and 16 negatives.
Video grouping reduces shared-topic leakage and is also the unit of permutation.
The highest point estimate does not establish superiority after 16 corrected tests.
XLM-R scores describe a frozen mean-pooled encoder with a linear probe, not fine-tuning.
Label quality compares automated decisions with blind human references; agreement is partial.
Density differences are confounded by length and class composition.
