> Current update (2 December 2026): reviewed_v3 uses 11,000 reviewed decisions, 10,980 usable rows, 10,735 training rows and the preserved 245-row independent manual holdout. The original 1,000 decisions and 10,000 model-assisted human-reviewed decisions retain separate provenance. See the root README and PROJECT_CONTEXT.md for current results. Earlier procedures and generation records below describe their original versions. Human-human agreement remains unmeasured.

# Automatic corpus extension

> **Review update — 2 December 2026:** These files preserve the original model outputs. User-confirmed reviewed exports are in `../reviewed_11000/`; the original files and run hashes remain unchanged.

`annotations.csv`: 10,000 new automatic labels, trained on human_v2 manual targets.
`combined_with_manual.csv`: the original 1,000 human decisions plus 10,000 automatic decisions.
The 20 previous exclusions are retained. Automatic rows have source `automatic_model`;
manual rows have source `human`. No automatic row belongs to the current experiment.

All 49 holdout videos and all original 1,000 manual IDs/equivalent texts are excluded
from the automatic sample. The annotated pool consists of comments on training videos.
`run.json` records the original holdout check, sampling, uncalibrated confidence,
package versions and input/output hashes. `review_priorities.csv` stores uncertainty
metadata only. Current evaluation metrics were not changed by this expansion.
