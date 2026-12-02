> Historical experiment. Current results: [human_v2](../../../final_report.md).


# Historical Presentation Notebooks · silver_v1

1. Data and protocol: source labels, class distributions and video separation.
2. Model comparison: eight systems, metrics, paired tests and confidence intervals.
3. Error analysis: confusion matrices, negative-class recall, density, length and selected cases.
4. Training and demo: refit four TF-IDF systems, compare saved predictions and enter new texts.

These executed snapshots use 557 silver training rows, 475 OOF comments and a
96-comment human holdout. They predate the full manual corpus. Historical outputs
are retained for comparison; the current English notebooks are under the repository's
top-level `notebooks/`. Do not overwrite current exports by rerunning archived notebooks.
Lightweight notebook requirements exclude model downloads; the full fastText/XLM-R
commands require local intermediate data and checkpoints. Original comment examples
remain in Kazakh and Russian.
