# Final Sprint 7 video — one continuous script

**Format:** one video, approximately four minutes. The first part covers my Weeks 13–15 work; the second part covers Beta Career Program feedback and future goals. The feedback section must remain at least two minutes in the final edit. At around 140–150 words per minute, the narration is approximately four minutes. Read only the two **Spoken text** sections; the cue tables are for editing.

**Scope:** this video presents my sentiment-classification work. Dilnaz's separate code-switch detection results are reserved for our joint review before December 18. Do not put her dataset or score into my results montage.

## Part 1 — Sprint 7: Weeks 13–15 (about 2 minutes)

### Spoken text

Hello, this is my Sprint 7 update. I classify sentiment in Kazakh–Russian YouTube comments and study model behavior at different levels of code switching.

For Week 13, I finalized the dataset documentation and evaluation protocol. I manually annotated eleven thousand comments. After nineteen skips and one technical exclusion, ten thousand nine hundred eighty were usable. Training uses ten thousand seven hundred thirty-five comments; the test set has two hundred forty-five comments from different videos. Video-level separation strengthens the comparison.

For Week 14, I finalized preprocessing and experiments. The pipeline anonymizes and normalizes comments, then measures the amount of Kazakh–Russian mixing. I compared word and character TF-IDF, fastText, and a frozen multilingual transformer, each with two classifiers. The highest observed test macro-F1 was zero point five nine eight for word TF-IDF with logistic regression. None of the sixteen paired comparisons was significant after correction, so this ranking is not a proven universal winner.

In Week 15, I completed the error and density analysis, final report, and presentation. The leading system made ninety-six errors. Examples show negation, informal expressions, mixed sentiment targets, and ambiguous neutral comments. The high-density group has only thirty-one test comments, so its results are descriptive. A transformer advantage and clear fastText benefit on highly mixed comments were not supported.

I finalized the model, dataset and experiment documentation, preprocessing and analysis code, and presentation materials. The report covers methodology, results, limitations, and conclusions. A simple model performed best on this holdout, but the evidence does not establish a definitive winner.

### Editing cues for Part 1

| Immediately after saying | Show this exact place |
|---|---|
| “different levels of code switching” | Presentation slide 2, showing my sentiment question; add title overlay `My part: sentiment classification`. |
| “dataset documentation” | `data/labeled/reviewed_v3/experiment.json`, lines 1–20; then `annotation/guideline.md`, “Axis 1 — Sentiment”. |
| “two hundred forty-five comments from different videos” | Presentation slide 3; briefly show `src/eval/presentation.py`, lines 91–105, with the video-overlap check highlighted. |
| “anonymizes and normalizes comments” | `src/preprocess/textnorm.py`, lines 58–82 and 113–145. Zoom on `anonymize`, `collapse_repeats`, and `classify_row`. |
| “amount of Kazakh–Russian mixing” | `src/preprocess/density.py`, lines 343–356 and 404–440; then `reports/tables/density_metrics.csv`. |
| “each with two classifiers” | `src/features/representations.py`, lines 44–76 and 167–235; `src/models/run_cv.py`, lines 40–48. |
| “zero point five nine eight” | Presentation slide 4 or `reports/figures/model_comparison.png`; label the figure `Sentiment holdout macro-F1`. |
| “None of the sixteen paired comparisons” | Presentation slide 5; `src/eval/sprint5.py`, lines 137–157; overlay `0 / 16 significant after Holm correction`. |
| “ninety-six errors” | Presentation slide 6; `presentation/error_catalog.csv`, show header and row count only, masking comment text and IDs. |
| “only thirty-one test comments” | Presentation slide 7; highlight the `high` row in `reports/tables/density_metrics.csv`. |
| “The report covers methodology” | `docs/final_report.md`, scroll through Data and evaluation, Sentiment results, Error analysis, and Limitations; finish on the slide deck overview. |

## Part 2 — Program feedback and future plans (at least 2 minutes)

### Spoken text

I would also like to share my feedback on the Beta Career Program. What I liked most was its weekly structure. It took me from a research question to a real dataset, experiments, error analysis, and a final presentation. The milestones made me explain not only what I built, but why I made each decision. I also liked the freedom to study Kazakh–Russian comments, a language setting I see in everyday communication.

The project showed me how much work happens before a model produces a useful score. Cleaning comments, writing annotation rules, checking labels, and protecting the test set all took serious effort. I appreciated the chance to experience this full research process. Reports and slides helped me practice explaining technical findings clearly to people outside the project.

What I liked less was the pressure when data work took longer than expected. Sometimes it was hard to decide whether to improve the corpus further or move to the next experiment. Toward the end, documentation, result checks, and presentation preparation all needed attention at once. That made the final weeks intense.

My first suggestion is an early checkpoint on annotation quality, data provenance, and the evaluation split. Reviewing a sample of labels could reveal unclear rules before they affect thousands of examples. I would also add a mid-program scope review, so participants can adjust experiments to their real data and available time. A shared weekly-report template and more peer feedback before the final presentation would make the process smoother.

Another improvement would be a short session on reporting uncertainty. In my project, the complex model did not clearly beat the simple baseline. Learning to explain that result honestly was valuable, and other participants could benefit from the same practice. Overall, I would keep the milestone structure and add earlier methodological feedback and more time for final review.

Before December 18, Dilnaz and I will align our separate research tracks for the final presentation. Later, I plan to test on new videos and continue developing my multilingual NLP skills. Thank you.

### Editing cues for Part 2

| Immediately after saying | Show this exact place or overlay |
|---|---|
| “weekly structure” | The supplied project-plan image, moving through Weeks 1–2 to 13–15. |
| “a real dataset, experiments, error analysis” | Quick sequence: `notebooks/01_data_and_protocol.ipynb`, `notebooks/02_model_comparison.ipynb`, `notebooks/03_error_analysis.ipynb`. |
| “Kazakh–Russian comments” | Presentation slide 3, with the language-pair title visible. |
| “before a model produces a useful score” | Cards `Clean → Annotate → Split → Evaluate`; background: `src/preprocess/textnorm.py`, `annotation/guideline.md`, `data/labeled/reviewed_v3/folds.json`. |
| “That made the final weeks intense” | Return to camera; no code needed. |
| “My first suggestion is an early checkpoint” | Text overlay `Suggestion 1: annotation, provenance, evaluation`. |
| “a mid-program scope review” | Text overlay `Suggestion 2: scope review and peer feedback`. |
| “reporting uncertainty” | Presentation slide 5, then slide 8. |
| “Before December 18” | Text overlay `Next: align both research tracks before Dec 18`; keep this clearly marked as a future step. |
| “continue developing my multilingual NLP skills” | Return to camera for the closing sentence. |

## Recording notes

- Follow the exact **spoken trigger phrases** when placing cuts.
- Keep the entire feedback narration in the final edit so that the feedback itself lasts at least two minutes. The future-plans sentence follows it in the same video.
- Use “sentiment macro-F1” whenever `0.598` is on screen. Do not show Dilnaz's detection score in this video.
- The feedback uses first-person opinions. Adjust any opinion that does not match your actual experience before recording.
