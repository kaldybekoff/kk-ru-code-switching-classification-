> Historical experiment. Current results: [human_v2](final_report.md).


# Project Audit: Weeks 1–10

18 November 2026

The experiment was reproduced through Sprint 5. The historical protocol trains on
automatic labels and evaluates both automated–human agreement and performance on
human labels. The collaborator's preprocessing comparison is a separate workstream.

| Weeks | Confirmed evidence | Corrections or remaining qualifications |
|---|---|---|
| 1–2 | Research question, three hypotheses, sentiment task, annotation criteria and YouTube sources | Language coverage in XLM-R/mBERT/fastText and KazNERD/KazParC sizes were checked. Novelty is the YouTube representation comparison by mixing density. The original pilot has six first-pass decisions and no second-pass decisions. |
| 3–4 | 51,425 unique raw comments, 42,497 cleaned comments and a frozen sample of 1,000: 150 uniform and 850 enriched for mixing | Counts were reconciled. Video-based selection means the stratum sampling fraction is not an individual inclusion probability; the uniform 150-comment probe supports clean-pool prevalence estimates. |
| 5–6 | Cardiff reproduced all 1,000 sentiment predictions; three exclusions leave 997 silver rows; TF-IDF/fastText class metrics and confusion matrices were checked | The final annotation audit uses 100 blind human decisions alongside the original automatic labels. |
| 7–8 | Frozen XLM-R uses the same splits as the baselines; all predictions were reproduced | Older fastText pretraining allowed other comments from test videos. Those results belong to an earlier protocol. |
| 9–10 | Eight systems rerun on five folds and a separate review; 16 paired macro-F1 tests | fastText is retrained separately on training-video text for every fold and holdout. Density tables use one shared method. |

## Sprint 5 results

| Representation with logistic regression | Silver CV macro-F1, n=475 | Blind automatic review macro-F1, n=98 |
|---|---:|---:|
| Word TF-IDF | 0.432 | 0.462 |
| Character TF-IDF | 0.561 | **0.552** |
| fastText | **0.574** | 0.478 |
| Frozen XLM-R | 0.505 | 0.371 |

Character TF-IDF exceeds fastText by 0.074 macro-F1 on the automatic review. Its
95% video-bootstrap interval is [−0.018, +0.162]. None of 16 comparisons passed
0.05 after 10,000 permutations and Holm correction. In the earlier fastText/XLM-R
SVM comparison, adjusted p was 0.0336; restricting fastText to training videos raised
it to 0.1764. [Paired comparisons](sprint5_comparison.md).

The pinned sentiment teacher agreed with 67 of 98 usable blind-review decisions
(κ=0.525), or 67 of 100 including `skip` (κ=0.510). Initial automatic density and blind
Codex density agreed on 45 of 98 categories (κ=0.254). These are different measurements;
sentiment should be checked independently of word-language assignments.
[Annotation audit](sprint3_silver_audit.md).

Both datasets use the same dictionary counts, excluding Latin insertions and service
placeholders. Density analysis requires at least five words assigned to Kazakh or
Russian: 441/475 CV comments and 87/98 review comments qualify. Their `high` groups
contain 54 and 12 comments respectively. Small groups, differing lengths and language
identification errors limit H2/H3 conclusions. [Protocol](sprint5_status.md).

## Human evaluation

One person reviewed 100 comments and skipped four. All eight systems were evaluated
on 96 comments from 74 videos absent from training. Character TF-IDF + LR remained
the point-estimate leader, macro-F1 0.564. On the 94 comments usable under both label
sources, its human/automatic-review macro-F1 values are 0.559/0.565. fastText + LR
scores 0.435/0.479 on that same subset.

The human and Codex agreed on 69/100 decisions including skips (κ=0.533). In 12 cases,
the human chose `neu` and Codex chose `neg`. The Cardiff training-label teacher agreed
with 62/96 usable human decisions (κ=0.455). No paired human-label comparison passed
0.05 after Holm correction. [Human evaluation](sprint5_human_review.md).

## Annotation procedure

The historical Cardiff route assigns one of three sentiment classes; mixing density
is calculated from word languages. Sheet A contains the original 100 human sentiment
decisions. [Human labels](../data/labeled/human_review/annotations.csv).

1. Assign a sentiment label to the whole comment: `pos`, `neg`, `neu` or `skip` under the guide.
2. Count Kazakh and Russian words in context. Exclude proper names, numbers, emoji and third-language insertions. Assign shared established borrowings to the surrounding clause's language. A Russian stem with Kazakh morphology counts as one Kazakh token.
3. Record counts in `notes`, for example `kk=2 ru=3`. Divide the minority-language count by the total: `mono`=0, `low`≤0.2, `med`≤0.4, `high`>0.4. Keep short-comment labels for auditing, but include only comments with at least five assigned words in density analysis.
4. Audit human sentiment against both automatic label sources. [Annotation guide](../annotation/guideline.md).

Contextual counting examples: “Аман болшы, братишка! Ты лучший” has two Kazakh and
three Russian words, hence `med`. “Давайте купим [имя] петлички несколько штук” has
five Russian words and is `mono`; the dictionary counted the name as Kazakh and
assigned `low`. “Мне лично дом понравился очень. Очень скромный хозяин дома” has
nine Russian words. These examples illustrate counting rules; human sheet A labels sentiment.

## Status and reproduction inputs

The partitions and eight systems passed validation. Labels retain their sources.
Before comparison with the collaborator, reconcile the task, targets, density
definition and evaluation procedure. Paired preprocessing comparisons require shared
comment IDs and video partitions. Separate corpora support method/limitation comparison only.

| Artifact | Purpose |
|---|---|
| `data/raw/`, `data/sources.csv`, `data/videos.csv` | Raw downloads and corpus provenance |
| `data/interim/corpus_clean.jsonl`, `data/interim/batches/` | 42,497 cleaned comments, original sample and video metadata; required for fastText and split checks |
| `data/interim/silver_predictions.jsonl`, `data/labeled/corpus_silver.csv` | All 1,000 Cardiff outputs with probabilities, revision and text hashes; 997 retained rows |
| `data/labeled/corpus_silver_train.csv`, `folds_silver.json`, `density_word_counts.csv` | 557 training rows, frozen splits and word-language counts |
| `data/labeled/auxiliary_review/annotations.csv`, `human_review/annotations.csv` | Two label sources for the same 100 comments; 96 usable human targets |
| `data/labeled/predictions_sprint5_grouped_*.csv`, `human_review/predictions.csv` | Frozen system predictions for metrics and error analysis |
| `models_cache/`, `.venv/` | Local Cardiff/XLM-R, density dictionary and runtime; grouped fastText is trained per split |

Duplicate audit runs, trial annotations, an empty reviewer-B sheet, generated prompts
and unused caches were removed from the working tree. Video materials and early-sprint
results were retained as history.
