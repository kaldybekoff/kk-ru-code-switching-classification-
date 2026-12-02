# Automatic corpus extension

`annotations.csv`: 10,000 new automatic labels, trained on human_v2 manual targets.
`combined_with_manual.csv`: the original 1,000 human decisions plus 10,000 automatic decisions.
The 20 previous exclusions are retained. Automatic rows have source `automatic_model`;
manual rows have source `human`. No automatic row belongs to the current experiment.

All 49 holdout videos and all original 1,000 manual IDs/equivalent texts are excluded
from the automatic sample. The annotated pool consists of comments on training videos.
`run.json` records the original holdout check, sampling, uncalibrated confidence,
package versions and input/output hashes. `review_priorities.csv` stores uncertainty
metadata only. Current evaluation metrics were not changed by this expansion.
