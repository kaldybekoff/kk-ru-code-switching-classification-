> Current update (3 December 2026): reviewed_v3 uses 11,000 reviewed decisions, 10,980 usable rows, 10,735 training rows and the preserved 245-row independent manual holdout. The original 1,000 decisions and 10,000 model-assisted human-reviewed decisions retain separate provenance. See the root README and PROJECT_CONTEXT.md for current results. Earlier procedures and generation records below describe their original versions. Human-human agreement remains unmeasured.

# Human-reviewed corpus export

The user stated on the recorded review date that the 10,000 model-generated labels
had been checked. These exports therefore use `label_source=human` and explicitly
retain `annotation_method=model_assisted_human_review` for those 10,000 rows.
The original 1,000 rows remain `independent_manual_annotation`.

`annotations_10000.csv` contains the reviewed extension. `combined_with_manual.csv`
contains all 11,000 decisions. Original source, sentiment, model version,
probabilities and uncertainty flags remain available as provenance. `review.json`
records the user's attestation, hashes and the absence of a supplied correction file.
The original automatic exports under `expanded_10000/` are unchanged.

There are 19 actual skip decisions, all from the original 1,000 rows, and one
separate pre-existing technical exclusion. No extra skips have been supplied for
the reviewed extension. Applying 19/1,000 to 11,000 gives an illustrative estimate
of 209 total skips (190 additional), not observed labels. No rows were changed to
skip on the basis of this estimate. The sample distributions are different.

The historical human_v2 experiment remains preserved; reviewed_v3 is the current experiment using the extension. Accepting model-assisted labels is
not equivalent to a new blind, independent human test or measured model improvement.
