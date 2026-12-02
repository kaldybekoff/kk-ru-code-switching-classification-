> Historical experiment. Current results: [human_v2](../../../final_report.md).


# Historical Annotation Completion

1 December 2026

At this stage, the agreed method permitted automatic labels without a second human
annotator. The original 100 human decisions remained the independent reference.
The 1,000-row export contained 100 human and 900 automatic decisions, not 1,000 human labels.

| Decision | Count |
|---|---:|
| pos | 369 |
| neg | 283 |
| neu | 344 |
| skip | 4 |

The frozen experiment uses 557 training rows and 96 usable human holdout decisions.
Another 342 rows are outside frozen training. Four human skips and one previous
scope exclusion remain excluded. The teacher agrees with 62/96 usable human decisions
(64.6%, κ=0.455). Manual decisions were not replaced by predictions.

Low confidence was flagged on 500 automatic rows using max probability <0.60 or a
top-two gap <0.15. This flag was diagnostic, not a mandatory second-reviewer task.
The Cardiff sentiment model is pinned to revision f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8;
probabilities and input SHA-256 hashes were retained. All 1,000 repeated automatic
labels matched the previous run. Annotation export did not itself change model metrics.
