# Manual Annotation Completed · human_v2

The user manually annotated all 1,000 comments. The first 100 decisions are preserved,
and 900 new decisions were imported from the blind queue. There are no missing labels,
duplicate IDs or changes to the source text. [Complete annotation CSV](../data/labeled/project_annotations.csv).

| Label | Count |
|---|---:|
| pos | 478 |
| neg | 252 |
| neu | 251 |
| skip | 19 |

Modeling excludes 19 `skip` decisions and one row with a previously recorded technical
artifact. Its manual label remains in the full export. Of 980 usable rows, 735 belong
to training/CV and 245 to the holdout, with disjoint video groups.

All current targets have `label_source=human` and `annotator_id=reviewer_A`. Density
and base language retain the automatic dictionary-based method. The agreed protocol
does not require a second person, and human–human κ is not computed.

The historical automatic model agreed with 629 of 981 non-`skip` manual decisions
(64.1%, κ = 0.457). Those predictions remain available for auditing and do not replace
human targets. Five grouped folds and the holdout are frozen separately as human_v2.
The previous partitions and results were preserved.

## Verified sources

- Initial 100: `data/labeled/human_review/annotations.csv`.
- Additional 900: `data/interim/manual_900.csv`, a local working file.
- Combined manual source: `data/labeled/human_v2/annotations.csv`.
- SHA-256 hashes and settings: `data/labeled/human_v2/experiment.json`.
- Current comparison: [final report](final_report.md).
