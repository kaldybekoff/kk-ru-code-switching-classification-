# Kazakh–Russian code switching in YouTube comments

Two complementary student research tracks share one project. Yeskendir Kaldybek studies **sentiment classification** (`pos`, `neg`, `neu`). [Dilnaz's work](https://github.com/230103245-Dilnaz/kazakh-russian-code-switching) studies **code-switch detection** (`YES`, `NO`). Their datasets, labels, splits and scores are separate; the metrics are not directly comparable.

## Sentiment track

The author confirms manual annotation of all 11,000 comments. There are 19 recorded skips and one technical exclusion, leaving 10,980 usable rows. Training uses 10,735 comments from 147 videos; the preserved holdout contains 245 independently annotated comments from 49 other videos.

Eight systems combine word/character TF-IDF, fastText and frozen XLM-R with logistic regression or linear SVM. On the preserved holdout, the highest observed macro-F1 is **0.598** (word TF-IDF + logistic regression; accuracy **0.608**). None of the 16 paired comparisons remains significant after Holm correction. Cross-validation scores are descriptive; the preserved video-disjoint holdout is the primary evaluation.

| Representation | LR test macro-F1 | SVM test macro-F1 |
|---|---:|---:|
| Word TF-IDF | **0.598** | 0.593 |
| Character TF-IDF | 0.570 | 0.548 |
| fastText | 0.583 | 0.568 |
| Frozen XLM-R | 0.511 | 0.560 |

## Code-switch detection track

Dilnaz's separate study contains 7,483 collected comments, 6,118 usable binary examples from 37 videos, and four preprocessing variants. Its reported grouped-CV macro-F1 is **0.711** for code-switch-aware text and language-tag features versus **0.694** for standard preprocessing. These are historical results from the partner repository; its private raw data and folds were not provided, so this track was not rerun here. Heuristic labels are not a fully human-verified gold standard. See [partner results](partner/results/results_overall.csv) and [partner notebooks](partner/notebooks/).

## How the two tracks fit together

A single comment receives two outputs through `python -m src combined "comment"`: **sentiment pos/neg/neu** from our word TF-IDF model and **code-switch YES/NO/UNCLEAR** from Dilnaz's heuristic screening code. Run `python -m src combined-report` to group the frozen 245-comment sentiment holdout by that screen. The [aggregate report](presentation/combined_analysis.json) contains 139 `NO`, 95 `YES` and 11 `UNCLEAR` screens; sentiment macro-F1 is 0.634, 0.540 and 0.562, respectively. These are exploratory groups from heuristic pre-annotation, not validated code-switch labels or Dilnaz's trained detector's 0.711 score. Her repository has no trained detector or private training CSV. A validated combined study needs her labeled data or saved model, then a manual check of its labels on our holdout. The published scores remain separate.

## Project layout

```text
src/                 sentiment collection, preprocessing, modeling, evaluation
notebooks/           four sentiment analysis and presentation notebooks
annotation/          active annotation guideline
partner/             Dilnaz's code, notebooks, aggregate results
presentation/        current slides, 96-error catalog, combined screening summary
docs/final_sprint.md  final sprint plan audit
docs/sprint7_video_scripts.md  one English video script with editing cues
docs/final_report.md  final research report
data/labeled/        frozen sentiment datasets, provenance, predictions
```

## Reproduce

```powershell
python -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements.txt
$env:MPLBACKEND = 'Agg'
./.venv/Scripts/python.exe -m src compare
./.venv/Scripts/python.exe -m src combined-report
./.venv/Scripts/python.exe -m src notebooks
```

`compare` reads the frozen `reviewed_v3` experiment selected in `data/labeled/active_experiment.json` and writes disposable outputs to `reports/`. Full retraining is available through `python -m src train-reviewed`; it needs local model caches and more compute. The four notebooks and the saved holdout predictions provide the compact presentation path. For partner modules, install `partner/requirements.txt` separately. Source data and anonymized comment exports have their own provenance in `data/labeled/reviewed_11000/` and `data/labeled/reviewed_v3/`.

## Limits

Only one independent sentiment annotator is documented, so human–human agreement is unmeasured. The holdout was reused after earlier analysis; treat all comparisons as exploratory. The code-switch detection track has a different target and corpus. Read the [final report](docs/final_report.md) and use the [current presentation](presentation/kazakh_russian_sentiment_final.pptx) for the final sprint.
