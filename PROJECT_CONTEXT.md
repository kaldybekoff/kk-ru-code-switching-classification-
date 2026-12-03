# Общий контекст проекта

Сохранено 2 декабря 2026 года перед очисткой проекта по просьбе владельца.
Сначала читай эту сводку. Полные тексты прежних отчётов и числовые таблицы
сохранены ниже в одном файле; исторические выводы не заменяют текущие результаты.

## Задача и текущая версия

Автор: Yeskendir Kaldybek. Задача — классификация тональности казахско-русских
комментариев YouTube: `pos`, `neg`, `neu`. Сравниваются word TF-IDF, character
TF-IDF, fastText и замороженный XLM-R, каждый с logistic regression и linear SVM.
Текущий эксперимент — `human_v2`, выбранный в `data/labeled/active_experiment.json`.

Исходный сбор: 53 257 уникальных комментариев с ранним пилотом; после исключения
детских игровых источников — 51 425; после очистки — 42 497. Основная выборка:
1 000 комментариев из 196 видео, независимо размеченных одним человеком
(100 начальных + 900 из слепой очереди). Решения: 478 pos, 252 neg, 251 neu,
19 skip. Ещё одна строка имеет отдельное техническое исключение; её исходная
отрицательная метка сохранена. Для моделирования доступны 980 строк.

## Замороженный протокол и результаты

735 обучающих/CV строк из 147 видео, 245 тестовых строк из других 49 видео.
Видео между обучением и тестом не пересекаются. Seed 2026; разбиение выбрано из
200 групповых кандидатов по балансу sentiment × density без использования оценок
моделей. TF-IDF обучается внутри обучающего разбиения. fastText использует только
неразмеченные тексты обучающих видео, исключая ID исходной выборки. XLM-R:
закреплённая версия, mean pooling, максимум 256 токенов, без fine-tuning.
Линейные классификаторы: C=1, веса классов, seed 2026.

| Представление | Классификатор | CV macro-F1 | Test accuracy | Test macro-F1 |
|---|---|---:|---:|---:|
| tfidf_word | logreg | 0.479 | 0.514 | 0.489 |
| tfidf_word | svm | 0.462 | 0.514 | 0.475 |
| tfidf_char | logreg | 0.553 | 0.563 | 0.528 |
| tfidf_char | svm | 0.554 | 0.567 | 0.508 |
| fasttext | logreg | 0.562 | 0.592 | 0.583 |
| fasttext | svm | 0.573 | 0.596 | 0.578 |
| xlmr | logreg | 0.497 | 0.576 | 0.566 |
| xlmr | svm | 0.342 | 0.531 | 0.404 |

Лучший наблюдаемый test macro-F1 — 0.583 у fastText + LR (accuracy 0.592).
На тесте 115 pos, 63 neg, 67 neu. Статистика: 10 000 перестановок и bootstrap
по целым видео, 95% интервалы, поправка Holm для 16 сравнений. Значимы 2/16:
fastText + SVM против XLM-R + SVM (Δ=0.174, p_Holm=0.0195), XLM-R + LR против
XLM-R + SVM (Δ=0.162, p_Holm=0.0144). Преимущество fastText + LR над XLM-R + LR
статистически не установлено (Δ=0.017, p_Holm=1.000).

H1 о преимуществе замороженного XLM-R не подтверждена. H2 о снижении его преимущества
с ростом смешения и H3 о меньшей деградации fastText также не поддержаны описательными
результатами. Density доступна для 227 тестовых строк; в группе high только 31 строка.
Подгруппы различаются длиной, темами и составом классов; взаимодействие representation
× density отдельно статистически не проверялось. Выводы по подгруппам описательные.

## Расширение до 11 000 и незакрытый skip-аудит

`expanded_10000/` сохраняет исходные 10 000 автоматических меток и происхождение.
Модель fastText + LR обучалась на 735 ручных примерах. Новые строки равномерно
выбраны из 31 575 допустимых комментариев обучающих видео (seed 2026);
все 49 тестовых видео и исходные ручные ID исключены. Расширение: 4 298 pos,
2 960 neg, 2 742 neu. Низкая уверенность генератора отмечена у 7 217 строк,
согласие с character TF-IDF — 6 780/10 000. Вероятности не калиброваны.

2 декабря 2026 владелец подтвердил проверку этих 10 000 меток. Актуальные экспорты:
`data/labeled/reviewed_11000/human_labels.csv` (чистая публикационная версия),
`combined_with_manual.csv` и `annotations_10000.csv` (с происхождением),
`review.json` и `manual_export.json` (подтверждение, методы, хеши).
Различать 1 000 независимых ручных решений и 10 000 решений с модельной подсказкой,
проверенных человеком. Построчный файл исправлений не предоставлялся.

Во всех 11 000 строках фактически записано 4 776 pos, 3 212 neg, 2 993 neu,
19 skip и одно отдельное техническое исключение. Запрошенные 219 skip не достигнуты:
ещё 200 конкретных строк не указаны. Оценка 209 по доле 1.9% — иллюстрация,
а не фактическое число. Метки не менялись ради квоты.

Расширенный автоматический языковой скрининг выделил 1 579 кандидатов; ассистент
индивидуально рассмотрел 335 выбранных строк. Предложено 30 дополнительных skip
(включая два прежних предложения), 13 требуют решения по контексту/границам,
291 следует сохранить, одна строка уже исключена технически. Это предложения,
не принятые правки. Их принятие дало бы 49 skip, без технического исключения.
Очереди и причины остаются в `data/interim/skip_proposals.csv`,
`skip_review_candidates_extended.csv`, `extended_skip_audit.json`; поля
`author_decision` и `author_notes` ожидают решения владельца.

Расширение и аудит не меняли замороженные train/test, предсказания или метрики
human_v2. Для обучения на расширении нужен отдельный эксперимент. Нельзя переносить
accuracy 0.592 с исходного теста на все 10 000 новых строк.

## Ограничения и история

Все ручные решения принадлежат одному человеку; независимая межэкспертная
согласованность не измерялась, второй аннотатор согласованным протоколом не требуется.
Density определяется словарём. Выборка обогащена смешанными текстами. Конфигурации
моделей пришли из предыдущей стадии: сравнение ретроспективное и исследовательское.
Историческое согласие автоматической разметки с человеком — 629/981=64.1%,
κ=0.457 — не является точностью текущих классификаторов.

Прежний `silver_v1` имел другие метки и разбиения. Его метрики нельзя напрямую
сравнивать с human_v2 как оценку эффекта ручной переразметки. Тексты старых отчётов,
таблицы и исторический снимок аннотаций сохранены в приложении ниже. Старые
копии ноутбуков, изображения, видеоассеты и промежуточные сборки удалены.
Финальный PPTX перенесён в `presentation/kazakh_russian_sentiment_final.pptx`;
по прежним отчётам он предшествует human_v2, актуальность его чисел не подтверждена.
Экспериментальные этапы недель 1–12 завершены; фактическая защита не подтверждена.

## Рабочие файлы и запуск

Сохранены `src/`, `notebooks/`, `data/`, `annotation/`, `docs/`, `models_cache/`,
`.venv/`, настройки и зависимости. Пять текущих ноутбуков содержат сохранённые
выводы. `data/labeled/human_v2/experiment.json` фиксирует входы и их хеши.

```powershell
./.venv/Scripts/python.exe -m src --help
./.venv/Scripts/python.exe -m src notebooks
./.venv/Scripts/python.exe -m src compare
```

Ноутбуки и `compare` при запуске заново создают `reports/` с производными таблицами
и графиками. Эти выходные файлы можно удалить снова; исходные данные остаются в data.
Полные команды обучения находятся в README и notebook 04.

После подтверждения владельца удалены `reports/`, `tests/`, `.tmp/`, `.github/`,
`PROJECT_PLAN.md` и Python-кэш внутри `src/`: 269 файлов, 10 059 071 байт
(около 9.6 МиБ). Вспомогательные скрипты, созданные при очистке, также убраны.
Финальный PPTX перенесён в `presentation/` до удаления отчётов; хеш проверен.
Сводка и полные тексты приложения записаны и проверены до удаления отчётов.
Исходные данные, код, модели и рабочее Python-окружение сохранены.

## Полные исходные тексты и числовые данные

Ниже сохранён текст каждого Markdown-отчёта, CSV/JSON-таблицы и текстового сценария.
Материалы внутри блоков — исторические оригиналы: внутренние пути относятся к
структуре до очистки. При противоречиях ориентироваться на сводку выше и текущие
данные. SHA-256 рассчитаны по исходным байтам до удаления.

<a id="source-data-interim-corpus-report-md"></a>

<details>
<summary>data/interim/corpus_report.md</summary>

SHA-256: `7b1e6dfa4b00a3cf8fe741f7942c143e6e0e9624a7897a6875b8c5c615b5f236`

````markdown
# Corpus build report

Generated by `src/preprocess/build_corpus.py`. Regenerate rather than editing by hand.

## Input

| Source file | Comments |
|---|---|
| `adult_v2.jsonl` | 6000 |
| `corpus_sprint2.jsonl` | 45425 |
| **total unique ids** | **51425** |

Excluded sources: `kids_gaming.jsonl`

## Dropped

| Reason | Count | % of input |
|---|---|---|
| too_few_tokens | 4766 | 9.3% |
| no_letters | 2207 | 4.3% |
| other_language_ky | 844 | 1.6% |
| exact_duplicate | 269 | 0.5% |
| too_long | 245 | 0.5% |
| timestamp_only | 199 | 0.4% |
| copypasta | 108 | 0.2% |
| reordered_duplicate | 43 | 0.1% |
| other_language_uk | 14 | 0.0% |
| promo | 9 | 0.0% |
| other_language_uz | 8 | 0.0% |
| **total** | **8712** | **16.9%** |

## Kept

| Pool | Comments |
|---|---|
| `corpus_clean.jsonl` (annotatable) | 42497 |
| of which density-eligible (>= 5 tokens) | 35574 |
| `corpus_romanized.jsonl` (held aside) | 216 |

## Screen buckets in the clean pool

The screen is a **lower bound** and a sampling tool, not the density label.

| Screen bucket | All | Density-eligible |
|---|---|---|
| mono | 36176 | 31270 |
| low | 1640 | 1640 |
| med | 769 | 746 |
| high | 345 | 286 |
| unknown | 3567 | 1632 |

## Annotation budget check

Density-eligible screened med+high available: **1032**.
H2 and H3 compare models *within* density buckets, so this is the number that limits the whole study - not the size of the clean pool.
````

</details>

<a id="source-project-plan-md"></a>

<details>
<summary>PROJECT_PLAN.md</summary>

SHA-256: `84314fcccea46e9382db4f076f98b0f7b84da139f9ef13b03658fbacf4796b22`

````markdown
# Project Plan Completion

Current version: human_v2, following 900 additional manual annotations.
The user confirmed the protocol without a mandatory second annotator.

| Weeks | Status | Evidence |
|---|---|---|
| 1–2 | Complete | Literature review, research question, H1–H3, sources and annotation guide |
| 3–4 | Complete | Collection, cleaning, deduplication, anonymization and all 1,000 manual decisions |
| 5–6 | Complete under the agreed protocol | Manual corpus, baselines, metrics and confusion matrices; historical automatic–human agreement is reported separately |
| 7–8 | Complete for a frozen encoder | XLM-R + linear probe under the shared protocol, without fine-tuning |
| 9–10 | Complete | Eight systems retrained on human labels, grouped CV/holdout and 16 paired comparisons with Holm correction |
| 11–12 | Complete | Current errors, class profiles, density and length analysis on the new test |
| 13–15 | Materials updated; presentation not verified | Final report, four core executed notebooks, slide-ready figures and tables |

[Final results](reports/final_report.md) · [Error analysis](reports/error_analysis.md) ·
[Annotation completion](reports/annotation_completion.md) · [Notebooks](notebooks/README.md)

The previous silver-label experiment is preserved separately. Use the current
`reports/figures/` and `reports/tables/` for final slides. The PPTX created before
the new annotation still contains old values and requires the current results.

## Additional extension

Another 10,000 comments received automatic labels from a model trained on human
targets. This is a separate derivative dataset, not an extension of human gold data
or a new model-comparison result. Provenance and the unchanged human_v2 evaluation
are documented in the [expansion report](reports/automatic_expansion.md).

## User-confirmed extension review

The user confirmed checking the 10,000 model-generated labels on 2 December 2026.
The current reviewed export contains 11,000 human decisions with separate methods:
1,000 independently manual and 10,000 model-assisted and human-reviewed. Original
model provenance is retained. There are 19 actual skips and one separate technical
exclusion; no additional skip labels were supplied. The human_v2 experiment and
its performance metrics are unchanged. [Review record](reports/reviewed_expansion.md).
````

</details>

<a id="source-reports-annotation-completion-md"></a>

<details>
<summary>reports/annotation_completion.md</summary>

SHA-256: `92b358fd73ecf8631b48138497306ff9795fc2ace49ccec9771ff33459175de5`

````markdown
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
````

</details>

<a id="source-reports-automatic-expansion-md"></a>

<details>
<summary>reports/automatic_expansion.md</summary>

SHA-256: `347257fb3ab930ff074303651cbcf89706cb7f87f3c86b06be2cdf284525c646`

````markdown
# Automatic Corpus Extension: 10,000 Comments

> **Review update — 2 December 2026:** The user has confirmed reviewing the 10,000 generated labels. The original model-generation record below is preserved; the latest [human-reviewed export](reviewed_expansion.md) records the review and model-assisted origin separately.

fastText + logistic regression, trained on the user's manual targets, labeled the
new comments. These are automatic pseudo-labels rather than additional manual
annotations or an independent quality evaluation. The human_v2 experiment is unchanged.

## Volume and provenance

- Manual decisions: 1,000; 980 are usable for modeling.
- New automatic decisions: 10,000.
- Combined export: 11,000 decisions, retaining the 20 previous manual/technical exclusions.
- Eligible pool: 31,575 new comments from training videos.
- Selected videos: 147. All 49 holdout videos are excluded.
- Uniform sampling uses seed 2026; labels and confidence were not used in selection.

Previously manual IDs and normalized text duplicates are excluded. This is a sample
of the existing cleaned pool on training videos, not a new YouTube download or a
prevalence estimate across all videos. Unlabeled text from these videos may have
been used in unsupervised fastText pretraining; there are no new manual targets.

| Automatic label | Count |
|---|---:|
| pos | 4298 |
| neg | 2960 |
| neu | 2742 |

Automatic language counts identify 7,678 monolingual texts, 2,311 with nonzero mixing,
and 11 without an assigned group. The extension is not 10,000 necessarily mixed
texts. Density subgroup analysis requires at least five assigned words; 8,071 rows
meet that rule. Other rows stay in the full export with an explicit eligibility flag.

## Model and validation

Training uses 735 manual targets. The previously studied fastText + LR configuration
was selected; the separate set of 245 manual test targets is excluded from training.
The refitted model exactly reproduced the saved human_v2 predictions: accuracy 0.592
and macro-F1 0.583. These are earlier human-test metrics, not accuracy measured on
the new 10,000 pseudo-labels.

New rows have `label_source=automatic_model` and model version
`human_v2_fasttext_logreg_debdbfa237ef`. All three class probabilities and the text SHA-256 are retained.
Probabilities are uncalibrated: a score of 0.8 is not an established 80% probability
that a prediction is correct.

Character TF-IDF + LR provides a second-representation diagnostic. The models agree
on 6,780 of 10,000 rows. Low model confidence is flagged on 7,217 rows: maximum
probability < 0.6 or a gap < 0.15 between the two highest probabilities. A review
priority is set for 7,434 rows because of low confidence, model disagreement or no
assigned language words. These diagnostic flags do not themselves establish label
correctness or create a requirement for a second human annotator.

## Files

- [10,000 new automatic labels](../data/labeled/expanded_10000/annotations.csv).
- [Combined 11,000 decisions](../data/labeled/expanded_10000/combined_with_manual.csv).
- [Review-priority metadata](../data/labeled/expanded_10000/review_priorities.csv).
- [Settings, versions and hashes](../data/labeled/expanded_10000/run.json).

Every automatic row has `include_in_current_experiment=False`. These rows have not
been added to the eight-system training comparison and do not replace the manual
holdout. More pseudo-labels do not establish better models. Training on this extension
would be a separate experiment evaluated against the manual holdout.

## Reproduce

```powershell
$env:PYTHONHASHSEED = '2026'
./.venv/Scripts/python.exe -u -m src expand --count 10000
```

A repeat call with unchanged inputs verifies hashes and preserves existing files.
A different sample needs a separate `--out-dir`. Rebuilding needs the local cleaned
corpus, manifest and full model environment. Notebook 05 reads the saved output.
````

</details>

<a id="source-reports-defense-notes-md"></a>

<details>
<summary>reports/defense_notes.md</summary>

SHA-256: `a719dba51babd8dbad2a2b5aa9ff5abc2b8cd4013a2062a0762bdfaa445ca553`

````markdown
# Defense Notes · human_v2

## Main presentation narrative

1. The task is three-class sentiment classification of Kazakh–Russian YouTube comments.
2. From 42,497 cleaned comments, 1,000 were sampled across 196 videos. The user manually labeled all of them.
3. After 19 `skip` decisions and one technical exclusion, 980 rows remain: 735 training/CV and 245 test examples.
4. The test has 49 videos absent from training. Four representations are paired with two classifiers.
5. fastText + LR has the highest observed test macro-F1, 0.583, with 0.592 accuracy.
6. Two of 16 comparisons are significant after Holm correction. Interpret the ranking with p-values and video-bootstrap intervals.
7. Show confusion matrices, negative-class behavior and density/length subgroups.

## What to open

- `notebooks/01_data_and_protocol.ipynb`: manual corpus and grouped partitions.
- `notebooks/02_model_comparison.ipynb`: all metrics and statistical tests.
- `notebooks/03_error_analysis.ipynb`: errors and subgroups.
- `notebooks/04_training_and_demo.ipynb`: retraining and the character TF-IDF + LR demo.
- `notebooks/05_automatic_expansion.ipynb`: the separate 10,000-row automatic extension.

Current figures are in `reports/figures/`; CSVs are in `reports/tables/`.
The older PPTX predates human_v2 and contains historical results.

## Questions and answers

**Who annotated the data?** One person: the initial 100 decisions and a blind queue
of 900. Human–human agreement was not measured; the agreed method does not require a second annotator.

**What happened to automatic labels?** They remain historical diagnostics. Current
classifiers train on human labels. The historical teacher's 64.1% agreement with
manual decisions is not the accuracy of the current models.

**Why split by video?** Comments from the same video share topics and vocabulary.
No video crosses the train/holdout boundary or different CV folds.

**Was the transformer fine-tuned?** No. A linear classifier is trained on mean-pooled
embeddings from a frozen encoder.

**Can old and new scores be compared directly?** They are not a paired estimate of
an annotation effect: both labels and partitions changed. The older experiment remains archived.

**How independent is the test?** Its videos are separate from training. Model
configurations come from the prior research stage, so the comparison is retrospective.

## How to describe the larger export

Say: “The project has 1,000 independently manual decisions. A model trained on human
targets generated another 10,000 labels, which the user subsequently checked. The
reviewed export has 11,000 human decisions with the manual/model-assisted methods
recorded separately. Model comparison is evaluated on the original human test.”

Distinguish independent manual annotation from model-assisted human review. Do not
transfer human-test accuracy to the reviewed extension: no separate accuracy
measurement was supplied for those rows. The extension excludes test videos.

## User-confirmed extension review

The user confirmed checking the 10,000 model-generated labels on 2 December 2026.
The current reviewed export contains 11,000 human decisions with separate methods:
1,000 independently manual and 10,000 model-assisted and human-reviewed. Original
model provenance is retained. There are 19 actual skips and one separate technical
exclusion; no additional skip labels were supplied. The human_v2 experiment and
its performance metrics are unchanged. [Review record](reviewed_expansion.md).
````

</details>

<a id="source-reports-error-analysis-md"></a>

<details>
<summary>reports/error_analysis.md</summary>

SHA-256: `f7ff96528e379744c928f70f754732d64a5afb3fb80545b775aae4db6a7d8176`

````markdown
# Model and error analysis · human_v2

Main test: 245 human annotations from 49 videos. Training also uses human labels from the same annotator.

| Representation | Classifier | Macro-F1 | Errors | Negative examples recognized |
|---|---|---:|---:|---:|
| Word TF-IDF | logreg | 0.489 | 119/245 | 25/63 |
| Word TF-IDF | svm | 0.475 | 119/245 | 27/63 |
| Character TF-IDF | logreg | 0.528 | 107/245 | 33/63 |
| Character TF-IDF | svm | 0.508 | 106/245 | 30/63 |
| fastText | logreg | 0.583 | 100/245 | 40/63 |
| fastText | svm | 0.578 | 99/245 | 39/63 |
| Frozen XLM-R | logreg | 0.566 | 104/245 | 40/63 |
| Frozen XLM-R | svm | 0.404 | 115/245 | 13/63 |

## Confusion matrices · logistic regression

Rows are human labels; columns are predictions in `pos / neg / neu` order.

| Representation | pos | neg | neu |
|---|---|---|---|
| Word TF-IDF | 69 / 22 / 24 | 14 / 25 / 24 | 17 / 18 / 32 |
| Character TF-IDF | 80 / 19 / 16 | 15 / 33 / 15 | 21 / 21 / 25 |
| fastText | 66 / 27 / 22 | 6 / 40 / 17 | 8 / 20 / 39 |
| Frozen XLM-R | 65 / 30 / 20 | 3 / 40 / 20 | 13 / 18 / 36 |

## Code-switching density

| Group | n | Videos | pos/neg/neu | Word TF-IDF | Character TF-IDF | fastText | Frozen XLM-R |
|---|---:|---:|---|---:|---:|---:|---:|
| mono | 79 | 49 | 38/22/19 | 0.478 | 0.549 | 0.626 | 0.572 |
| low | 69 | 47 | 30/21/18 | 0.372 | 0.455 | 0.580 | 0.463 |
| med | 48 | 36 | 25/10/13 | 0.565 | 0.563 | 0.551 | 0.558 |
| high | 31 | 22 | 14/9/8 | 0.474 | 0.536 | 0.566 | 0.655 |

## Length

| Group | n | Videos | pos/neg/neu | Word TF-IDF | Character TF-IDF | fastText | Frozen XLM-R |
|---|---:|---:|---|---:|---:|---:|---:|
| ≤6 words | 47 | 35 | 23/7/17 | 0.544 | 0.629 | 0.634 | 0.448 |
| 7–15 words | 106 | 41 | 44/28/34 | 0.478 | 0.485 | 0.565 | 0.549 |
| ≥16 words | 92 | 42 | 48/28/16 | 0.451 | 0.523 | 0.573 | 0.474 |

Subgroup results are descriptive: class composition and length differ. Density is measured by a dictionary independently of manual sentiment.

## Error examples

The first 12 errors of the system with the highest observed macro-F1, ordered by ID. These examples are illustrative; error types have not been coded to estimate their prevalence.

| Case | Human label | Prediction | Text |
|---:|---|---|---|
| 2 | pos | neg | Мне очень понравилось дизайнер Наталья ❤❤❤Иногда её так часто перебивают. |
| 3 | pos | neg | Назарбаев елге жаксылык коп жасады. Она жокка шыгармау керек |
| 4 | neg | neu | 3 номердеги Турганов таза агаш! Ордабасыдада косалкы курамда отырады, Шыкса сразу ошибка и гол жибереди! 1 труда Иртыш карсы канды ишкен, содан сон банкада отырады! |
| 5 | pos | neg | «Вот это уровень! Баян Алагузова и Турсенгали Алагузов — это уже не просто выпуск, это целая атмосфера ✨ Смотришь и понимаешь: настоящий уют — это не только интерьер, а люди, которые его создают ❤️ Хочется пересматривать и вдохнов |
| 9 | neu | pos | Дом сделан из кирпича и бруса. А состоит из надежд и мечтаний. |
| 10 | pos | neu | Алем Элтон Джон сияқты киiнiп алыпты ғой 😂😂 |
| 16 | pos | neu | Қанат ты прав. Чебатков взял , и обесценил вас . Выставил нас , глупыми . Хотя сам не является этническим Казахом . Қанат сіздікі дұрыс, керек емес бұндай қалжын . 🇰🇿❤️🇰🇿❤️🇰🇿✊🏽 |
| 18 | pos | neg | Именно осы подкастта реклама жоқ, тыңдауға кайф, ештеңе кедергі келтірмейді |
| 20 | neu | neg | Сұхбат алушы таза қазақша сөйлесе дұрыс болар еді. Калька көп сөйлеу барысында. Кәсіби журналист болмасаңыз, әрине кешірімді |
| 22 | pos | neg | Расул очень начитанный, приятно слушать. Истории его жесть просто |
| 24 | pos | neu | Мен подологпын, биз туралы алы ешким азил шыгармаган😂 |
| 26 | neg | neu | Халыкты алдаған шайтан дар,урылар Нурсултан аулети Сараның оли тири екенин жасырған халыктын каргысына ушырагадыктан |

[Full metrics and statistical tests](final_report.md) · [All errors](tables/reviewed_errors.csv)
````

</details>

<a id="source-reports-final-report-md"></a>

<details>
<summary>reports/final_report.md</summary>

SHA-256: `3b665534a0d5ca8384ac5537b25b652555daf2aee80957f6232a33a66718897c`

````markdown
# Kazakh–Russian Comment Sentiment Classification · human_v2

Yeskendir Kaldybek · current results after completing manual annotation

## Results overview

The experiment compares word TF-IDF, character TF-IDF, fastText and frozen XLM-R,
each with logistic regression and linear SVM. All current training and evaluation
targets are human labels. fastText + LR has the highest observed test macro-F1,
**0.583**, with **0.592 accuracy**. After 10,000 video-block permutations and Holm
correction, 2 of 16 paired comparisons have p < 0.05.

## Data and label provenance

Collection produced 53,257 unique comments including the early pilot download.
After excluding children's gaming sources, the main raw pool contains 51,425 comments;
42,497 remain after cleaning. The project sample contains 1,000 comments from 196 videos.

The user manually labeled the initial 100 comments and then a blind queue of 900
without model suggestions. Totals: 478 `pos`, 252 `neg`, 251 `neu` and 19 `skip`.
One pre-existing technical exclusion contains download artifacts. Its negative manual
label is retained in the complete export, but the row remains outside modeling.
There are 980 usable rows. Each target has `label_source=human` and
`annotator_id=reviewer_A`. The hashes of both manual input files are recorded.

## Protocol

The training/CV pool contains 735 rows from 147 videos. The holdout contains 245 rows
from 49 different videos. The partition was frozen before running the new models:
seed 2026, 200 grouped candidates, sentiment × density balance and a target holdout
share of 25%. Model scores were not used to choose the partition.

Each TF-IDF vocabulary is fitted on its training partition. fastText uses unlabeled
text only from training videos and excludes every sampled ID. Frozen XLM-R uses a
pinned encoder, mean pooling and a 256-token limit; encoder weights are not trained.
The shared linear classifiers use `C=1`, class weights and seed 2026.

The primary metric is macro-F1 over three fixed classes. Holdout inference uses paired
permutations and bootstrap resampling of whole video groups, 10,000 draws per pair,
95% percentile intervals and Holm correction over 16 prespecified comparisons.
McNemar is an auxiliary accuracy diagnostic. CV is descriptive because training folds
overlap. Representation configurations come from the previous stage, so the comparison
is retrospective and exploratory.

## Metrics

| Representation | Classifier | CV macro-F1 | Accuracy | Macro precision | Macro recall | Test macro-F1 |
|---|---|---:|---:|---:|---:|---:|
| Word TF-IDF | logreg | 0.479 | 0.514 | 0.492 | 0.491 | 0.489 |
| Word TF-IDF | svm | 0.462 | 0.514 | 0.479 | 0.473 | 0.475 |
| Character TF-IDF | logreg | 0.553 | 0.563 | 0.529 | 0.531 | 0.528 |
| Character TF-IDF | svm | 0.554 | 0.567 | 0.523 | 0.512 | 0.508 |
| fastText | logreg | 0.562 | 0.592 | 0.595 | 0.597 | 0.583 |
| fastText | svm | 0.573 | 0.596 | 0.577 | 0.585 | 0.578 |
| Frozen XLM-R | logreg | 0.497 | 0.576 | 0.577 | 0.579 | 0.566 |
| Frozen XLM-R | svm | 0.342 | 0.531 | 0.578 | 0.429 | 0.404 |

The highest pooled CV macro-F1 is 0.573 for fastText + SVM. The main test contains
115 positive, 63 negative and 67 neutral examples. Notebook 02 also reports a
constant classifier using the training-set majority label.

[Full paired tests and intervals](tables/paired_tests.csv) ·
[Error and subgroup report](error_analysis.md) · [Error-analysis notebook](../notebooks/03_error_analysis.ipynb)

The significant Holm-adjusted comparisons are fastText + SVM versus XLM-R + SVM
(Δ macro-F1 = +0.174, p = 0.0195) and XLM-R + LR versus XLM-R + SVM
(Δ = +0.162, p = 0.0144). fastText + LR exceeds XLM-R + LR by only 0.017,
with Holm p = 1.000. Its point-estimate lead over that system is not statistically established.

## Research hypotheses

| Hypothesis | Finding under this protocol |
|---|---|
| H1: frozen XLM-R performs best overall | Not supported: fastText + LR has the highest observed score (0.583), versus 0.566 for XLM-R + LR; their difference is not significant after Holm correction. |
| H2: the transformer's advantage decreases with mixing density | Not supported by the descriptive pattern. The XLM-R − fastText LR gap changes from −0.053 in `mono` to +0.089 in `high`, where XLM-R scores 0.655. |
| H3: fastText loses less quality as mixing increases | Not supported by the descriptive endpoints: the `mono` → `high` decline is 0.060 for fastText + LR, 0.013 for character TF-IDF and 0.004 for word TF-IDF. |

Density analysis covers 227 of 245 test rows. The `high` group has 31 examples:
14 positive, 9 negative and 8 neutral. Differences in subgroup macro-F1 are not causal
effects: length, topics and class composition also differ. No separate statistical
test of the representation-by-density interaction was performed; subgroup tables remain descriptive.

[PCA of frozen XLM-R embeddings](embedding_pca.png) illustrates these 227 texts.
The first two components explain 44.1% of variance. The projection is an illustration,
not an evaluation of the classifier.

## Limitations and reproduction

All manual decisions come from one person; independent human–human agreement was not
measured. Density is dictionary-based rather than manually labeled token by token.
The sample is enriched for mixed text, and comments may be contextually ambiguous.
Historical automatic labels are retained for diagnosis and are not current training
targets. They agree with 629 of 981 non-`skip` manual decisions: 64.1%, κ = 0.457.
That agreement is not the accuracy of the final classifiers.

Previous reports, tables and notebooks remain in `reports/history/silver_v1/`.
Their partitions differ from human_v2, so score differences cannot be attributed
directly to manual relabeling. See the [README](../README.md) for commands, and
`data/labeled/human_v2/experiment.json` plus `reports/tables/input_sha256.json`
for versions and source hashes.

## Additional automatic corpus extension

After the main comparison, fastText + LR trained on 735 manual targets annotated
10,000 additional comments. The combined export contains 11,000 decisions with
explicit sources. All holdout videos were excluded from the extension. At the original generation stage, these labels had no manual validation; the user
has since confirmed reviewing them, as recorded below. The earlier 0.592 accuracy
belongs to the human test, not to these 10,000 rows. The extension has not been used to
retrain the eight systems and does not change their reported metrics.
[Expansion report](automatic_expansion.md) · [Notebook 05](../notebooks/05_automatic_expansion.ipynb)

## User-confirmed extension review

The user confirmed checking the 10,000 model-generated labels on 2 December 2026.
The current reviewed export contains 11,000 human decisions with separate methods:
1,000 independently manual and 10,000 model-assisted and human-reviewed. Original
model provenance is retained. There are 19 actual skips and one separate technical
exclusion; no additional skip labels were supplied. The human_v2 experiment and
its performance metrics are unchanged. [Review record](reviewed_expansion.md).
````

</details>

<a id="source-reports-history-silver-v1-notebooks-readme-md"></a>

<details>
<summary>reports/history/silver_v1/notebooks/README.md</summary>

SHA-256: `a9ab0e533964aed59e1ba4c503eb273495636b018d3189d9013137d21cd4f6ce`

````markdown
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
````

</details>

<a id="source-reports-history-silver-v1-project-annotations-before-manual-csv"></a>

<details>
<summary>reports/history/silver_v1/project_annotations_before_manual.csv</summary>

SHA-256: `b9904f3ba1ffff5c2de224a92da17030a43517c7c6e4ec0a13f24c224e8fb2dc`

````csv
comment_id,text,sentiment,density,base_lang,video_id,n_tokens,sample,label_source,annotator_id,annotation_model,annotation_revision,model_sentiment,model_confidence,low_confidence,evaluation_role,exclusion_reason,notes
UgyaqYRx-EtNn0pk7x14AaABAg,"Құдалар Қордай жақтан дегенде жаныстар шығар деп ойлап едім,алыс беріс қылам десен, Жаныс пен жекжат бол дейді Бөлтірік шешен❤❤",neu,mono,kk,qJu2aMg3eqE,20,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.379799,True,frozen_training,,
Ugw0OHoG8SCuXrG3OOF4AaABAg,Чисто Талғат КРАШ бауырым үшін келдім,pos,low,kk,uMjQdiHwm74,6,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.511708,True,frozen_training,,
UgzGdwOSY9m2_8h68vl4AaABAg,"Кто виноват этот козел Назарбаев виноват, незнаю как дальше наши внуки будут жить.А как было при Кунаеве к",neg,mono,ru,sGB3P0vlLpY,19,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.860605,False,frozen_training,,
Ugxxb4PQMzttvo1xgqV4AaABAg,"Менің тағдырыма ұқсайды екен,өткен өмірім көз алдымнан лента боп өтті ғой,күйеуі де менің күйеуіме ұқсайды екен,мінезі,бесаспаптығы,ауру бала баққанымыз,түнімен ұқтамай,сақылдап судорогы ұстайтыны,23ке келіп өмірден озды балам,сонда тастап кетпей қасымда болғаны үшін менде жолдасыма ризамын.Кәзір бәрі жақсы,2қыз бір ұлым бар,шүкір солар аман болсын,еліміз аман жұртымыз тыныш болса болғаны🤲",pos,low,kk,Q-e6H8FJXD0,59,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.400206,True,frozen_training,,
UgwtsDVyywDMbfqd3nV4AaABAg,Истинная причина тут поиск интимного партнера ! Нужно было позвать сексолога! Как женщины блудят !,neg,mono,ru,1EO8eGv-ugw,13,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.537279,True,frozen_training,,
UgyC0krM4oFp3cneuJV4AaABAg,Масяня про пельмени со всем забыл😂,neg,mono,ru,WjIMIRApBLY,6,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.525282,True,frozen_training,,
UgzIgVwuVQUd1AWM_Hp4AaABAg,Не могу! Она так похожа на казашку - прикольно кареянка с внешностью и замашками казашки😂 (чем-то похожа на мою подружку детства Арну) Это смесь наверно на уровне земли😂,pos,mono,ru,BsQXtMRD-uI,28,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.621811,False,frozen_training,,
UgzxJgdad90oXRo5bgh4AaABAg,"Нам надо бояться талибов,а не РФ и Китая,а у нас есть армия?",neg,mono,ru,0LLTVBsC56M,14,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.637257,False,outside_frozen_training,,
UgxYqfJsXiY2KW3RuYZ4AaABAg,Трагедия деген не? Оқушыдан сынақ алып жатқан сияқты,neg,low,kk,cDewemM3MY4,8,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.771844,False,frozen_training,,
UgzP-2Qfd3nn30tuN7B4AaABAg,"Кірдің темасы өтті өзіме🤣🤣🤣 Қазір жақсф өмір сүріп жатырмыз, шүкір😂",pos,mono,kk,HzMW4T_EHG0,10,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.543299,True,frozen_training,,
UgyeuQKgMmNrhW18HrJ4AaABAg,"Дорогие дети, хватит обсуждать и осуждать своих родителей тех 80-90-х годов. Они нас воспитывали и давали нам то, на что они были богаты (духовно, материально и т.д.). Это мы сейчас сидим такие умные супер родителями себя выставляем - время покажет. И не факт, что нас наши же дети будут осуждать также. Любите и благодарите своих родителей. С возрастом они становятся очень ранимы, я это сейчас поняла.",neg,mono,ru,3Twb3mKi0k8,66,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.432976,True,outside_frozen_training,,
Ugx7SeeT8j1voenoa-54AaABAg,Озі байқамай айтып койыптығой,neu,mono,kk,d_a4gOV4BLw,4,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.399623,True,frozen_training,,
UgxlVpeTFUOjiCwzOy14AaABAg,ZAQ шакырыныздаршы жарады ол,neu,mono,kk,L9DIuJaBAmM,4,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.529783,True,frozen_training,,
UgwdVBiNjhaSMMU5AE54AaABAg,Мына ведущий жүргізе алмайд,neg,med,kk,P7xE8HKkAlM,4,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.512454,True,outside_frozen_training,,
UgyJ62sPB3Iyga5ip6N4AaABAg,"Сказать, что я под впечатлением от этого интервью - это ничего не сказать! Маргулан - это не человек, это уникальный уникум! Про гардероб с одеждой для охоты смотрела, раскрыв рот. Спасибо Павлу за эти прекраснейшие 2 часа, 13 минут!",pos,mono,ru,Cmlbs-yLacU,35,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.911576,False,frozen_training,,
UgyooXODxJj8KL_k-gN4AaABAg,"Угааар, особенно Даке про мысык🤣🤣🤣👍🏻",pos,high,ru,f7v0hwkt-e0,5,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.63813,False,frozen_training,,
UgxedV6zmc2B4wcyBUt4AaABAg,Сабиранын артындагы аю маган пздц карап тургой нахуй))),pos,med,kk,LTQP6bpRx-o,8,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.598767,True,outside_frozen_training,,
Ugwj_vEzqpE10qcnDqF4AaABAg,"Почему про ИИ и примеры с карандашами он говорит - человек сам решает, что рисовать или как пользоваться ИИ. А вот как фильмы где показано, что-то негативно, типо сигареты или наркотики, то он перекладывает ответственность на себя как режиссера, а не на зрителя? Ведь зритель сам решает пользоваться или нет. Если видить это как негатив, то можно и ИИ видеть как негатив. В США был суд, где мальчик покончил жизнь самоубийством, и родители падали в суд на чат Джипити, что тот дал ему инструкцию... но на самом деле, тот инструкцию не давал, и очень часто напоминал о том, что не стоит этого делать. Первая часть подкаста, Нуртас очень позитивно открылся, но во второй части со своими запретами, раскрылся с другой стороны.. Команда Замандас - круто, что выехали зарубеж для подкаста! Мне казалось, что Кана мог еще бы позадавать вопросы, чтобы немного больше раскрыть нуртаса и его внутренний мир. Например, Нуртас сказал, что хочет создать одну платформу где будут только его фильмы, чтобы люди покупали подписку туда. Потом во второй половине подкаста, он говорит, что удалил все фильмы потому что там был показан негатив. Так как он будет возвращать эти фильмы? или будет убирать негативные сцены? переснимать их? немного противоречит сам себе",neu,low,ru,UWgvtJEPt5Y,200,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.574155,True,outside_frozen_training,,
UgztHN5tWOASqAfk7W94AaABAg,Смеялась до слёз 😅😅ишимаййй,pos,med,ru,bSSxPQEuSz0,4,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.748776,False,frozen_training,,
UgxvUT1dQNdGXGZWE1p4AaABAg,"Мына Данияр ма аты кім, внимание жетпей, көзге түсе алмай журген біреу по ходу. Нервыма тиіп, көруге желание құртты",neg,med,kk,93GKnLcvqeE,19,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.529695,True,outside_frozen_training,,
Ugwy-L12cpcckwcktuB4AaABAg,Дыммм күлкісі жоқ өтрік күліп отырғо бәрі,neg,mono,kk,nGyMAPSZATI,7,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.623285,False,frozen_training,,
UgxoJfwpTTpSJADllpR4AaABAg,"Таншолпан и Таншолпан 2 приезжайте в Саратов, в России)",neu,mono,ru,76M5I0WzoaI,8,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.802031,False,frozen_training,,
UgyN66MR7-4K0lpWXN94AaABAg,Киваютна европу и америку типа у них еще хуже,neg,low,ru,sGB3P0vlLpY,9,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.913772,False,frozen_training,,
UgwlxkQ0pd8Nsn09tPB4AaABAg,"Айна молодчина!! Обожаю тебя и твои концерты! А какая женщина - вах! Скромная, красивая, с чувством юмора! Загляденье! ♥",pos,mono,ru,SDw56YBq7kI,17,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.929238,False,frozen_training,,
UgwC6KftqPmCyEAP7qZ4AaABAg,Бүгінгі эфир тамаша өтті. Себебі Роза ханым ашшы да болса шындықты айтады. Розадан сұхбат алған әр ер азамат өздеріне ой түйіп ер азаматтар арасында қолға алынады деп,pos,mono,kk,m6Qxcd9kK1I,27,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.494543,True,outside_frozen_training,,
UgyC5Ad5k_FuzBixNn54AaABAg,Мне лично дом понравился очень. Очень скромный хозяин дома.,pos,mono,ru,iufdIidhOi8,9,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.912671,False,frozen_training,,
Ugz_awn5Tu_6jP-FUTl4AaABAg,"Неге Аңсағанның аты дұрыс жазылмаған, ужыыс😒",neg,low,kk,l7sLh2WJAtg,6,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.877225,False,outside_frozen_training,,
UgwjdrKIhNbcTOfNYf14AaABAg,"Кыздарики дома сидите а! Подкаст с Мужиками веди Бро!! А Каз кыздар подкаст а, ертен шиголдар и т.д... дно ,,, ляляля...",neu,low,ru,wwhzswJvKvQ,21,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.396769,True,outside_frozen_training,,
UgxG7I_bLnekSUcla0B4AaABAg,"бақытты болыңдар, орамал таққан той жасаған қызмызға рйзамын,",pos,mono,kk,qJu2aMg3eqE,8,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.407496,True,frozen_training,,
Ugz_yXJCM3d9TxAcVwF4AaABAg,"Нагимуша, попробуйте послушать группу NeonWinchester. Тоже наши ребята с Казахстана. Песни и смыслы очень интересные у них.",pos,mono,ru,8_KaCscwLnk,17,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.678376,False,frozen_training,,
UgyZK8q5j-ueSj9sBCt4AaABAg,"Біз қасқа халық екенбіз ғой, орысша емес не қазақша емес сөйлейді екенбіз ғой",neu,mono,kk,uV2A8LvBSVw,13,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.474306,True,outside_frozen_training,,
Ugw0t1q0DuhiOs743fJ4AaABAg,"Дмитрий мырза отбасымен өте карапайым екен, үйі расымен жыл таңдауына лайықты, жұбайы екеуі өз істерінің мамандары және осындай керемет жандар Қазақстан елінде қызмет жасап жатырғандарына ризамын. Отандық өніммен.",pos,low,kk,iufdIidhOi8,28,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.843543,False,frozen_training,,
UgyjuRDO1zfscFmsalZ4AaABAg,Казахстан останется тигром Центральной Азии,neu,mono,ru,aD1ybj4f0bA,5,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.486452,True,outside_frozen_training,,
UgzeA2ClEni5Dz7igMF4AaABAg,Бахтты болындар Султан Диана ❤,pos,mono,kk,wl2h15adbwc,4,natural,human,reviewer_A,,,pos,0.66471,False,human_holdout,,
UgzoyGUdCCC6urcDSpl4AaABAg,Орынтай мені қайда әкелдің деп отырғой ішінен🥴,neg,mono,kk,LMzpJ6T0DL8,7,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.519971,True,outside_frozen_training,,
UgzMONMzJaxz-iqWf094AaABAg,Внимание !!! Дорогие наши ведущие и гости большая просьба разговаривая и обсуждая пожалуйста говорите по РУССКОМУ ЯЗЫКУ вас смотрят не только одноязычники😂 бля ягомчи намефахма когда вы на своём нам ж интересно ❤ спс за понимание,pos,low,ru,GVyoPzYmA8M,34,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.367438,True,frozen_training,,
UgwlNH6AUOPH1xBR--J4AaABAg,"осы выпускта алдиктын ой орисине тан калдым 🎉 букил коллабтарын, гонорарларын, фиттарын толык айтып шыктыгой очень искренний, классный выпуск был 🙏🫶",pos,med,kk,91FWcOzit7o,19,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.780457,False,frozen_training,,
UgypY9LRFRbOTF3Zah14AaABAg,"Неткен шынайы, биік, тартымды тұлға Мұхтар Мағауин Ата❤❤❤ Ризамын. Жаны жұмақта болсын😢 Қазақ жақсы болса, Мұхтар аға ортамызда жүріп, кетер еді... Қазақ Мағауин Атаға еш лайықты емес😢😢😢",pos,mono,kk,DF2wRecVKc8,27,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.424947,True,frozen_training,,
Ugz4ipPPRkMMVXzJsod4AaABAg,"Айран, вы что теперь Кунаеву кости про вать вздумали. С Назарбаевым у вас выходит пшик.",neg,mono,ru,i6oDkkHm0HI,15,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.879469,False,outside_frozen_training,,
Ugy47hqLhI88cOP4VVt4AaABAg,"😂😂 ех қарын ашатын жері бар екен, соңғы жақтары. 1:26 осы жері.",pos,mono,kk,ofOExoa06_Y,10,natural,human,reviewer_A,,,neu,0.631477,False,human_holdout,,
UgyHhdiQGdBb5uTIbaB4AaABAg,Тишон🔝🔝🔝 әзілі масқара деңгейі масқара екен👍👍👍,pos,mono,kk,Htmm1iD3yM4,6,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.850885,False,outside_frozen_training,,
UgyHnzG6gg0Etv39Mbl4AaABAg,"Президент должен быть чистым от всех грязей! Он лицо целой наций. Если он предал самого близкого человека, как он может быть президентом. Назарбаев очень плохой пример показал. Он портил жизнь молодинких девчат, моложе намного своих дочерей. Бедные дети. По его примеру поступили почти все чиновники и богатые люди. Эти люди без чести и совести. Крупные воры, коррупционеры появились при помощи Назарбаева-президента. Особенно его дети, друзья, родственники и любовницы. Сразу стали млдерами. Вот что творил Назарбаев.",neg,mono,ru,xzeLdYzW9-s,76,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.890984,False,frozen_training,,
UgxnaA2844ezUqzW3Al4AaABAg,Ужасно даже не хочу слушать. Противно слушать и да мне жалко просто этих мальчиков это ужасно,neg,mono,ru,mUh62DzcU_Q,16,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.931607,False,outside_frozen_training,,
Ugw8i5idzhnguiq1G9d4AaABAg,Аллах всё видит и он справедлив . Маме силы и здоровья . Соболезнования маме .,pos,mono,ru,AJzBPa1nK0A,12,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.665063,False,frozen_training,,
UgzGOQ1z1hMQIC_rI_V4AaABAg,"Қаям жеп қойдығой әр сөзге прикол тығып, не әңгімесін до конца айтқызбайд ырбыңдап",neg,low,kk,LMzpJ6T0DL8,13,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.497051,True,outside_frozen_training,,
Ugwol2j9wERPcJML3oN4AaABAg,Начало идет с алко-это база этого печального пути зависимых.,neg,mono,ru,i9znMTmqWMc,10,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.840515,False,frozen_training,,
UgzVb8rzST7o4tbP08x4AaABAg,Құлақтарыңа алтын сырға!,neu,mono,kk,KUMQdU6zpAQ,3,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.442637,True,outside_frozen_training,,
UgwCrNyC_Vcy3JbGpRN4AaABAg,Это называется (новый) справедливый Кызыкстан по Токайский 2060. Какой ПОЗОРРР. Короче говоря нету будущего Кызыкстана товарищи казахи. Это ПИПЕЦ.,neg,mono,ru,sGB3P0vlLpY,18,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.690334,False,frozen_training,,
UgwblF4frC77GIXsHAp4AaABAg,У Амира Танхаус лучше 👍👍👍 со вкусом,pos,mono,ru,R8oVrPHmDMg,6,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.834427,False,outside_frozen_training,,
UgyOOLWKGQZXl7ueCZt4AaABAg,"Былтыр қыста біздің мысық екі сағаттай бөлмеде төбедегі светке қарап мияулап есімді шығарған ұшып жүрген ештеңе де жоқ, видеоға түсірір тик токка салғам бәрі айтып жатыр мысық көред ондайды деп",neu,mono,kk,LvypS01UNs8,30,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.438035,True,frozen_training,,
UgxaFOwvK9sYGIGemzh4AaABAg,"Алем пример мужчины как можно относиться с трепетом и любовью к любимой женщине, с уважением .. в нашем маскулинном патриархальном обществе поощряется игнорирование женщины и даже слегка ее принижение. Наверное это очень редкий пример когда артист взял супругу на передачу/подкаст/эфир, чтобы показывать свою любимую. Конечно еще пример Беркут и Аиша, но это дуэт.",pos,low,ru,Ojshj5Ada10,54,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.478195,True,frozen_training,,
UgwMVMhD4rsX9CrpGQ94AaABAg,"Расул очень начитанный, приятно слушать. Истории его жесть просто",pos,mono,ru,P7xE8HKkAlM,9,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.923127,False,outside_frozen_training,,
Ugw_qaOWIrjsoUtwtXZ4AaABAg,Рахмеет коп сіздерге❤,pos,mono,kk,Y2T__fYAOIY,3,natural,human,reviewer_A,,,pos,0.688406,False,human_holdout,,
Ugxzoun1QejoAq1oG_x4AaABAg,Как много рекламы емае от ютуба,neu,mono,ru,VD8ZePMUn-M,6,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.439827,True,outside_frozen_training,,
Ugya4SZ5j5CY7GJ8hfl4AaABAg,"Просто жил с парнем, был пидором, а потом решил, что он девушка...😂",neu,mono,ru,HU_DDDWK0jc,12,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.517337,True,frozen_training,,
Ugw8iEMdZPkkHoYppfN4AaABAg,Алем Элтон Джон сияқты киiнiп алыпты ғой 😂😂,neu,med,kk,a1cDRMDe83I,7,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.487216,True,outside_frozen_training,,
UgzLu7zxxmL8HBR5aBd4AaABAg,Тишон-Дорохов сиякты хаммени приколга тигип кеттиго 😂😂😂,neu,low,kk,Htmm1iD3yM4,7,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.459831,True,outside_frozen_training,,
UgxEzw82oJhOKy-wGQ14AaABAg,"Дос жылатып, дұшпан күлдіріп айтады деген Саятты сабырға шақырып отырған ы достығы ғой достарының",neu,mono,kk,EGeakUBW_Aw,14,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.402003,True,frozen_training,,
UgzP56XJa_AM5WIBmEJ4AaABAg,токаш писиргенин айта бергени. нес токашын не керек олтирип алып алганнан кейин,neu,low,kk,NUBQCjm3Oxc,12,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.412993,True,outside_frozen_training,,
Ugzq9rLLo0qt5TqEIwZ4AaABAg,Про обувь отдельный рахмет!,pos,med,ru,KUMQdU6zpAQ,4,natural,human,reviewer_A,,,neu,0.667752,False,human_holdout,,
UgzskI8TQmPVT91cSJB4AaABAg,"это возможно лучший стендап за последнее время, что я смотрел, ходил на поперечного в Дублине и было хуже",pos,mono,ru,az4HMAEV2fs,18,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.503848,True,outside_frozen_training,,
UgwJjIucwKTai4nhqgx4AaABAg,"Именно осы подкастта реклама жоқ, тыңдауға кайф, ештеңе кедергі келтірмейді",pos,low,kk,wwhzswJvKvQ,10,natural,human,reviewer_A,,,neu,0.460583,True,human_holdout,,
UgzzsrFsvExZtJZnFGB4AaABAg,"Пздц как скучно, ожидала большего",neg,mono,ru,tiCpRMTarzk,5,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.904863,False,frozen_training,,
UgxAB2hUpOaaUSc1w9F4AaABAg,у нас уже почти всех инфоциган переловили . скоро и его очередь,neu,mono,ru,8Of7EpWjy6Q,11,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.662006,False,frozen_training,,
Ugz4A2KPsslfwQc89ht4AaABAg,"Извольте,смотреть из не желаю...",neg,mono,ru,HU_DDDWK0jc,5,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.739366,False,frozen_training,,
Ugwgm60aBKZrzRqb9IN4AaABAg,Күшті қызық шыққан. Екінші рет қайталап көріп жатрм,pos,mono,kk,a1cDRMDe83I,8,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.455398,True,outside_frozen_training,,
UgyVJPQ7mxOxNSPd1El4AaABAg,Надо пушниной заниматься. В Астане будет актуально,neu,mono,ru,NFfOIt9slRY,7,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.721405,False,frozen_training,,
UgyxjfkPOBtS49-83KF4AaABAg,Осы подкасттан кейін көргім келми қалды.Мәдениеттің М әріпі жоқ.Сөзді бөліп ортасына өздерінікін тығып миды су қылып жіберді спс.,neg,low,kk,zWmR7JHdZUU,20,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.704114,False,outside_frozen_training,,
Ugy3Uwj5uVsxFzptXqF4AaABAg,"в Азербайджане Казахстане в судах творится ужас , у кого связи и деньги тот и прав",neg,mono,ru,W7y5gO4upmg,15,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.872159,False,frozen_training,,
Ugwb9BjCY_gphmR63gB4AaABAg,Я русский - но я считаю казахи победили! Казахи - братья!,pos,mono,ru,nKIj3_e_mjM,9,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.786759,False,frozen_training,,
UgyCDIiJ3HMh7ETbPzl4AaABAg,Вау! прям зашло!))),pos,med,kk,BsQXtMRD-uI,3,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.934426,False,frozen_training,,
Ugw3xLSOF8JoBlct8JZ4AaABAg,Слезы мужчины без алкогольного опьянения это не слабость. Это большая смелость🔥🔥👏🏻👏🏻,pos,mono,ru,3Twb3mKi0k8,11,natural,human,reviewer_A,,,pos,0.800179,False,human_holdout,,
UgwIniWW6G2oFsPp5H54AaABAg,"Алла жандарын жәннатқа жіберсін! Біздің билік шындықты әрине жасырады,артынан өтірік айту үшін",neg,mono,kk,_f_JBYcG3SY,13,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.400082,True,outside_frozen_training,,
UgxL9BVdDePdBvUoMft4AaABAg,"Выпуск интересный, но из за юриста невозможно смотреть, сижу и прокручиваю ее, просто ноооль этикета",neg,mono,ru,1EO8eGv-ugw,15,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.63113,False,frozen_training,,
UgzKzuAzp4MNC1XpipV4AaABAg,"Ей не нужно было писать заявление на попытку износилования , не износиловали же, может никто и не пытался даже, она мечтала уехать из страны в европу , один бог знает что там было на самом деле, у самой дочь 21 год, и она у меня не ездит в коттеджи где парни и вечеринки, она учится работает очень серьезная ...",neu,mono,ru,AJzBPa1nK0A,55,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.565981,True,frozen_training,,
UgzBzkHW9f0Q4K4fZ894AaABAg,"ЖАМАНДЫҚТЫ АЛЛА ТАҒАЛАМЫЗ ЖІБЕРМЕЙДІ, (СОҒЫС, АШТЫҚ, Т.Б). ОЛ ЖАМАН АДАМДАРДЫҢ ТЕРІС ТАҢДАУЫ. АЛЛАМЫЗ ТАҢДАУ БЕРГЕН, ТҮБІНДЕ ӨЗІНЕ ЕСЕП БЕРЕТІНІ АНЫҚ.",neu,mono,kk,889fr3XwCTQ,21,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.454933,True,outside_frozen_training,,
Ugxtk2pFX1ne2aTHUAd4AaABAg,"Кажетта, ты молодец! Дай Тенгри тебе всего наилучшего!",pos,med,ru,gn1H0kaYKX0,8,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.919292,False,frozen_training,,
UgwZrvsjn8G-M59u1w94AaABAg,Этих ребят не знаю... Не знаю казахский язык... Но все равно посмотрел... Маргулану спасибо!,pos,mono,ru,cZmSUujnDK4,14,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.709268,False,outside_frozen_training,,
UgzZtVdou09ORyOT1gF4AaABAg,"Жанар Хамитова кайтыс болар алдын интерьвюында осылай күле беріп, бүр түрлі боп калған еді ғой. Бәрі депрессияда деген еді сол кезде. Артынша кайтыс болды. Бұл қызда психологиялық бұзылыс бар секілді😢 ертерек көмектесу керек",neg,low,kk,heBbNw2ZO0w,33,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.491065,True,outside_frozen_training,,
UgzifAUtoX1oYZJF_bV4AaABAg,"Жүргізуші көп сөзін бөле берді ғой,тыңдаған үстіне тыңдағың келіп тұрғанда",neu,mono,kk,06GiIJVk3Gs,11,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.475124,True,frozen_training,,
UgyW_eOXfiNRs8gbpX54AaABAg,Продвигаю. Пусть виновные будут наказаны,pos,mono,ru,AJzBPa1nK0A,5,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.404742,True,frozen_training,,
UgxqBpGyorKEIWMutEV4AaABAg,"Айсултан душный, не смогла досмотреть",neg,mono,ru,q9DPrptVi7s,5,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.882824,False,frozen_training,,
Ugz0tzjryPTZkAQYLVJ4AaABAg,"Казахстанская полиция и следствие давно уже не внушают доверие. Я сама столкнулась с такой ситуацией, Это было лет 25 назад. Мы подростками с подругой шли по обочине дороги в деревне. Мимо нас проехал парень на автомобиле, ну мы продолжали идти дальше. Мы даже не придали значения тому, что он остановился позади нас, затем опять завел машину и резко сдал назад, наехав на мою подругу. Я незнаю каким чудом она избежала переломов, только рваные раны и ссадины. Всё очевидно, наезд на пешехода задним ходом на тротуаре. Приехала полиция, нас увезли на дачу показаний, и что Вы думаете ? В процессе опроса мы медленно из потерпевших начали становится подозреваемыми. Так как этот козёл, именно так я его имею права называть являлся в деревне достаточно ""деловым"". Мне повезло лишь поэтому, что у меня мама работала в юридической сфере. И один звонок ей, стоил многим увольнения. Она лишь сказала одно предложение. Ещё один не правильно заданный вопрос моей дочери и я лично напишу заявление по покушению на убийство моей дочери. Это страшно, что происходит в Казахстане да и в России не лучше. Я когда стала взрослой, получила образование по направлению ""юриспруденция"". И даже успела поработать пол года в прокуратуре, на большее меня не хватило. Это УЖАС 😰",neu,mono,ru,zUa-Vh-75Hs,200,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.530308,True,frozen_training,,
UgzGe7x8QLiP7TNFAlB4AaABAg,Дом напоминает из игры Симс 😄 очень красиво 😍👍🏻,pos,mono,ru,RlApaMZ08co,7,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.874225,False,frozen_training,,
UgybpV2o94dYRyYvfqJ4AaABAg,"Мать на лавке плачет- ведущая умыбается, тут горе а не радость, противно смотреть",neg,mono,ru,IkNUGh17_yA,13,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.894394,False,frozen_training,,
UgwNpWhMUcMN03Lybrx4AaABAg,"мынау енді потолок подкаст болды, дәстүр подкаст екенін тіпті ұмытып кетіппін тыңдап отырып😁 Мадияр ағаға респект! тыңдап отырып, көп затты ұғынып біліп алдық, дәстүр подкасттың өзінен осыншама инсайт алдық 👍🏻🤍",pos,mono,kk,Rq5cVjsg2KY,29,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.38247,True,outside_frozen_training,,
UgwuPTpn2OK8qrrUR154AaABAg,Қанат Алжаппаров шақырш,neu,mono,kk,M3b8vaVQvMU,3,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.656798,False,outside_frozen_training,,
UgwY3mBXP-fC90FR8gB4AaABAg,Алмаз Мержакыповты шакырындаршыыы,neu,high,ru,LMzpJ6T0DL8,3,natural,human,reviewer_A,,,neu,0.470149,True,human_holdout,,
UgzjWqGWxfC6d1LLUqZ4AaABAg,На мой номер,neu,mono,ru,IkNUGh17_yA,3,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.843725,False,frozen_training,,
UgwDFGt91ySerCiLwt54AaABAg,Мен барин сигем просто поддержка жок😢😢😢 серезно айтып отрм,neg,med,ru,gQ2r5A3-YYs,9,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.814043,False,frozen_training,,
UgxhoZoAGGKn557OOA14AaABAg,Осы ішіне жын кірген адамдар өзіне қол салып өліп қалса оларға жаназа намазын оқиды ма?,neg,mono,kk,4_zQuScH9wQ,15,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.561653,True,frozen_training,,
Ugx0sMg7fL-KTXZONv54AaABAg,"С первых минут КАЗАХИ МОИ ЛЮБИМЫЕ. ГОРДОСТЬ ДО СЛЁЗ. Какой мудрый, какой умный, какой чуткий! Просто восторг. Настоящий Казах. Настоящий человек. Именно такие Казахи сердце Казахстана. Именно такие мировые люди. Браво.",pos,mono,ru,nKIj3_e_mjM,31,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.892552,False,frozen_training,,
UgwqhdjAf4YHydh8DK14AaABAg,Супер простой архитектор Казахстана и лучший,pos,mono,ru,iufdIidhOi8,6,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.877586,False,frozen_training,,
UgyTJS2WK5gCQRirXPd4AaABAg,Дамыган заманда Кайдагы Шайтан Доктор баргои неге барып каралмаисындар Оз озынды кыйнап журсындер,neu,mono,kk,LzlGnOkySdo,13,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.427214,True,outside_frozen_training,,
UgyJ0JjbbxBy411pvQ94AaABAg,Такое ощущение что Ильхам ака пришел на ЧБД не дают нормально рассказать,neg,mono,ru,OQYZFM8F5_4,12,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.7394,False,outside_frozen_training,,
UgxJEmRVZp1NROQ2aOJ4AaABAg,"У казахов всегда такая атмосфера уважения и любви. Казахи объединяют, искренний смех и дружба! Гордимся ❤️",pos,mono,ru,e8OQ7a13JVM,15,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.901549,False,frozen_training,,
UgxdFWk-CBDxII38XEZ4AaABAg,менде оз озиммен сойлесем а че,neu,low,kk,FoD3kTwy4JI,6,natural,human,reviewer_A,,,neu,0.401417,True,human_holdout,,сарказм
UgyV_Gm07R5fgpor8s94AaABAg,31:49 өздрі микрофонды урды ғой иә,neu,mono,kk,KUMQdU6zpAQ,5,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.609308,False,outside_frozen_training,,
UgzFmLYSP88Qi3WWLhR4AaABAg,Осы видеода 2:16минуттағы ерболаттың төмен қарап күлгенін кім көрді,neu,mono,kk,ivM-hWJ47eM,9,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.648037,False,frozen_training,,
Ugxa3vQT4b7EBC4oAx14AaABAg,Кешіріңіздер ханымдар қазақи тәрбиені дұрыс түсінбепсіздер Ырым тыйым адамға жаман болсын деп емес адам болсын деген негізде оны тек тәрбиені терісінен түсінген адам ғана озбырлыққа барады Қазақты өсірген 3 сөз Жаман болад Ұят болад Обал болад,neg,mono,kk,TdwUfSnjbn4,35,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.397059,True,outside_frozen_training,,
Ugzz3xuHIwX-a5bFoQ14AaABAg,в автократичнодиктаторской стране усиливают полицию им армия не нужна богачи вовремя свалят им страна не нужна,neg,mono,ru,0LLTVBsC56M,16,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.692866,False,outside_frozen_training,,
UgyFxpBqC9mPsH8swrF4AaABAg,"Какая харизма, столько женской энергии ❤супер красотка 😍",pos,mono,ru,Z97s1aUS3LM,7,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.9321,False,frozen_training,,
Ugzav1y2MIE0IclSV3p4AaABAg,"Сильный был подкаст, второй раз пересматриваю, все эмоции, как в первый раз, очень глубокие темы были. Особенно про родителей и их болезни, очень знакомо и больно, это слышать. much love❤❤❤",pos,mono,ru,8_KaCscwLnk,30,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.864251,False,frozen_training,,
UgzDGgyYFp_GR2grACJ4AaABAg,"Еркебұлан мен Маратқа көптен көп рахмет! Көтеріңкі көңіл сыйлап әрдайым жоғары деңгейде жүргізіп тұрады! Қызық премия Марат Еркебұланмен қызық, басқасын елестету мүмкін емес! Алла бастарыңызға амандық, дендеріңізге саулық берсін! Отбасыларыңыз аман, үйдегі қазынадай ата аналарыңыз аман болсын!",pos,mono,kk,cp5Cq8y6aUo,37,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.76063,False,outside_frozen_training,,
UgwmZKcKRD2L9b9X_1d4AaABAg,1:18:00 гала не деді түсінбей қалдм,neu,mono,kk,CbNVw0gBoeM,5,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.629725,False,frozen_training,,
Ugyf5hs1ZxkInuEkNQh4AaABAg,"Сауле, жаль не могу поставить много лайков, твой юмор супер, мы любим твой талант и нас много,",pos,mono,ru,Eu7BZbKr3So,17,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.750489,False,outside_frozen_training,,
UgxniyKC5wWvPkzsARJ4AaABAg,Алла Тагаланын кудыреты шексыз гои осы кызга Аиганымга енды аягына ота жасалмаса екен кулан таза жазылып кетсе екен Деп Алладан сураимын,neu,low,kk,SyOU3EVzr20,21,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.37912,True,outside_frozen_training,,
Ugx7NONYPCsp9ibjua94AaABAg,"Видно ,что Динара Сатжан любит свое жилище, хочет конечно подольше побыть дома, расстянуть свое удовольствие и в ванне полежать и понежиться, но так как постоянные разьезды, сьемки и передачи ,то не часто приходиться бывать дома, она много работает, создает комфортные условия для детей, чтоб ни в чем ненуждались и жили не хуже ,а даже лучше всех, все самое лучшее своим детям и для себя,любимой , но если вы, Бейбут показали просторный пентхаус за 100млн., зачем как бы такая большая площадь для житья бытья многие подумали представили сколько надо платить за пентхаус каждый месяц,? Но видимо такие запросы у Динары Сатжан, и вся это роскошь , интерьер ,картины стоит не мало денег и т.д это говорит о том, что Динара Сатжан трудоголик, работает не покладая рук, не сидит на месте, все время в движений и в потоке жизни🎉желаю нейссякаемой энергии и порывов для творения 🎉",neu,low,ru,mk_Hh4THd_U,144,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.486715,True,outside_frozen_training,,
Ugylb4dSSVlpQG66x8d4AaABAg,Она великолепна браво не когда не слышал её я просто восторге браво,pos,mono,ru,HgnaaWHD_nk,12,natural,human,reviewer_A,,,pos,0.899551,False,human_holdout,,
UgyoBFF8T13BrARY6_94AaABAg,Дегендей гений адам жатқан жері жаннат болсын,pos,mono,kk,DF2wRecVKc8,7,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.44274,True,frozen_training,,
UgwiQ_03ry-SyL336Y14AaABAg,"Күйзеліс туралы өлеңін естіп, бір өкіріп жылап алдым... (өзімді көргендей болдым)",pos,mono,kk,HzMW4T_EHG0,11,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.408469,True,frozen_training,,
Ugy_Vsrex6gqwYznePN4AaABAg,40:27 ас болсын жаным Алдик😂😂😂,pos,mono,kk,sbXYf7LnI7U,4,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.460258,True,outside_frozen_training,,
UgxweT2UvA6C4z1JuzN4AaABAg,"Я тоже люблю в темноте находиться и делать дела. Устаю, когда везде ярко свет горит.",pos,mono,ru,MtWWvuqq7Eo,15,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.770268,False,frozen_training,,
UgxoPPSfCmjJ0NOOfEh4AaABAg,Очень душевный был интервью👍3 часа так быстро пролетели.Айсауле такая граммотная😍Сома❤,pos,low,ru,8mfvCIWLhmY,12,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.906492,False,outside_frozen_training,,
UgyvOIdIs3d7PJhNvPF4AaABAg,Аелдын аузы тыныш болса сесья жаксы болат деп естигем,neg,low,kk,m6Qxcd9kK1I,9,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.470072,True,outside_frozen_training,,
Ugzp_0WoyRb-uYZMTel4AaABAg,Тұрардың дауысына сыныюамын ғой харизма ұрып тұр,pos,low,kk,4_zQuScH9wQ,7,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.522623,True,frozen_training,,
UgyNxoqWQ95GsPm9rol4AaABAg,"Жаль, что сейчас блогеры, в основном необразованные, становятся популярными, и молодое поколение видит легкий способ заработать большие деньги за короткий срок и также идеализирует таких блогеров. Верю, что в будущем все равно образованные, трудолюбивые и качественные люди будут ценны🙏🏻 Все пишут мудрая и тд, не вижу никакой мудрости, говорит хотели принести пользу в общество, какую пользу дали? Не знаю, я тут увидела только интерес к деньгам)",neg,mono,ru,8mfvCIWLhmY,66,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.617221,False,outside_frozen_training,,
UgxfBfVegihWFxxsfI14AaABAg,мендегі комплекс екі көзім екі түрлі содан ұялатынмын әуелі айнаға қарап сен әдемісің деп күніне айтатын едім қазір аваға фотомды смело қоя аламын екіншісі тісім қисықтығынан ұялатынмын қазір брекет тағып жеңдім,neu,mono,kk,P8cPGHIjM7o,31,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.42933,True,frozen_training,,
UgzRZbnsxw6db7blNJ14AaABAg,"Первый раз смотрел вашу программу, фуфло полное😢",neg,mono,ru,qVYRfIiCX7A,7,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.935592,False,frozen_training,,
UgwynSSSjefZLzCiSmR4AaABAg,Марғұлан ағаны тағы шақырсаңыздар нұр үстіне нұр болар еді),pos,mono,kk,cZmSUujnDK4,9,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.530571,True,outside_frozen_training,,
Ugw0nXn4eR3d8IbF3D54AaABAg,Мне очень понравилось дизайнер Наталья ❤❤❤Иногда её так часто перебивают.,pos,mono,ru,sTD-hZBRqt4,10,natural,human,reviewer_A,,,pos,0.912959,False,human_holdout,,
Ugx8yy-Czy1aZ2sLCXd4AaABAg,"Будучи не казахоговорящей казашкой much love❤ недавно начала смотреть қызық live. В полном восторге захотелось узнать ведущих глубже. Замандас, Үлкен рахмет 🙏 Идея того, что нужно не оглядываться, стараться меньше резать с плеча, а давать шанс, быть любопытным и открытым просто греет сердце. В период какого то разделения народа на нағыз қазақ и манғұрт, верующий неверующий, просто бальзам ❤ Как терапия какая то 😂",pos,low,ru,5_GnBoxWKjQ,61,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.69184,False,frozen_training,,
UgylBSm13TTQ9KIrmGR4AaABAg,"Айна ты лучшая! 😅 твоя подача и стиль, это то что попадает в меня. Привет от переехавшего в РФ из Караганды",pos,mono,ru,9pt1tWI1txM,20,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.886819,False,frozen_training,,
UgxAW33OB5_wH7NdOxh4AaABAg,36:21 а мы сейчас где???,neu,mono,ru,w25BBF43seo,4,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.78266,False,frozen_training,,
UgyekY0cgo0xNq7KKLV4AaABAg,"Я сегодня впервые увидела вашу передачу очень интернсная даже не представляла себе, что в Казахстане у нас есть такие красивые дома и живут такие промтые люди я очень пайда теперь буду все выпуски смотреть очееень интересно и можно помечтать я думала, что такие дома только в зарубежных странах😅.И даже не представляла себе даже не мечтала воообщееем супер передачу молодцы",pos,low,ru,dCCNmla8a7Y,60,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.825262,False,outside_frozen_training,,
UgxLWtk3u6BbWVG__X54AaABAg,Тест бағасы қанша ?,neu,mono,kk,Y2T__fYAOIY,3,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.67995,False,outside_frozen_training,,
UgwUsofA8AMebEnkUtB4AaABAg,Ыдысты да жудық баланы да емізіп отырып көрдім. Еркебұлан өмірде өзіңе сәттілік тілеймін! Алла өміріңнің берекесін берсін!,pos,mono,kk,-4hUqqm7pr0,17,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.681065,False,outside_frozen_training,,
Ugzm-OBFDlCTIsPzVzh4AaABAg,Рамазан балам барі өз қолында. Жазылып кет. Сау аман бол...,pos,mono,kk,9azIG326xMU,10,natural,human,reviewer_A,,,pos,0.374147,True,human_holdout,,
UgyU1gvIqPsINblP4wJ4AaABAg,"Майда шүйде сі үй болса , кейбір елде жыртық лашық та жоқ. Асып сөйлегендік емес пе деп ойлап қалдым. Ең болмаса бір мұқтаж отбасына сауапшылық жасап,майда шүйде бір үй әпере салса тамаша болар еді🤪🤣🤣🤣",neu,mono,kk,Va2EsJSjRoM,34,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.393663,True,frozen_training,,
Ugzda8XoSfmRIXiNaUd4AaABAg,"В инсту надо забить теперь, посмотреть кто это Дамеля))",neu,mono,ru,MdhnH5lwcFA,9,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.753758,False,outside_frozen_training,,
UgwygcikmImiIuG-POt4AaABAg,"Я наконец то пришла с работы, включила кондиционер и лежу в постели, отдыхаю в удобной пижаме😇",pos,mono,ru,kPv6Ic_6A9Y,16,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.703159,False,outside_frozen_training,,
UgxR2E8dr2-rUf53qvt4AaABAg,Анаңды қолыңа алғаның жақсы болған! Бақытты бол!,pos,mono,kk,njcMMv4wdLE,7,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.822897,False,frozen_training,,
UgwEwlPXYneDhGsitkp4AaABAg,ашин кудырта саладыгойше😂,neu,mono,kk,Ygk0glqHWTA,3,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.401651,True,outside_frozen_training,,
UgyN__KmTF4idpXi0FN4AaABAg,Айсултан ты был прав на 100%,neu,mono,ru,tiCpRMTarzk,5,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.6147,False,frozen_training,,
UgwDD2Jrisr5ZhA4K5l4AaABAg,"Қанат ты прав. Чебатков взял , и обесценил вас . Выставил нас , глупыми . Хотя сам не является этническим Казахом . Қанат сіздікі дұрыс, керек емес бұндай қалжын . 🇰🇿❤️🇰🇿❤️🇰🇿✊🏽",neg,med,ru,5_GnBoxWKjQ,24,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.75106,False,frozen_training,,
UgyUxynU1YR-EFRsp_R4AaABAg,Қыздың мамалары ойбай бұндай шанс келе бермейді тиіп ал деген шығар қайдағы жас. 20 жас норм деп тиіп ал тиіп деп😅😅😅,neu,mono,kk,3zzoM4e5qsk,20,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.40725,True,frozen_training,,
UgwykeQAs_lvI4JfiNp4AaABAg,Асалаумағалейкүм барлық актерларды жинап бір ұзақ сериал шығарсандар нұрдын үстіне нұр болар еді сәттілік,pos,mono,kk,cp5Cq8y6aUo,14,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.602989,False,outside_frozen_training,,
UgzkwLLHGm-pcchFZih4AaABAg,Жарайсындар жыгыттер токтамандар,neu,mono,kk,9fCCz8ugVqs,3,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.568923,True,outside_frozen_training,,
UgzlBK3NwH4376QsaNV4AaABAg,Егемендик алганнан кейн шет елден неше турли фасфуттар сусындар келди бул аутизм журек ауруы семиздик барлыгы тамактан болып жаткан сиякты жастарымыз калага кетти казир айеллер уйде тамак жасауды койып барады заказ бен алдыра кояды сондыктан ар адам жеген тамагына конил болу еерек деп билемин ал шекара бекитуден кеткен дуние,neg,low,kk,gn1H0kaYKX0,49,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.387281,True,frozen_training,,
Ugy4S5VBjQ1QxeVSsrp4AaABAg,Назарбаев первый президент много сделал для страны. Но наверно - прозрачность лучшии выход. А мужики все на сторону гуляют.,pos,mono,ru,xzeLdYzW9-s,18,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.428994,True,frozen_training,,
Ugw5SxiH5yqyE05eq7h4AaABAg,очень классная девушка. мне нравится она и ее юмор! но подругу спалила ))) гулька не переживай ))),pos,mono,ru,BsQXtMRD-uI,15,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.820192,False,frozen_training,,
UgyLnD8xt0oJsZHblAd4AaABAg,Әлібек осы видео арқылы .көрген адамның бәрін орысша жазыуға акелді. Биз тилді көтерейік. Қазақстанда,neu,mono,kk,xPu4YE8U5-c,14,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.556328,True,outside_frozen_training,,
UgxldH4Z-hwj-XDJEwV4AaABAg,Ведущий-тормоз. Абсолютно косноязычный. Нет у него харизмы.,neg,mono,ru,8fDPF2SKBxM,8,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.890388,False,frozen_training,,
UgzHKCH-2CcjdOuPZ114AaABAg,"Анау тақия киген табақбет, нағыз қотақбас екен - так и передайте ему, что так его оценили в КЗ.",neu,high,ru,TYDA3lpqLfg,17,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.430324,True,frozen_training,,
UgyzdjllH3T96dG7l5d4AaABAg,Замечательная семья! Семью наверно можно оценить по воспитанным детям Лайк ❤,pos,mono,ru,iufdIidhOi8,10,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.93842,False,frozen_training,,
UgyGqtmMKOwP-lDQy954AaABAg,Оооо парфюм Интим🩷🩷🩷 обалденный секс аромат🥰🥰🥰,pos,mono,ru,9pt1tWI1txM,6,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.865012,False,frozen_training,,
UgyX0PzHy-d7ZhJW5vN4AaABAg,"Крутая, сильная женщина, красавица. Молодец, имеет этих Бишембаевых.",pos,mono,ru,KgXwWQvYxGw,8,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.929977,False,frozen_training,,
UgxfcQf2rqsuvXBcB4l4AaABAg,Құрсын осы әртістрдің қиял ғажайып ертегілері жалықтырды,pos,mono,kk,LzlGnOkySdo,7,natural,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.585773,True,outside_frozen_training,,
UgwmfGgoO8KP4bHWYsN4AaABAg,Какой же приятный Человек Турсунбек!!!❤❤❤😂😂😂👏👏👏👍❤️🌹,pos,mono,ru,B-8dY4bLU8A,5,natural,human,reviewer_A,,,pos,0.935629,False,human_holdout,,
UgxXwlbIGxZb3V_2zUd4AaABAg,"Лапынька ты прелесть, а твой муж ещё более. Ты супер, благодаря своему суперблаговерному. Желаю теье и твоему благоверному всего самого, самого... Успехов...",pos,mono,ru,az4HMAEV2fs,22,natural,human,reviewer_A,,,pos,0.908742,False,human_holdout,,
UgwcIPz8amSpfiJPOYN4AaABAg,Влюбленный волк уже не хищник деген осы ма Гала 😂😂😂,neu,high,ru,93GKnLcvqeE,9,enriched,human,reviewer_A,,,neu,0.447537,True,human_holdout,,
UgyQKb18NGJ9y66m_Ol4AaABAg,"Ресей казакты турли жолмен болип, Бир Бирине карсы койып келеди, бурын онтустик, шыгыс, солтустик, батыс, оралман Тб деп болип келди, ру жузге болип келеди. Енди казакстанда 3500 адаскан дин, секта бар занды. 90 % казактар. Адаскан дин и сектаны ресей ФСБ баскарып отыр, и турли ресей, адаскан дин, секта идиялогия, пропаганда журип жатыр, Нур бок билик соларды неге устамайды? Неге блогер, журналистер осы жайында зерттеп осы жайында сухбат жасамайды",neu,med,kk,k1yAokNZFtk,66,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.401673,True,outside_frozen_training,,
Ugz2YipeJtsTxRNOagh4AaABAg,105 тің Актрёларын шақырындаршы қызық премия ға🙏🙏,pos,low,kk,HgnaaWHD_nk,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.464097,True,outside_frozen_training,,
UgwFvprRKjJ--ySc7_d4AaABAg,"Тауекел красавчик, всегда восхищался им, не замечен ни в одном скандале, порядочный ❤",pos,mono,ru,3Twb3mKi0k8,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.867221,False,outside_frozen_training,,
Ugzl02qZakk62NnMvVN4AaABAg,"какой ужас!!! столько мата, неприятная девка",neg,mono,ru,BsQXtMRD-uI,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.953686,False,frozen_training,,
UgzBtxG_QT5TnI0RfTd4AaABAg,Улболсын вообще красавица ен адемисии😍💔пряммм сияет,pos,high,kk,JKvxig4cZjw,7,enriched,human,reviewer_A,,,pos,0.774616,False,human_holdout,,
UgwPFWf6kMV7y3HbkUV4AaABAg,ДЕНЫ ДУРС АКЕ БОЛСА ОСЫ ТОЙДЫН ЖАРТСЫН КОТЕРЕТЫН РЕТЫ🎉❤ КАЛАЙ ШАКЫРАДЫ МАЛГУНДЫ(((,neg,med,ru,qJu2aMg3eqE,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.396085,True,frozen_training,,
UgzYMxSW2cQkNSKX-iB4AaABAg,"“Н” мен “Ң” ажырата алмау тәрбиеден емес сияқты ғой. Тем более орысша емес, үйде қазақша сөйлеген бала мүкістікке душар болмау керек еді. Қызық екен 🤔",neu,low,kk,3Twb3mKi0k8,24,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.431151,True,outside_frozen_training,,
UgyNdxPM-VZo8d_b1FZ4AaABAg,"Сколько у нас таких девочек, которые погибли 😢",neg,mono,ru,zUa-Vh-75Hs,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.863262,False,frozen_training,,
UgxbySathMHeiErga1x4AaABAg,"Еркебулан настоящий Самурай по психологии, так как заточен на своем пути. Но у каждого свой путь, и ничей путь не может быть путем другого. Желаем ему Очаг Ұмай❤ приобрести и Философский камень Счастья! 666 алды ашық алтыны көп болсын 888 шексіз махаббат өміріне 999 тоғыз ай тоғыз күн толғатып топ-томпақ ұл сыйлайтын жары табылсын! Ізгі ниетпен, Жарқын Болашақ",neu,high,ru,xPu4YE8U5-c,56,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.520664,True,outside_frozen_training,,
UgxAQXLdP4sPxJqkiGF4AaABAg,"МЫНАУ КІМ ӘР АДАМДЫ ОТЫРЫП АЛЫП ӨСЕКТЕЙТІН,",neu,mono,kk,GXpR0akqJBQ,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.425027,True,frozen_training,,
UgwWsuTspYvkfK-WfeN4AaABAg,Эта наша земля раньше. Сары тау - Саратов.Орынбор- Оренбург .,neu,med,ru,Di2iXcQvTME,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.818511,False,frozen_training,,
UgzYrL4uMFy2fvCPBSp4AaABAg,Про кино прямо согласна. Вообще нечего смотреть в кинотеатрах. Будто сговорились все снимать всякое г...но. Раньше такой праздник был поход в кино. Сейчас и эту радость отобрали,neg,low,ru,Xd8zyaVfp0Y,28,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.508061,True,frozen_training,,
UgxSDYHTlQrQCKpLN8l4AaABAg,"Ақберендей азамат елімізде көп болсын,ішкі дүниесі өте керемет адам,тыңдай бергің келеді",pos,mono,kk,889fr3XwCTQ,13,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.743235,False,outside_frozen_training,,
UgyGG2a7zIoYUuifnUZ4AaABAg,Тірі аңызғой Шымкент қаласынан көше атауын беру керек тірі аңызды тіршілігінде бағалау керек,neu,mono,kk,EhBTTNjO3Kc,13,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.691779,False,outside_frozen_training,,
Ugxbxf6whAu9eAKot1h4AaABAg,"2:45 Атақты жүргізуші, жастыңда, үлкеннің де көңілінен шығып жүрген Марат Оралғазин қызық таймсқа келген қонақтың әзілін көтералмай оны соққыға жықты деген жаңалықтарда неге жоқ",neu,mono,kk,bSSxPQEuSz0,23,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.419183,True,frozen_training,,
UgwgpcV3wiKY5l8Yjzt4AaABAg,билiкте отырган адамдар дал сиздей тусiнiгi болса гой щiркiн Казакстан коркейiп керемет болар едi Ангимени уйып тындадым керемет,neg,med,kk,889fr3XwCTQ,18,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.387523,True,outside_frozen_training,,
Ugw-mLzTt3pe81JW6Kd4AaABAg,Интересно какие реформы действительно полезные?Нужна была в первую очередь реформа всего мвд её не было и нет .Я вот не одной реформы действительно полезной не могу назвать сказать. А вы?,neg,low,ru,ASlXtubDKOU,31,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.449978,True,frozen_training,,
Ugzv1QeIGf40hYXQ6f14AaABAg,"Шынымды айтайын, Динара ханымды қазақты құрметтемейтін, тіл білмейтін, тәлпіш хатун деп ойлайтынмын ( кешірім сұраймын), сөйтсееем бұл ханым нағыз жүрегі қазақ деп соққан, тілі ғана орысшаланып кеткен ұлт жанашыры екен. Риза болдым, не деген талғам! Керемет! Әр қазаққа осындай үй жұғысты болсын!!!",pos,mono,kk,sTD-hZBRqt4,41,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.365886,True,outside_frozen_training,,
UgzI-qTDWr9lTcpfduJ4AaABAg,Как раз ыш пысып не корем деп отканда Адэмы шыктыго мынау Маке отдуши сыздерге ❤🔥,neu,high,ru,uMjQdiHwm74,14,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.390618,True,frozen_training,,
UgwUSxfZqHf6ir9v9bx4AaABAg,"Аман болшы, братишка! Ты лучший",pos,med,ru,BB6kwOzoVXo,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.903023,False,frozen_training,,
UgygMaJYRRjB8ERoGHJ4AaABAg,жақсы таңдау жж асапсың жігітім Алла қостысы шатыстырмасын. шукир.,pos,mono,kk,XxUKf7hcMy4,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.486038,True,frozen_training,,
Ugw60t2YywRYUOH-qyJ4AaABAg,Керемет Макеменен Ерекемен оте Кызык Таймс болдыго Еркеш Канай онерлерин орге орлесин 🎉🎉🎉,neu,low,kk,bSSxPQEuSz0,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.473493,True,frozen_training,,
UgxqzKzC3EW9lzRTb3R4AaABAg,"Что в Казахстане опять игра в поддавки. қазақтар анекдот қылдыңдврғой үкуметті. Онда Шарлопаевты коя салу керек еді, немесе Илон МАСКтын досын Жұмангаринді",neu,high,kk,qVYRfIiCX7A,22,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.452078,True,frozen_training,,
UgyQDDsK_HaydBsKCn14AaABAg,"Зачем пригласили эксперта, которая якобы говорит на казахском?! Ее слушать невозможно ((( ни на казахском, ни на русском говорить не может, откуда такие эксперты берутся?!",neg,mono,ru,1EO8eGv-ugw,24,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.888935,False,frozen_training,,
UgyOQOMPk2ZupC8NxAJ4AaABAg,Более образованное население - более атеистическое.,neu,mono,ru,q9DPrptVi7s,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.596493,True,frozen_training,,
Ugxtw51XAFoa8hqwFap4AaABAg,Не деген керемет Жан ❤Ниеті кабыл болсын 🎉Аллам екі дүниенін бакытын сыйласын❤,pos,mono,kk,x3ibT8DJzBA,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.820065,False,frozen_training,,
UgzXpaR4xrnewd_84mx4AaABAg,"Если Токаев, народный президент и болеет за народ и Казахстан, то он должен вернуть казахскому народу десятилетиями награбленное назарбаевской семьёй, его окружением, акимами и.т.д. А если не сделает, значить, это доказательство того что он сам повязан.../ Прикрывает коррупционную Вакханалию воров-чиновников, или это его бессилие как президента, перед коррупционной пирамидой, выстроенной коррупционером Века Назарбаевым",neg,low,ru,i6oDkkHm0HI,56,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.789266,False,outside_frozen_training,,
UgwcG3Fe7p0slRHCXzh4AaABAg,Тунги 2.30 да дерски кетеди екен😅,neu,high,ru,OQYZFM8F5_4,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.500728,True,outside_frozen_training,,
UgyHc-7Ffj220_Rvzmt4AaABAg,"Азиз мырза,мекен сиздин кызматка муктаж мезгил.",neu,med,ru,H7ovg9Ojgig,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.622944,False,frozen_training,,
UgxdIPIvTAh9whRzzY14AaABAg,Мухит Сапарбай да салмак тастады гой😢Сизде али салмакты тастайсыз🎉,neu,med,kk,9azIG326xMU,10,enriched,human,reviewer_A,,,neg,0.397983,True,human_holdout,,
UgzsjOZTd5MWSi1IWFN4AaABAg,КЫРТКАН ЭКПЕРТТЕР ЕКЕН . ишки котерлис пен болашакта болар жау шапа жагдайды салыстргандар. жау шапса халык котерлед отанды коргауга. елди согыста дурыс уиымдастратын жане кару жаракты уакытлы жеткзетн колбасшылар болса болдго. не украина халкы немесе улы отан согысы не баска согыстарда ауыздарына кылыш устап туыппед бреу. аскер жанехалык карулы болу ушиндурыс угит жургзу керек отанга елге деген. жанеокмет дурыс занжолмен журу керек. арине шрген окмет болса кай жау болсын басып алад.,neg,low,kk,0LLTVBsC56M,70,enriched,human,reviewer_A,,,neg,0.414718,True,human_holdout,,
UgwFpTBjUHj1n51vHNd4AaABAg,"Дархан,келесi де корейский гангстер сиякты стильмен келiңiзшi😅",neu,med,kk,91FWcOzit7o,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.441892,True,frozen_training,,
Ugwe_YD54pxJqyvmFAh4AaABAg,"Ержан так поддерживает гостей, молодец!",pos,mono,ru,NFfOIt9slRY,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.931526,False,frozen_training,,
UgwBdIIz8Ci8YRd9P814AaABAg,Бастырып калу ---Ол рас лично у меня было,neu,high,ru,2wWPO3hyJjU,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.652058,False,frozen_training,,
UgxwftU7skLb3MzkVi14AaABAg,ВАУ видно что любят и ценять друг друга. Дай Аллах всем детям расти в любви и заботе Қалың қазағыма жұғысты болсын!,pos,med,ru,R8oVrPHmDMg,21,enriched,human,reviewer_A,,,pos,0.776693,False,human_holdout,,
UgxD9B5bZlsrJm-YRXx4AaABAg,Шынгыс Бир болайыкта Бир кызга креслоны лактыра жаздаганы али есимде уйде тераннын Ози шыгар тек айели жасырып шыдап журген сиякты,neu,med,kk,yEVF-sMq9g0,20,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.408195,True,outside_frozen_training,,
UgzVu3bWQ9945wgyQVp4AaABAg,80 мен жетем деп таксии деп отырып 120 мен жетип калганго,neu,low,kk,LvypS01UNs8,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.559076,True,frozen_training,,
Ugz9laDezNPjyYG_wyB4AaABAg,Как раз бугын уйыктамайм деп отр едым 😂,neu,med,kk,lF8WjnpGM14,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.367894,True,outside_frozen_training,,
Ugx3OW_vSak1dmO4TUh4AaABAg,Все самое прекрасное создано нарциссами 😂сильно 😂,pos,mono,ru,KgXwWQvYxGw,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.879852,False,frozen_training,,
UgzRG0Kz8diAPbUngcp4AaABAg,Жека.озим.каракалпакстанда.турамин.биз.жакта.гаип.ата.шиблии.ашак.бабамиз.бар..ярим.каба.дииди гаиип.атамизди.шиблии атамиздин жаткан.жери.жарик.топираги.торка.болсин,skip,med,ru,YIZvaIFLZJo,25,enriched,human,reviewer_A,,,neu,0.421126,True,excluded,human_skip,
UgxYXwGmlviTm4XrjkB4AaABAg,Сози анык емес кой.Еркин тындай алмай.,neg,mono,kk,YIZvaIFLZJo,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.652219,False,outside_frozen_training,,
Ugxbr3frm5Udhyc4t-h4AaABAg,"А прикиньте, такая поварешкой по башке заехала 😂",neg,mono,ru,b-EzQ5fT4hM,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.378012,True,frozen_training,,
UgyCSdUfjcHfQGjCj5h4AaABAg,"ГАЛА ПОСТОЯННО КОТЕНИ СТУЛЬЧИКА СИМАЙ ОТЫРАДЫ😅 ЖЫБЫРЛАЙ БЕРЕДИ, ОТЫРАЛМАЙ, СИМАЙ.",neu,med,kk,CbNVw0gBoeM,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.379633,True,frozen_training,,
UgxV52nlcBXKPlr0uYd4AaABAg,"Позор, позор его родителям которые воспитали такого чудовища😢😢😢",neg,mono,ru,NUBQCjm3Oxc,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.948084,False,outside_frozen_training,,
UgyXOzrIUY7EQMKjUkh4AaABAg,Черный двордагы мен мансурдыкын оширип тастадыма?,neu,mono,ru,sbXYf7LnI7U,6,enriched,human,reviewer_A,,,neu,0.49278,True,human_holdout,,
UgzMkbd-ku1k2l_8MWd4AaABAg,Мынау Мейрамбек Бесбаевтын баласы гой копия тури,neu,low,kk,3zzoM4e5qsk,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.553654,True,frozen_training,,
Ugx1VWAET3FUNSsifhZ4AaABAg,"Заметили у нас в стране мамам все надо что то случается с детьми мамы добиваются правды а папашам ничего не надо , дочерей сыновей вытаскивают если сына в армию убили мать кричит , почему у нас мужской пол такой ? Правоохранительных органах мужчины безработные к женскому полу , они готовы защищать мужчину убийцу потому что он мужчина. Эту историю надо осветить Погребняк",neg,low,ru,AJzBPa1nK0A,58,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.709517,False,frozen_training,,
UgyzqMB6G8QuUibM4_J4AaABAg,"Халк ушын бырыншы очеред шетке зансыз шыккан миллиардтаган акшаны кайтаруга ат салса коп болар еды . Назарбаев тын кульличностын туп тамырымен курдымга жыберсе накт жумыс болар еды. Олардын семейкасын кустырып тийиныне дейын казнага кайтарса деймын оларга кылмыстык ыс козгаб соттап катан узак мерзымге камау ,зансыз икемдеген жылжымау мулктерды таркылеу кажет тек кана Абиш шалдан калган мулкты калдыру кажет дамыган елде мынг рет катырып койган болсада кылмыс истесе катан жазаланады🇰🇿🌿🌱🌿🌱🌿🌱🌿🌖🌗",neu,low,kk,qVYRfIiCX7A,68,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.381119,True,frozen_training,,
Ugy5cpFC-nqxSqbrzv14AaABAg,"Азбаныз , сизге осылай жарасады Вы личность ❤",pos,med,kk,Va2EsJSjRoM,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.7941,False,frozen_training,,
Ugx1wmAKXrXK_jtwE4N4AaABAg,<USER> 9 месяцев назад Жылтыр сөз пәтуасыз әңгіме 80 Отве,neu,med,,z_qrzejWz8k,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.882763,False,excluded,existing_corpus_scope_exclusion,
UgysH5hI3doOpasTiql4AaABAg,Мая ханым бір дұрыс падкаст түсіршеңізші.нені насихаттап отырсыңдар.,neg,low,kk,MaH33Iduxv8,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.528687,True,frozen_training,,
Ugzng-gpgbv6eBz0bLR4AaABAg,Зпр диагнозы бар балага дем салдырса болама,neg,med,kk,5wDnYZaEvIQ,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.640466,False,frozen_training,,
UgyFH-vVqPzkrp8UF5N4AaABAg,"Аллаға жакындаңызшы, сол кезде сіз өзіңізді табасыз",neu,mono,kk,9azIG326xMU,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.626719,False,outside_frozen_training,,
Ugy7tsZLO_AT9gSaQkZ4AaABAg,Приговор қырғыз елінікі деп ойласам,neg,low,kk,WjIMIRApBLY,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.466259,True,frozen_training,,
Ugyhg7KhUNOBTybszDx4AaABAg,"Адлет керемет даусы кандай, соз саптауы оте жогары, кызда кушти майысып адеми",pos,low,kk,3zzoM4e5qsk,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.387658,True,frozen_training,,
UgyiUWY4R0asK3kjjul4AaABAg,Жургизуши казак тилинде сойле ей оз тилин нен уяласынба😮,neu,med,kk,R8oVrPHmDMg,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.40395,True,outside_frozen_training,,
UgyUJoCnty-RodwaZ-d4AaABAg,"Иә керемет әңгімелер , мен 3 сағат болды тыңдап отырғаныма , тыңдай бергің келеді , таза тіл , қандай білімді адам , қазағыма осындай білімді қыздарымыз көп болса екен",pos,mono,kk,06GiIJVk3Gs,23,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.679326,False,frozen_training,,
Ugwzn8zho1SY0Z6ISD14AaABAg,Бағжан краш коз карасы ваше оттай болды,neg,med,kk,Ygk0glqHWTA,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.379291,True,outside_frozen_training,,
UgxZrpcFJ6KDH4o9cnF4AaABAg,"Еркебұлан аға мен Данияр ағаның комбосын күттім ғой Мен) В целом вообще супер выпуск болды! Шашылып қалдым… Әлі жиналмадым… Вырезкасыз шығара беріңіздерші осылай, это и нравится в вас❤️",pos,med,kk,CbNVw0gBoeM,28,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.811498,False,frozen_training,,
Ugz4XgDkena_XCJ_yTN4AaABAg,"Кечаги кун тарих,бугун яшаяпмиз,эртага худо Пошшо.Бу кунлар хам утиб кетади.🤲🤲🤲",neu,med,ru,ASlXtubDKOU,13,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.3963,True,frozen_training,,
UgzsbadJ5F2k18Bl_th4AaABAg,Неме бәле тупойский нәрселер айтып отыр Фади и Лаура ма сол екеуінен басқасы,neg,low,kk,B9FV_r7LZKQ,13,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.468927,True,frozen_training,,
UgymR2CqWPoi-SZo8fN4AaABAg,Қайын атаңа горила әкеле салмадың ба? Өтті😂😂😂,neu,low,kk,wl2h15adbwc,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.402309,True,outside_frozen_training,,
Ugxu8bRgCDbBSLFVyTp4AaABAg,"Жай күліп дым пайдасы жоқ әнгіме айтып қуатын шығар деп едім))) удивили, приятно удивили, хорошие мысли, инсайты и идеи",pos,med,kk,WlD1k76N_bU,19,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.722621,False,frozen_training,,
UgyuRV9-n9HeOwcu4u94AaABAg,Лящат оте дурыс прям в точку намаз букыл проблеманы шешкены Мен де де Сол ушын мешытте арабша уйренып оригиналмен жумыс жасандар Сами не щаметите как вы изменитесь,neu,high,kk,H7WYMAHIOTE,27,enriched,human,reviewer_A,,,neu,0.411823,True,human_holdout,,
Ugydo1wKjNlNamzQRmN4AaABAg,"Аекаға қай кездеде прям қызыға қарайтынмын. И по сей день солай. Мен даже аяғым ауыр болып, врач болсамда макияж саласына осы Аеканың салонына барып оқып, осы салаға келдім. Менің мақсатым өмірлік: ешқашан тоқтамау. Артқа қарамау, арттағы әңгімелерге мән бермеу. Тек болашаққа ұмтылу! Болашақтан көп үміт күту.",neg,low,kk,_qj0KYXzoNo,46,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.3672,True,outside_frozen_training,,
UgxRya-pa8PXB-m3ZXF4AaABAg,Кураннын бары сикыр дуа коз бояушылык все,neg,med,kk,YIZvaIFLZJo,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.400626,True,outside_frozen_training,,
UgwoC5FRusZ46OHfQDh4AaABAg,3 клоун артык сол жактан екі штук он жактан бір штук ми ашып кетті,neu,med,kk,zWmR7JHdZUU,13,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.51711,True,outside_frozen_training,,
UgyOn_2h3AkQAXQn0P94AaABAg,"Уау братка бұл замандас прям ерекше өтті, больше семейности, больше открытости про болезни, ондайға өте улкен күш керек сиякты ондайды финальный эфирге салу. Буду рекомендовать этот выпуск своим. Рахмет!",pos,med,kk,8_KaCscwLnk,29,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.606414,False,frozen_training,,
UgyPwWKgjqfZrCpoebR4AaABAg,Какои Испаниы все китаи делает😊,pos,med,ru,RlApaMZ08co,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.551417,True,frozen_training,,
Ugw5ItInWICWwiOV1eF4AaABAg,"У Путина нет официальной жены сейчас и он официально публично озвучил свой развод с первой женой. А насчет Кабаевой, если это есть, то скрыто из вопросов безопасности, а не с точки зрения морали и нравственности! Старшие дочери Путина прекрасно образованы и воспитаны",neu,mono,ru,xzeLdYzW9-s,42,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.563929,True,frozen_training,,
Ugwtic2nIj9vAwbdCVl4AaABAg,"Как ето высадили с корбля и смотрели как они тонут , а че сразу обратно не забралы ?",neg,mono,ru,uqcYSvEK0gY,16,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.754413,False,frozen_training,,
UgxfWqcnxMwcGcO8uSt4AaABAg,Келесиде кулсендер микрофонды алып тастап кулиндерш,neu,mono,kk,LMzpJ6T0DL8,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.586019,True,outside_frozen_training,,
UgxMF4NMLz_hSSTLzc14AaABAg,"Толык корип шыктым Акнур карындасым. Курес шындыкка жетуине тилектеспин. Ендиги жерде,балдарын аман,жолын ашык болсын.",pos,low,kk,RLuI2xYJOJ4,16,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.430184,True,outside_frozen_training,,
UgwVOpD9AtRz94FDvx54AaABAg,"Марат Оралғазинның ойы саптауынан, оны керемет кәсіби мадени түрде жеткізуне қарап тамсандым ( короче я в аухе с него😂) я его фанат сегодняшнего дня",pos,high,ru,5_GnBoxWKjQ,23,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.766696,False,frozen_training,,
Ugx_CznVZY2Jnm9BCmV4AaABAg,"Позовите пожалуйста Аскара еще раз , очень интересно и приятно его слушать 🙂",pos,mono,ru,VD8ZePMUn-M,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.853213,False,outside_frozen_training,,
UgxdxZus-4MtvxNwmgB4AaABAg,Мналардын араснда Канат Алжаппаров болганда воще фарш болатн ед,neg,med,kk,CbNVw0gBoeM,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.482831,True,frozen_training,,
UgzU0Lhn-fRcGtxoVr94AaABAg,Өте керемет маған қатты ұнады.Көтеріле беріңіздер биіктерден көре берейік.Күлкі сыйлап жүргендеріңізге көп рахмет.Қызық times самый лучший❤️,pos,low,kk,SS0wsidBXCg,19,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.836225,False,outside_frozen_training,,
Ugw3N0jBgmu3o7dKCwx4AaABAg,Мега алигарх дегенде неге өшірген,neg,med,kk,gn1H0kaYKX0,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.542153,True,frozen_training,,
UgyMiItAWr3YihWZjOd4AaABAg,"Аспанов хорош, озин сахнада жаксы устайды, азилдери отти маган👏👏",pos,low,ru,9fCCz8ugVqs,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.614801,False,outside_frozen_training,,
UgzdKdVu80HViPDMOrh4AaABAg,классный выпуск только бесит одно режит уши это ну а ыыы эээ ыммм ыыы эээ 😮,neg,med,ru,q9DPrptVi7s,15,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.641002,False,frozen_training,,
UgwaUJIXyEAsNuy2LPl4AaABAg,"Марқұм апам есіме түсіп, көзіме еріксіз жас келді. Бізде ата-әженің тәрбиесін көрген заманнанбыз... Всех благ хозяйну квартиры и его супруге, несмотря ни на что оставайтесь такими какие вы есть🙌",pos,high,kk,urAwRRfvCi0,30,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.604226,False,frozen_training,,
Ugxf2LneKtPZTzGmAbZ4AaABAg,Кара коз балапандар иманды болсын 😢 оте окiнiштi😢😢😢,neg,med,ru,_f_JBYcG3SY,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.695515,False,outside_frozen_training,,
UgxUjtzGlR1qcC08C6B4AaABAg,❤😂🎉 ЫРААЗЫМЫН АССАЛАМ У АЛЕЙКУМ АЛЛАХГА МИН ШУГУР АЛЛАХ ЫРААЗЫ БОЛСУН БААРДЫК ЖАКШЫЛЫКТАРДЫ КААЛАЙМ,neu,low,kk,ofOExoa06_Y,13,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.463478,True,outside_frozen_training,,
Ugz3XED3V9FJfd8mCLx4AaABAg,"Делякурдың приколдары вообще өтпейі, не в тему🤦🏻‍♀️",neg,high,kk,f7v0hwkt-e0,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.926647,False,frozen_training,,
Ugyp9SnojoAkAaU8A5Z4AaABAg,"50 оттенков:короче,короче-типа,типа🙂",pos,high,ru,3Twb3mKi0k8,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.718972,False,outside_frozen_training,,
UgzIgtj1whfdmDlbsr54AaABAg,Уууу... горячие казахские б..ди😂😂😂,pos,med,ru,gtpfN-xejtE,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.455579,True,frozen_training,,
UgwC9LBsHnFAjQpV17V4AaABAg,"Керемет үй, бақытты отбасы, кішкентай ханшайымдардың бөлмесі өте қатты ұнады❤❤❤💯💯💯🧿🧿🧿👍👍👍, Байыса қазақ байысында❤🙏🧿💯👍🌸💋",pos,mono,kk,kuo9BY2AF3g,13,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.874646,False,frozen_training,,
UgxWGwunKFj0Oxmivjh4AaABAg,бізде болған Ақан сері колледж біздің общага 4этаж да 5этажда художник зал болган Тунде уыйктап жатканда 5этажда столдын козгалы естимди кыздар га айттым ешким сенбейди келесин бир кыз айтты шын екен деп жылап келди,neu,med,kk,TdwUfSnjbn4,34,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.427568,True,outside_frozen_training,,
UgxFIqptfGFZieBwxDx4AaABAg,"Чёрный юмор, думаю не уважение к Мулле",neg,mono,ru,sbXYf7LnI7U,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.833029,False,outside_frozen_training,,
UgxMBzBbEe-ZTC16tZp4AaABAg,Казахстандык казахстандыкка жаны ашып турсын !!!❤,pos,med,ru,KUMQdU6zpAQ,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.651769,False,outside_frozen_training,,
UgxW1ggr-LQam5K55bB4AaABAg,Қаям да күлкілі емес. Асу красава,pos,mono,kk,04cSPQ9lS-A,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.73551,False,frozen_training,,
UgzITG0Xj0q5hV-4fYl4AaABAg,ЖАН АҚМАДИЕВ АИНАЛАЙЫН ҚАЛЫҚТЫҢ АДАМЫ ЕЛІМ ДЕП ШЫРЫЛДАП ЖҮРГЕН АЗАМАТ АМАН БОЛШЫ БӘЛЕ ЖАЛАДАН САҚТАСЫН 🎉🎉🎉,neu,mono,kk,njcMMv4wdLE,15,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.489215,True,frozen_training,,
Ugw33DCYsm-x-CZQ4eJ4AaABAg,"Ойын тіке әрі ұялмай айту орыс болуда немесе орысша оқығанда емес. Мен таза қазақпын. Орыс мектебін оқымақ түгілі аттап басқан емеспін. Бірақ ойымды тіке ұялмай айта аламын. Әсіресе осындай үлкен мәселе қозғалғанда ұят мен үшін кейінгі орынға қалады (әрине этикетті сақтай отырып) Бұл тәрбие мен қанға байланысты. Сондай ақ өз өзіңмен сөйлесіп әр майда болсын, ірі болсын кез-келген мәселелерді талқылаудың жетіспеушілігі.",neu,mono,kk,0gvUhWSjcg0,62,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.567072,True,frozen_training,,
UgzoP7kgqYV7vos1u8l4AaABAg,Это эпидемия. Нашу молодежь уничтожают. Нужны законы как в Тайланде.,neg,low,ru,EPuHmFo_ip4,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.901852,False,outside_frozen_training,,
Ugyyvhntb6h9bY6Cq8l4AaABAg,Бастырылу деген адамның организімі қатты истощения болғаннан болады,neg,low,kk,2wWPO3hyJjU,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.774668,False,frozen_training,,
Ugwj07wkB68QTVlii9l4AaABAg,Гурам Амаряннын концертндегы залга уксайды екен,neu,mono,kk,y5X8BQ5Jw7c,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.444805,True,frozen_training,,
Ugyt1v3llNEuQL1Gbeh4AaABAg,Казахи очень сильный и мудрый народ. Из России с любовью. Айна Мусина самородок. Умничка.,pos,mono,ru,SDw56YBq7kI,14,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.906641,False,frozen_training,,
UgxbH_vw4_0ag-2nh354AaABAg,Шукир Аллама денсаулыгым барына шукир Шукир Аллам шукир Аллама😭😭😭,neu,mono,ru,h63Ah2haLbg,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.389604,True,frozen_training,,
UgyTfpgaajVAUvUWnU54AaABAg,"слишком много юмора и шуток, насмехание касание нашей религии, сменить бы на серьёзного ведущего и все остальные лишние",neg,mono,ru,cmJWdsSY27M,18,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.793659,False,frozen_training,,
Ugx-zrfkL9Fh_BkokPJ4AaABAg,"Бул кылыктылык емес, бул шошандау , бул жасандылык!!!",neg,high,kk,heBbNw2ZO0w,7,enriched,human,reviewer_A,,,neg,0.72937,False,human_holdout,,
UgxnwTQ5WH-GMttcq3l4AaABAg,Кыранга адеми тиісті. Керемет әзілдер,pos,mono,kk,9fCCz8ugVqs,5,enriched,human,reviewer_A,,,neu,0.593264,True,human_holdout,,
UgyNMFx-uc57X4ZJtpV4AaABAg,"Мадина вообще интервью прошел на одном дыхании , вместе с Вами смеялась 😂 Вы очень классная девушка 🤍 Продвигайтесь и растите ещё больше , полный газ 🔥",pos,low,ru,8fDPF2SKBxM,22,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.889429,False,frozen_training,,
UgzueYhyvl2PfuaI4GV4AaABAg,"Какой-то УЖАС. Вот так наше общество и ломается. Вот тебе и жамагат! какие-то не верные пути показывают и принуждают наших мужчин. Забивают голову этими не понятными правилами типа это Мусульманство. И ни кто не может это остановить. А сколько семей страдают от таких Мужей, которые начали ходить в эти Жамагаты??? И покрывают своих жен и детей. Куда мы катимся?",neg,low,ru,4L47drxDTsI,61,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.897103,False,frozen_training,,
UgyTqCVksTJornGtJgp4AaABAg,"Планка бұдан жоғары еді , до этого выпусктар больше күлкілі болды",neu,med,kk,LTQP6bpRx-o,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.439433,True,outside_frozen_training,,
UgwK_pisJJnrEArCp_R4AaABAg,"Елдос Сметов был,,а не Сәкен",neu,high,kk,5_GnBoxWKjQ,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.669995,False,frozen_training,,
Ugwm0xxwjvO7I3w1lsV4AaABAg,"Біздің ханымыз Роза ханым нағып қазақша сөйлемеді,или она считаеть за падло!😢",neg,high,kk,HgnaaWHD_nk,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.835702,False,outside_frozen_training,,
UgynPGssyQErxrkO9_d4AaABAg,Ассалаумағалейкум халқым мен бұл кісіні осы уақытқа дейін 1 рет тыңдамаппын алдында 1 подкастын тыңдап содан бері тыңдап жүрмін Санжар ағаның сөздерін Аллаһ Тағала екі дүние бақытын нәсіп етсін от басына амандық тілеймін. Аллаһ Тағала баршамызды осындай білім алып көкірегіміз ояу қоғамға пайдасы тиетін адамнан етсін,neu,low,kk,nX-DG0GGjGU,44,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.434636,True,frozen_training,,
UgxIvi8Feo5ZGe3IwpR4AaABAg,"Теперь я поняла почему он эту дену не трогал, просто из-за ее родителей.",neg,mono,ru,KgXwWQvYxGw,14,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.651775,False,frozen_training,,
UgzTRioHLBWSog6V-zl4AaABAg,Какой мудрый человек так приятно смотреть чем на сатжан,pos,low,ru,KgXwWQvYxGw,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.913189,False,frozen_training,,
UgzvjNDD-IMi4bw19xh4AaABAg,"Жургизуши журналист откир жумыстарынызга Саттилик кушти асерли сухбат ,",neu,low,kk,njcMMv4wdLE,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.461068,True,frozen_training,,
UgyxHCSMYvE5ZLQOhtF4AaABAg,ГЕНИЙДІҢ СӨЗІҢЕҢ АРТЫҚ ҚЫМ АЙТАЛАТ. НУРСУЛТАН АБИШЕВИЧ СІЗГЕ АЙТҚАН СӨЗДЕР НАМЫСІҢЫЗҒА ТИЕМА. АТЕГЕНАЙ ОСЫ АЙТҚАҢЫҢ ЕСТІМІСЫЗҒОЙ.,neu,low,kk,DF2wRecVKc8,16,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.47457,True,frozen_training,,
UgzuzcPm1ch8f3KTfa54AaABAg,"Оте адеми,кызыкты подкаст болды.",neg,med,ru,06GiIJVk3Gs,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.362589,True,frozen_training,,
UgxSGrrjnAlWlRpMhHJ4AaABAg,Не дом а музей ашшш,neu,med,ru,qf-EDQr5W0w,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.556045,True,outside_frozen_training,,
UgzzNrksFEISsv1if2B4AaABAg,өзі екенго виноват екінші әйел темасын қозғаған. енді не жылап отыр.,neg,low,kk,Kp02J2lblkI,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.816603,False,outside_frozen_training,,
UgzYayN1lELjkG0a67B4AaABAg,"Сол жақтағы Квнщик атын ұмытып тұрм, мәәә жарады ше, өліп күлдім🤣🤣🤣",neg,mono,kk,93GKnLcvqeE,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.529083,True,outside_frozen_training,,
UgzkMUx-Q3AsIRV-rrF4AaABAg,Имене Сенди блатной кормедим кив,neg,med,kk,PpgbM5bGg9o,5,enriched,human,reviewer_A,,,neg,0.469172,True,human_holdout,,
UgyvQ86Xtr0_1BTgobB4AaABAg,Браттар азилдер отпей жатыр. Тишон на волне в ударе))),neu,high,ru,Htmm1iD3yM4,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.45402,True,outside_frozen_training,,
UgxBHsJD4MDTwgfaRV14AaABAg,Кантар көрсетті армия кандай екенин армия кашып бурыш бурышка тыгылды калыктын артына кирди пана сурап Казактын армиясын 2сагатта басып алды согыс басталса,neg,med,kk,0LLTVBsC56M,22,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.407859,True,outside_frozen_training,,
UgyPREj4qmQnfMz_cm14AaABAg,Бляяя орынсыз приколдар тыга береди сыртынан ерси,neg,low,kk,LMzpJ6T0DL8,7,enriched,human,reviewer_A,,,neg,0.79723,False,human_holdout,,
Ugyt2Sy5kyq5hxZqfTV4AaABAg,После операция қатты болады осындай порталдар,neu,med,kk,d_a4gOV4BLw,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.744269,False,frozen_training,,
UgwkCq7jiL3JjGio-oR4AaABAg,Бұрыңғы видеоға сала алмайды әкімшілік кодекс бойынша 2 ай мерзім ішінде ғана қаралады,neu,low,kk,A7WgPYkO_do,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.831902,False,frozen_training,,
UgwT8yqXexuY6bvZVg54AaABAg,жазушылар одгында ауызбиршилик жок екен гой,neg,low,kk,DF2wRecVKc8,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.511629,True,frozen_training,,
UgxxLFIUzK6Pw_50qIt4AaABAg,"Мааа страшно айтады екен Айжулдыз, мимикалары страшный екен, аж за экраном коркып отырмын",neg,high,kk,wwhzswJvKvQ,13,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.766565,False,outside_frozen_training,,
UgwtUXr-bV7WBpQhfc54AaABAg,Все мальчики очень красивые и харизматичные 🤩🥰🌟,pos,mono,ru,WjIMIRApBLY,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.918472,False,frozen_training,,
Ugy_ZHqpo6a-YDFfrIJ4AaABAg,"Ну да, ну да, я тоже из тех кто полез искать старые видео девчат Байболовых после ""Мне стыдно"" с Ахмадиевой😂 Да нормально смотрится мейк в принципе.",neg,mono,ru,MjvbNX-8HXU,26,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.41975,True,frozen_training,,
UgxWoZL7mE-KWs11zDh4AaABAg,"Мама все время говорит не сын, а ребенок ребенок ребенок🤦🏻‍♀️ он уже мужик!!!",neu,low,ru,3Xql0Z3kPFI,13,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.480434,True,frozen_training,,
Ugw1GuL2wyomDH3u7i54AaABAg,Саған көз тимесин Рамазан Алланың кози түзу болсын!,pos,mono,kk,9azIG326xMU,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.470602,True,outside_frozen_training,,
UgyV9IF9IEOFVVKv9-B4AaABAg,Дамелия в жизни солай орысша сойлима?😀😀,neu,high,ru,WlD1k76N_bU,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.643353,False,frozen_training,,
Ugw86-k15u9BN31ZfHx4AaABAg,Сары Агаш без газа !!! Пацаны топ вообще,neg,low,ru,U1A2ZrXEwxE,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.496906,True,frozen_training,,
UgzJRIB6cKdaQgy4iAJ4AaABAg,"Слышала эту историю, но не знала что до сих пор никто не наказан 😮 здесь же не надо быть ни следователем, ни экстрасенсом, чтобы понимать что это очевидное убийство 😐",neg,mono,ru,W7y5gO4upmg,28,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.682469,False,frozen_training,,
UgyAHy1YJ-DZPplWRjt4AaABAg,Ерка булан гап юк санга сан легенда очень умнее и успешно человек салам узбекистондан хавас килдим санга сани урвенингмас экан куп байсла омад санга,pos,med,ru,xPu4YE8U5-c,24,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.466812,True,outside_frozen_training,,
Ugzum9RV6vFdT6KagSh4AaABAg,Ассалаумагалейкум дуалау туралы айтып берсениздер,neu,low,kk,5wDnYZaEvIQ,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.591367,True,frozen_training,,
UgxH_2V7a5QybAvj52x4AaABAg,нечего не изменится потому что росия курирует Токаева и распорижается недрами Қазақстана. а так дают ворвать по мелочи чинушникам. нет веры властям казахстана.,neg,low,ru,qVYRfIiCX7A,23,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.613824,False,frozen_training,,
UgyuliiyYFQ2lh2nZDZ4AaABAg,Ведущий может услышать 🙄 жагаласым әәә деп күліп,pos,high,kk,P7xE8HKkAlM,7,enriched,human,reviewer_A,,,neu,0.383147,True,human_holdout,,
Ugw8EdYsl5owshkSJNN4AaABAg,Дом сделан из кирпича и бруса. А состоит из надежд и мечтаний.,neu,mono,ru,RlApaMZ08co,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.685136,False,frozen_training,,
UgwbCM4aCKzlf_yFtcF4AaABAg,"Храпит, кулаком в бок и баста😅",neu,low,ru,M6Rk9zsIgds,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.665522,False,frozen_training,,
Ugxyjs7JEAMAkmSbCl94AaABAg,"Садыр молодес,міне нағыз талант,нағыз әнші,қаи әндіде аитсада дауысы керекмет,бірде бір дала қуып тұрған жоқ.Анаңа Айгүль тәте рақмет🎉🎉",pos,low,kk,ynQr6-lIays,22,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.536212,True,frozen_training,,
UgzrxHnEnGW8NLzeW9h4AaABAg,Күшті шыққан керемет көніл күй үшін рақмет 😍😍😍,pos,mono,kk,lF8WjnpGM14,7,enriched,human,reviewer_A,,,pos,0.861481,False,human_holdout,,
Ugwyz6qJMQIdoBoBN8F4AaABAg,"қонақты шақырып алып,рұқсат етсе де өздері сөз бермей без берекетсіз күле бергені тым ерсі",neg,low,kk,zWmR7JHdZUU,15,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.410153,True,outside_frozen_training,,
Ugz12s0Xh3iuNHp1Mnt4AaABAg,По-любому чимкентский Духы ұрып тұр,neu,high,ru,gQ2r5A3-YYs,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.446645,True,frozen_training,,
Ugzrw0w5yodmvF_ziIZ4AaABAg,"Анна ханым шыдап , ашуланып кетпей алып отырғанына рахмет🤣 Сонша зат дайындап келипти. Бирак есімде жоқ деп қуып отыр. Неғп оның бәрін көтеріп келген ұқпадым. Рентген🤦🏻‍♀️. Жәй өзі ауызша толық , сабырлықпен тыныш қана сұхбатын айту керек еді.",neu,mono,kk,heBbNw2ZO0w,36,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.3815,True,outside_frozen_training,,
UgzUQX96d78AYxLZbNV4AaABAg,казахи ще против русских так.. а эта шаболда решила проагетировать антидеторождение у нас в стране?,neg,low,ru,mBKoIFzTV5U,15,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.843805,False,frozen_training,,
Ugx3iaGS4I3FvbhZfRh4AaABAg,Отрик далбаса ! Аллага гана малим .,neu,low,kk,GXpR0akqJBQ,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.422399,True,frozen_training,,
UgzmWnIDoIqAPhAy_yZ4AaABAg,"Рахмет Джиги, берегите себя! Аманшылық болсын!",pos,high,kk,tA0lDlE2PWc,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.638906,False,frozen_training,,
UgyxQDn9336cBXnqSzR4AaABAg,Көп кампания фирма или ип қорқады. Отырған адамдар оларға зұлым істейді Қорытпандар бізде сияқты АДАМ,neg,med,kk,ZS-wqjALctQ,15,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.730469,False,frozen_training,,
Ugz4ob8Rmpo7neF1l-Z4AaABAg,"Судью на скамью подсудимых. В той компании был чей-то сын связанный с правохранительными органами. Вот и свалили все на бедную девчонку. И скорую и всех присутствующих стражей изолятора под суд и не простой , а Верховный. Местным доверять нельзя, все повязаны.",neg,low,ru,IkNUGh17_yA,41,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.881743,False,frozen_training,,
UgySvRdpbDdNED-evJR4AaABAg,"Айсауле, молодец, блогерлердің халықтың алдындағы борыщын сұрақ қою арқылы мойындатып, Самалдың өзіне айтқыздың. Самал қоғамдағы мәселелерне араласпаймын, для себя шешім қабылдап отыра беремін деп келе жатыр еді, Айсауле жарайсың, сұрақ арқылы мойвндаттың.",pos,low,kk,8mfvCIWLhmY,32,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.35757,True,outside_frozen_training,,
UgxNoE7x6vWrYOHgo6h4AaABAg,"Алла қолдасын мамасын .Саниянын жатқан жері жарық болсын 😢 Масқара нашли слабое звено, всё свалили на Санию , видемо дети можоров были кайфушники , крутые родители быстро решили проблему. Закон у нас не работает .",neg,med,ru,AJzBPa1nK0A,31,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.673574,False,frozen_training,,
UgzAebF86cAnIWHZ1_J4AaABAg,үй слишком бардак или не знаю как будто лишнийимусор коп сиякты 😢,neg,low,ru,MdhnH5lwcFA,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.918704,False,outside_frozen_training,,
UgxTL6_ChrI_H-SNPs14AaABAg,"Жалпы жақсы, әзіл аз болса, негізі Ерақа салмақты, шынайы салмақты сөйлейді.",neu,mono,kk,gQ2r5A3-YYs,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.42806,True,frozen_training,,
Ugyfb6qyVhCqtpQwfSx4AaABAg,"«30 тунель» жайлы кітабты мен Қайрат ағадан естіп отырып ойыма бірден Кареалық Жақында шыққан дорамасын ойладым. Жарық дүкені(light shop) тура сіздің айтқаныңыздай қараңғы тунель түбіндегі жарық бір дүкен жайлы, қызық нәрсе екен. Көру барысында өте қызық бұртілі қорқынышты адамдардың клиникалық өлімдері жайлы;",neu,low,kk,LvypS01UNs8,42,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.42471,True,frozen_training,,
Ugx8DRFrtCU6M14y0T14AaABAg,Пикир. Питир. Назарбаи. Тонкаи . Назарбаидвн. Токаиовка. Қолшоқпары. Өтирик. Казак. Отыз. Елдин. Арасында. Токаиов. Жербаилығын. Таратып. Жатыр. Ше. Елге. Олустирен. Праспр . Корип жатыр.,neu,low,kk,njcMMv4wdLE,22,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.440657,True,frozen_training,,
Ugym2vYx2VPRUfVEY594AaABAg,"Как ласкают уши слова человека, который пришел осознанно к своему миропониманию, предназначению и подкрепляет сказанное - строками и Корана. Ощущение полного душевного баланса.Спасибо тебе мудрый казах, достойный сын своего народа. Ведущему спасибо за то, что организовал эту встречу. Спасибо Вам парни👍",pos,low,ru,zV7lrWumc7U,41,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.91426,False,frozen_training,,
Ugw90fL261yJ6Jymw9h4AaABAg,"Скоро, Казахстан войдет в состав Союзного государства! Уровень жизни в Казахстане резко повысится.",pos,mono,ru,H7ovg9Ojgig,13,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.609835,False,frozen_training,,
Ugx7f9ukyYij5NU9L5d4AaABAg,Давайте купим Бейбіт петлички несколько штук,neu,low,ru,iufdIidhOi8,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.839749,False,frozen_training,,
UgwpRrkOW8xr2QpekXh4AaABAg,Мендеде сондай сатер кейде болады 1или2 кунде орындалады алдын ала корем тус или оним екенин билмеймин,neu,med,kk,wwhzswJvKvQ,16,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.592817,True,outside_frozen_training,,
Ugxyni5HO2wwllUxvhx4AaABAg,"Шшс шшс, шшн шшс, шшн шшшс шшс шшн, шшн шшс - кулагым аурып кетти гой",neg,low,kk,Htmm1iD3yM4,14,enriched,human,reviewer_A,,,neu,0.480345,True,human_holdout,,
Ugy4SL5xiDmgmYOTQWp4AaABAg,"керемет❤ прям душевно интересный подкаст, мен өзім вообще подкаст қарай алмайтын едім но этот подкаст өтті! Спасибо Вам Алдияр! Мадияр аға Жанболат аға керемет жандар! өз басымнан өтті осы тылсым күштер! барлық сынақ Алланың қалауымен болады!керемет!Рахмет сіздерге көп көп осы шығарылымға!",pos,low,kk,Rq5cVjsg2KY,43,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.689198,False,outside_frozen_training,,
Ugx08ZuNcHu6T3poZQx4AaABAg,Егер де біз өзіміздің жете алмайтын дүниеге біліп тұрып әрекет етсек миымыз керісінше жұмыс жасамай қалмайды ма?,neg,mono,kk,Y2T__fYAOIY,17,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.440097,True,outside_frozen_training,,
UgwQAOtM8gedEjxTY_t4AaABAg,"Кто знал, что футбольный мяч окажется предвестником успеха Казахстана в футбольной сфере ⚽⬆️ 2025 год - Лига Чемпионов К нам едет FC Real Madrid 🇪🇦 ждём матч с FC Kayrat 🇰🇿💪🏻",neu,mono,ru,e8OQ7a13JVM,26,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.497483,True,frozen_training,,
UgxXgxsLUUk3a9MQirB4AaABAg,Потрясающая пара! Благополучия и счастья им и вам!!!,pos,mono,ru,kPv6Ic_6A9Y,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.940019,False,outside_frozen_training,,
Ugzja3-TQrOMqLgnPhV4AaABAg,шексіз респект👏 қайталануы керек подкаст,pos,mono,kk,5_GnBoxWKjQ,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.828248,False,frozen_training,,
Ugxi3JAFsABP_Q8EPHV4AaABAg,Ставить нереальные цели 🎉 заоблочные...и даже если не достигнешь всё равно будет круто в пути,pos,mono,ru,8Of7EpWjy6Q,15,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.856431,False,frozen_training,,
UgxYeYm1Y48b8xoLTrZ4AaABAg,Не деди кейбиреулер сиякты дегенде,neu,med,kk,2wWPO3hyJjU,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.44753,True,frozen_training,,
UgymF8NqBCcXUoh_5Ml4AaABAg,Ол сауда да жасады биле билсендер бэ кайырымдылык жасаган жок тек гана коре алмаушыылыкты кою керек гой,neu,low,kk,GXpR0akqJBQ,17,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.42707,True,frozen_training,,
UgwL_Gbuv2va4Lbz2it4AaABAg,Неге жасын ішкім білмейді 22 де жасы😢,neg,mono,kk,ynQr6-lIays,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.709574,False,frozen_training,,
UgxQtLrMHBbXYT0SsQN4AaABAg,"Можно сказать Назарбаеву ""спасибо"" . После распада вообще жили на карточки , незнаю как мы выжили..рэкет, разборки , барахолка ...молодежь уезжала и я уехала 20 лет назад , ни разу не жалела , потому что менталитет не поменяешь у начальников а жить на то что дают стыдно .Винить бесполезно ...разве можно к совести призвать волка если он баранов ест..поняла после перестройки что каждый сам за себя . Есть страны где можно жить нормально без унижения своего достоинства. Вывезла сына и правильно сделала, он в своей сфере достигает то что невозможно было бы в Казахстане. Как быть незнаю жалко мой город Семей",neg,low,ru,sGB3P0vlLpY,96,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.65124,False,frozen_training,,
UgyrzUnIRjNXSrdAPpN4AaABAg,"жаныым қазақ қой таза, өз үйінде өзі қарапайым болып ұялып жүр, балалы үй базар",pos,mono,kk,ywVUKL19F2I,14,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.452708,True,frozen_training,,
UgyeZDqi-k7uFRrqADd4AaABAg,Ағай дәстүрлі подскот емес сияқты,neg,low,kk,0gvUhWSjcg0,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.571891,True,frozen_training,,
Ugx1xiZZP3sqZJnXa8V4AaABAg,"Ужассс сумандап аж мына әйелі прям не стала смотреть даже дальше,уже не интересно все и так ясно какая хозяйка такой и дом ,наверняка не очень 😅",neg,low,ru,oElIf8JI7tQ,26,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.789833,False,frozen_training,,
UgxaiRTOVZwyJh2osbp4AaABAg,Ассалаумагалейкум мен осы кисиге барган куни тунде тусимде арыстан кордим кап кара итты талап журген,neu,med,kk,21dJoJPByZc,15,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.347908,True,frozen_training,,
Ugwa4o8UQyAZULox76N4AaABAg,"Когда вы выбираете такого сильного гостя как Роза, второго гостя надо выбирать такого же начитанного, умеющего выражать свои мысли, имеющего широкий кругозор. Я не слышала о Балжан ранее, но ее скудный словарный запас, постоянное «типа типа» на контрасте с Розой выглядело не в ее пользу, хотелось перемотать ее части",neu,low,ru,m6Qxcd9kK1I,49,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.503134,True,outside_frozen_training,,
Ugxe7uAv3JOc1Zu-_5Z4AaABAg,"По мне , все хорошо. Только вот не дали хозяйке дома раскрыться. Говорить свое про свой дом. Она чуть была закрыта под вашим напором.",neg,mono,ru,jl75iLGqagU,23,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.835506,False,outside_frozen_training,,
UgzgTd5JZgkog6D2wG54AaABAg,прикол курер болып гул апарган жигиттер чтм сендерге де солай караганба 😅😂,neg,high,kk,y5X8BQ5Jw7c,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.619189,False,frozen_training,,
UgzeYKQwI3CbIarVv514AaABAg,"Не понимаю коментаторов, вы чо какие закостинелые, какое вам дело до чужих писюнов и чужих половых отношений? Нормальные же люди, побольше люди чем вы, ""тражиционные""",neg,low,ru,HU_DDDWK0jc,25,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.878493,False,frozen_training,,
Ugw5c4w5lE-LToROPPd4AaABAg,Позитивная семья. Красивая квартира. Бакытты болсын,pos,med,ru,MdhnH5lwcFA,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.903794,False,outside_frozen_training,,
UgxF_P2wSX9UXYlcDMF4AaABAg,Заманбек деген киносын кордим оте кызыкты комедия,neu,med,kk,9azIG326xMU,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.396182,True,outside_frozen_training,,
Ugwdeg0ZqHkDGkIZiKt4AaABAg,"Мадияр ағамыздың сөзінен мына Орыс әйелдің айтқаны есіме түсіп кетті:«Казахи покорили бы мир, если бы знали, кто они»",pos,high,kk,Rq5cVjsg2KY,19,enriched,human,reviewer_A,,,neu,0.569509,True,human_holdout,,
UgxT-wA60CaK79V1WRd4AaABAg,"Вы сами отвечаете на свой вопрос. Эскорт это социальный лифт, в странегде для девушки нк предусмотрены другие социальные лифты, эскорт кажется единственным выходом выбраться из нищеты. Кто то из великих сказал в бедной стране растут 3 вещи: корупция, преступность, и проституция. Надо понимать что, всё взаимо связано, женщинам приходится в Казахстане пахать 2 раза больше мужчин чтобы зарабатывать так же, так же бывают экстенные ситуации когда нужны деньги, на учёбу на лечение родственника и кажется будто нет больше выхода, и девушка думает заработаю то что мне нужно и уйду, а так не присходит и вязнут в этой грязи. Вот для чего есть ФЕМИНИЗМ!!! Кто из вас всё еще считают феминисток чёкнутыми фемками?",neg,low,ru,gtpfN-xejtE,110,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.61169,False,frozen_training,,
UgyVs3tLBFTJvsmu90V4AaABAg,"Дарханның ой өрісіне, Даниярдың әзіл өрісіне таң қалам❤️❤️❤️",pos,mono,kk,d8jzjZtcfi0,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.689971,False,frozen_training,,
UgzWr5TYU5bBkCK7_6R4AaABAg,"Ең бір рахаттанып көрген шығарылым болды, Кз тек алға, мақсаттарың орындала берсін жігіттер🙏🏻🙏🏻🙏🏻",pos,low,kk,5ug3TfxJAaU,13,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.843824,False,outside_frozen_training,,
UgwKRX8qwr_QkDgdWR94AaABAg,"прекрасно и браво ИВАН!! твой талант и правда давно вышел из стадии камеди клаба и хорошего стендапа. умно, остро, с эмоцими, музыкально, своя какая-то эксклюзивная подача... И желею что в Ялте в 2019г не попал на твой концерт в августе, в театре помойму он был, пора было уже уезжать и по бабкам не вывез. Со времён КВН Вас еще помню, выделялся от всех, без иронии)",pos,low,ru,EKJU9Y2O9jg,66,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.741989,False,frozen_training,,
Ugwk91LsFaYfTu_E8YR4AaABAg,Данияр аға как всегда алып шықты🔥🔥🔥Аралдыкімін деген жері қатты өтті😂👍🏻👍🏻жерлес🫂,pos,low,kk,CbNVw0gBoeM,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.775967,False,frozen_training,,
UgxquybaZ1918osYx9h4AaABAg,"Ильнура, сөз саптауыңыз grabbed my attention🥹",pos,med,kk,Kp02J2lblkI,6,enriched,human,reviewer_A,,,pos,0.415131,True,human_holdout,,
UgwaDh7NJ1vneVnijpp4AaABAg,"Восхищалась, Восхищаюсь Маргуланом!Удачи,здоровья и долгих лет жизни ему и его верной,умной мудрой супруге!🌷🌷🌷Шымқала",pos,low,ru,Cmlbs-yLacU,17,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.904471,False,frozen_training,,
UgxYNkMB1HQACooLbrd4AaABAg,"Оо’здравствуйте,я с города Атырау. Смотрела Ютуб и увидела ваш дом ,гардеробные и спальни Алмушки и Алисы’молодцы вот это дааа ,видела дома у некоторых тоже такие гардеробные,спальни ‘но не как у вас,жарайсыздар өте тамаша игіліктеріңізге болсын ,балаларыңа бар әдеміні,киіз үйлеріңді де көрдім 😅как будто мен сіздің үйде тұрып жүрген секілдімін’мықты ,мықты бар болыңыздар,бай болыңыздар Алланың бергеніне щүкір етіп🤝👏👍👍👍😘🙌",pos,high,ru,kuo9BY2AF3g,65,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.407605,True,frozen_training,,
UgyDTUYsFK-kPxmvTHJ4AaABAg,"Смотрел в первый раз такую передачу как кино, спасибо большое за очень поучительную историю, парень очень молод, у него вся жизнь в переди! Конечно судьба была очень не справедлива, желаю Диасу удачи!",pos,low,ru,tA0lDlE2PWc,32,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.930833,False,frozen_training,,
UgzoKfFHis_Uuu6SgP14AaABAg,"От души😂😂😂, құлаған жері өттіі прямь😂😂😂",pos,med,kk,bSSxPQEuSz0,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.518077,True,frozen_training,,
Ugz3D-qpdk7WE7wUjN54AaABAg,жигитер неге орысша сойлесиндер? барин казаксындр,neu,low,kk,U1A2ZrXEwxE,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.453972,True,frozen_training,,
UgxZbIRa8SvcELBUD1B4AaABAg,"Бұл кісіні бұрын тыңдамаған екенмін.Түсінгенім,бұл кісіге жаздырған ата-бабасының аруағы.Өкініштісі ,бұл кісі соны білмей,араб пен еврейдің сенімі исламның илях пұт құдайына сиынғаны,арабтың қара тасына қарап арабша намаз оқиды екен,өте өкінішті.Менің түсіне алмайтыным,көзі ашық адамдар дінді неге зерттемейді екен.Мешітте имам сарттардың 6 -ғасырдағы арабтың ертегісіне сеніп жүргені.Ислам діні 3 ғасыр бұрын қазақ даласына қандай жолмен кіре бастады? Не мақсатпен кіргізді исламды? Қазақтың бақсыларын неге өлтірді?, осы сұрақты әр қазақ зерттесе ,ислам қазақтың діні емес екеніне көзі жетер еді.Құран кітапты оқып шықса,қазақтың әр бір салт-дәстүрі ширк екніне көзі жетеді.",neu,low,kk,889fr3XwCTQ,98,enriched,human,reviewer_A,,,neu,0.455491,True,human_holdout,,
UgxsQG8wejBEDUz8e4t4AaABAg,"мне 21 год, долг 400.000 рублей который получил за два дня, не играю 4 месяца, не выхожу из дома, сильнейшая апатия, ничего не хочется, я на дне.",neg,mono,ru,8JWrm9kXMyk,24,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.836047,False,frozen_training,,
UgzdAjTd7tf5Ls0IQ0J4AaABAg,"Эмин безусловно, молодец, деятельный разумный человек, при сильном отце не потерялся и не ушел куда не следует, дай Бог, чтобы достойно дожил до седых лет. Всегда стоит держать в уме, что ты всего лишь человек и обстоятельства которые есть, они от Бога, не гордись и не возвышайся и будешь жить. Для Бога не важно построил ты целый город или хижину, важно какая у тебя душа )",neu,mono,ru,J7td6jni4vM,65,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.467181,True,frozen_training,,
Ugx15KUN3UScDxR9Q494AaABAg,Наконец то миы бар адамдар жиналған интервью шықты🎉,pos,med,kk,UrchHv-2lMo,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.615676,False,outside_frozen_training,,
UgxFDRfSgMUq7CYRg-p4AaABAg,"Думала будет трэш но өте ақылды , оқыған адам екен . Спасибо вам большое! Көп зат біліп . Ойландыратындай екен",pos,high,kk,5wDnYZaEvIQ,17,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.796351,False,frozen_training,,
UgzKw7Gz6AiJNN4uL3Z4AaABAg,"Приятная девушка, как круто выступает. Настоящий профессионал",pos,mono,ru,w25BBF43seo,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.937927,False,frozen_training,,
UgyklItEzYZI2WnewOd4AaABAg,Сабиранын олени шыксын дегендер лайк бассын🎉❤,pos,mono,kk,LTQP6bpRx-o,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.618886,False,outside_frozen_training,,
Ugzzf0jd5h_F9_eR4Zd4AaABAg,Тюльпан біздің ауылда түсірді но ол шықпадығой кажется қанша жыл өтті уже ол кезде особо ешкім білмейтін қалай тауып алғанын,neu,med,kk,p8OPy9mn54w,20,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.498713,True,frozen_training,,
UgzY7hTLFqlM8S2EGrt4AaABAg,"Самый нашар жүргізушілер топ 3тігі десе. 1. Данияр 2. Гала 3. Нұрмаханды белгілейтін едім. Жігіттер әзіл әзілмен но че за детский сад. Почему хотя бы не даете договорить до конца. Бұрынғы ғашық болған қыз туралы айтардан алдян адам ұқсап айтты, күлмеңіздер деп. Ал, сіздер болмайтын әңгумелерді қыстырып арзан өтпейтін әзілдерді тығып. Ақымақ адамның қылығын жасап че за поведение 🤦🏻‍♀️ Рамазан үшін әрең до конца көрдім, ато құлағымнан қан ақтырдыңяздар аж противно стало",neg,med,kk,zWmR7JHdZUU,68,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.388921,True,outside_frozen_training,,
UgxQqCt9N6fHObRQsgp4AaABAg,Кунаевтың жаткан жері Жарық болсын единственный кто был предан своему народу.,pos,high,ru,xzeLdYzW9-s,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.544219,True,frozen_training,,
UgxITr1G6QWo0tzMjAh4AaABAg,"ЭТО ПРОСТО ВАУУУ🔥. Қоғамдағы өткір мәселелерді әзілмен жеткізіп, ой түйіндеу- өте мықты. На самом деле это все требует очень высокого интеллектуального и эмоционального развития. Жансая ханым, біз сізді жиі көргіміз келеді🤍🤗",pos,high,kk,HzMW4T_EHG0,31,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.780346,False,frozen_training,,
UgwawqaSmtlB-nx3Zwl4AaABAg,Талгаттан сон ошире салдым) Базар жок кушти,neu,mono,kk,nGyMAPSZATI,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.363431,True,frozen_training,,
UgxWTaPSWJqiyDVnz_V4AaABAg,Давайте комменты до 1000 напишем для наших пацанов Кс го урааа❤🎉🎉🎉,skip,low,ru,QNuaCOqkHJU,10,enriched,human,reviewer_A,,,pos,0.764426,False,excluded,human_skip,
UgwV1-helQ3P_nprhEx4AaABAg,Керемет болды Жазира шынайы как есть сойлейди ❤,pos,high,kk,93GKnLcvqeE,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.702059,False,outside_frozen_training,,
UgxmYwoeTgkAA7XiwJN4AaABAg,"хороший очередной выпуск, единственный совет делайте побольше пояснительных вставок прям внутри видео, (чтоб негуглить отдельно) определенных абревиатур, значений, высказываний т.к. не посвященные много не понимают глубокого контекста или каких то фин. и эконом. вещей",neu,mono,ru,aD1ybj4f0bA,35,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.594673,True,outside_frozen_training,,
UgwG1ZauUyOV11X84M14AaABAg,Кв туралы айтқаны өтіп кетті ғой Жансаяның🤣,neu,mono,kk,9fCCz8ugVqs,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.578355,True,outside_frozen_training,,
UgwcE0AXFB90TBRlU9J4AaABAg,"1:10:11 🎉🎉🎉 молодец, өзімізді жақсы көру керек",pos,mono,kk,P8cPGHIjM7o,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.904165,False,frozen_training,,
UgwUbg6XiIfdrgmXv7x4AaABAg,Если че я Садр дегені әдемі жарасып тұр,neu,med,kk,ynQr6-lIays,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.410353,True,frozen_training,,
Ugwpm0EtZ8zayWVF8C94AaABAg,Не болды бәріңе Жекаға тиісіп? Все абсолютно нормально. Успокойтесь пж!,neu,high,kk,l7sLh2WJAtg,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.366174,True,outside_frozen_training,,
UgzgSf3ItfZExP85ToR4AaABAg,"братишкасының қызын боқтап, концерт болған, мы все помним 😊",pos,med,kk,_qj0KYXzoNo,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.678272,False,outside_frozen_training,,
Ugxr763RcKg5nwEzGaJ4AaABAg,"Ильхам, брат мой, пусть Всевышний будет доволен тобой за твой труд и старание и одарит тебя Райскими садами! И хотел тебе посоветовать в следующий раз подумать идти на такие «подкасты» . Это тема достаточна серьезная в Исламе а тут превратили эту тему « юмористической шоу». Я бы посоветовал на такие темы общаться с более знающими и придерживающимися братьями употребляющие не современные «слэнги» а Исламское общение.",pos,mono,ru,sbXYf7LnI7U,63,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.41557,True,outside_frozen_training,,
UgxIx7A9eh8MD4ZtdSZ4AaABAg,Мна.кысылерге.уй.беру.керек.берык.уали.осыны.колға.алу.керек.карапайм.калыкка.уй.беру.керек.❤😂❤.сəттылк.,pos,low,kk,sGB3P0vlLpY,18,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.409332,True,frozen_training,,
Ugw_SKYB2yIeltUDa1R4AaABAg,Оте жаксы айел затогой жаксы ана жаксы жар жаксы Келин тек жаксылык болсыншы алдагы кундери денсаулыгы мыкты болсын❤😊,pos,low,kk,Q-e6H8FJXD0,18,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.578776,True,frozen_training,,
UgwV-2nikkxGGY-VGUt4AaABAg,"Разбита девочка😢, ей прям тяжело. ❤ жаныым қолдаушысы жоқ ау🥹😰",neg,high,ru,heBbNw2ZO0w,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.915393,False,outside_frozen_training,,
Ugxuax2pGdpfyICtAnR4AaABAg,Оделась что о странно Как монахиня,neg,mono,ru,heBbNw2ZO0w,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.846935,False,outside_frozen_training,,
UgxRuxvm0u4fInAaT5R4AaABAg,"Привет люди добрые! Сам смотрел до депортации и подзабыл, увидел депортацию злорадствовал типа денег все мало , по америкам ездит ))) Ноо посмотрел еще раз, после, и прям жаль что прогнали по формальным признакам, подстава какая то, он веселый, самоироничный, хорошо излагает окружающий мир. Надеюсь видеть и дальше его творчество, за которое СПАСИБО (но чуть пошловато)",neg,low,ru,BB6kwOzoVXo,54,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.41603,True,frozen_training,,
UgyHeZbYJP9xSL9eVV54AaABAg,Айнұр Қазаққа жібергенАЛЛАНЫҢ БІР НҰРЫ ІСПЕТТЕСПЕ ДЕСЕК ЖАҢЫЛЫС БОЛМАЙ МА ЕКЕН.,neg,mono,kk,5wDnYZaEvIQ,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.450201,True,frozen_training,,
UgzalY25pSpAfcZBNxB4AaABAg,как как надо раздвигать ноги перед правильными мужиками,neu,mono,ru,Z97s1aUS3LM,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.591826,True,frozen_training,,
Ugyv-JaR0s3-0bKe_aV4AaABAg,"Её бывший может Биржан? 😂 он тоже 5 лет встречался с девушкой, а потом резко начал встречаться с другой",neu,low,ru,BsQXtMRD-uI,17,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.750677,False,frozen_training,,
UgyZuly7JbUEqytpSRd4AaABAg,"Оте дурыс айтады, когам тозган❤",pos,med,ru,IT31RA_xfPw,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.466616,True,frozen_training,,
UgzKDlGmzhwmJa4XWdp4AaABAg,Жаным ау врачтарга барсай. Тауыпте не бар? Врачтарга бар жассынгой. Колга ал озинди.,neu,med,kk,9azIG326xMU,13,enriched,human,reviewer_A,,,neg,0.476766,True,human_holdout,,
Ugz19aIaJ19aqcgjRBF4AaABAg,Каншалыкты рас ангимеси. Уйди наски ауыстыргандай ауыстырып отырганба. Финшун деген не зат ози,neg,low,kk,GXpR0akqJBQ,13,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.476468,True,frozen_training,,
UgwZ3YkR5eMQtKB1zgF4AaABAg,Че такое апай и тате ?,neu,high,ru,Eu7BZbKr3So,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.658421,False,outside_frozen_training,,
UgwL4L4h2Ta_9S2Fewh4AaABAg,"Сұхбат алушы таза қазақша сөйлесе дұрыс болар еді. Калька көп сөйлеу барысында. Кәсіби журналист болмасаңыз, әрине кешірімді",neu,low,kk,Y2T__fYAOIY,17,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.416131,True,outside_frozen_training,,
Ugyk8G0VwRa2Ub0y3rx4AaABAg,Почему я этого раньше не видела 😮 аж 6 месяцев назад вышел,pos,mono,ru,1Mg7trENuNg,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.435678,True,outside_frozen_training,,
Ugx23gwSagapdIrj6LZ4AaABAg,"Работал в России на фуре. Ездил во все районы России. Я видел что все между собой разговаривают на своем языке- татары на татарском, башкиры на башкирском тувинцы на тувинском языке И так далее. Но именно казахи между собой разговаривают на русском. Как то я разговаривал в Омске на загрузке охранник с дядей казахом на казахском, и когда пришла женщина дядя сразу перешел на русский язык. я подумав понял из за чего это боязнь- в Казахстане очень много восстания было против России. И эти восстании жестко подавлялись уничтожались от и до. Вот эти новости шел по всем селам городам казахов. И страх одолел их. А другие народы проигрывали но не было у них восстание. По мне это факт",neg,mono,ru,Di2iXcQvTME,117,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.433274,True,frozen_training,,
UgyTh3dQ4etqVlgfXLN4AaABAg,Дариға білмейм деген сөзді көп айтқанымен психологиялық тұрғыда білімді екен❤Риза болдым❤Ғашық болдым❤Жай әңгімесінің өзінен іліп алар дүние бар❤,pos,mono,kk,Va2EsJSjRoM,21,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.524629,True,frozen_training,,
UgxwAr6k9V59rqekZGl4AaABAg,"""Сменил пол"" нельзя говорить😂😂😂 Давайте будем называть вещи своими именами, а?",neu,mono,ru,HU_DDDWK0jc,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.605216,False,frozen_training,,
Ugzfyh-Dc_yYRJhS_Tt4AaABAg,"Жигиттер 1-выпусктан баслап көремен, бирақ Қарақалпақстан дегениңиз унамады!",neu,mono,kk,91FWcOzit7o,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.411751,True,frozen_training,,
Ugx-ycbVnVcSOsb28qp4AaABAg,рахатко е нау тан ертенги конил куй котерип тастады оте тарбиели 👍,pos,med,kk,5ug3TfxJAaU,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.387005,True,outside_frozen_training,,
UgzrzBTPbSi4ZcCzf154AaABAg,"ХАЛҚЫН СҮЙГЕН ЕСІЛ ЕР... немесе тағы да батыр Бауыржанның жан сыры туралы …. – Қолыммен нұсқай көрсеттім. – Мынаны арқа дейміз, оның төменгі жағын не дейміз? Балалар ұялып, төмен қарады. Айқайлай сөйледім. – Неге сұрағыма жауап бермейсіңдер?! Орта бойлы, толықтау келгені «жамбас», бәкене бойлысы «құйымшақ» дейміз, – деді. – Көтті көт деп айта алмайтын қандай ақынсыңдар? Мәдениеті аз десеңдер де бойларыңда бар нәрсе ғой. Демек, бар нәрсе – шындық. Шындықты жасырып қалай ақын боласыңдар? Үлкен өмірге жаңа араласып жүр екенсіңдер, айтарым, ақын әрқашан адал, батыл болуы керек. Келешекте сол биіктен табылуларыңа тілектеспін. Уақыттарыңды алғаныма ғафу өтінем. Сау болыңдар, қарақтарым. – Сау болыңыз.",neu,mono,kk,A7WgPYkO_do,94,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.522838,True,frozen_training,,
UgzGQFGoEHvwFsz9ANx4AaABAg,Жағаласпай отырыңшиш бла серезн ангиме сөздер айтылып жатқанда,neg,low,kk,A7WgPYkO_do,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.429829,True,frozen_training,,
UgytmHz8LVplkPhle6V4AaABAg,А можно название фильма о чем они говорят в начале?🥺,neu,mono,ru,GVyoPzYmA8M,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.801134,False,frozen_training,,
Ugxb44pcJvH3DmU6yip4AaABAg,Утро 6:19 сижу кушаю завтрак в Омане и смотрю замандас шәй ішіп от души подкаст қарап Утро начинался с хорошой ностроенией надеюсь день будет так же продолжаться мач лав❤❤❤,pos,low,ru,VD8ZePMUn-M,28,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.787367,False,outside_frozen_training,,
UgwcFAQkVW3u8AlxGt94AaABAg,Go! Әкесі 😂😂 Тұр эй Ёпдыгыдык!😂🤭🤭,pos,high,ru,y5X8BQ5Jw7c,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.514143,True,frozen_training,,
UgxCb_0AVpJcf-lr7ix4AaABAg,3 шы рет корып жатрм отып жатыр алы,pos,low,kk,8LWlsgNR98M,7,enriched,human,reviewer_A,,,neu,0.43417,True,human_holdout,,
UgzRLLwp4kNDUVfpy4h4AaABAg,Как же я за уважал д.Кайрата! Аман болсын биздин агамыз✊️,pos,med,ru,MYMYJbOMBnk,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.79606,False,frozen_training,,
UgyMblE2huIW5NU8NEN4AaABAg,"Кана оқысан осыны, айтарым, осы подкасттан сен қандай екеніңді түсіндім, жарайсың өмірлік позициян дұрыс! Тағыда айтарым, болашақ Қазақстанды жоғары көтеретін қәзіргі адамдар сен, мен және т.б. Также как и в 1917,1930, 1986 годах боролись за будушее люди , у которых тоже были проблемы или еще что-то такое что мешало им это делать, но они это делали!",neu,high,ru,NFfOIt9slRY,55,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.433655,True,frozen_training,,
UgydLYfR8oaFMTWNd5R4AaABAg,"как красиво! балдарыма жугысты болсын, бай болаек❤❤❤",pos,high,kk,urAwRRfvCi0,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.917055,False,frozen_training,,
UgxwH2SdGPQ6lJ4hTxd4AaABAg,"Просто душа розривается,хай Бог допоможе тобі.😂😂",pos,med,ru,TDOUbNTKmU8,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.421415,True,frozen_training,,
UgxYpNYCKo_gqH6XRvt4AaABAg,Мына еки Конак маладец екен мадиенетти сауатты солеп отыр,neu,med,kk,ivM-hWJ47eM,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.377419,True,frozen_training,,
UgwrYqx-D2nkQHfi8x54AaABAg,Негизи шакырылган конактардын барине бирдей конил болинсе. Жахан микрофонды ешкимге бермеди гой,neg,low,kk,KBx4KZAbC0A,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.561008,True,outside_frozen_training,,
Ugwh9EWjjhpifL3NSzx4AaABAg,Блин но Аян топчик🔥Не перестаю восхищаться ❤,pos,med,ru,59uAGYe58TE,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.907703,False,frozen_training,,
UgxxkzMtADrIOR_RWiF4AaABAg,"Керемет. Осы кісінің орысша сұхбатын көп көріп едім, қазақша тыңдаған бір ғажап сезім екен🤘🏿",pos,mono,kk,cZmSUujnDK4,14,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.779447,False,outside_frozen_training,,
UgxJOshNFKbU98zOHAh4AaABAg,"Один Оралгазин себя адекватно вел, остальные реально не в тему приколы пихают",neg,low,ru,ntlF0G7nJwE,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.813443,False,frozen_training,,
Ugy5vFvZbfdR_eGsbSR4AaABAg,Соттолгон баарына угулат жашырсанда .ерге тийет деп угулат сот тимболе,neg,high,kk,RLuI2xYJOJ4,10,enriched,human,reviewer_A,,,neu,0.448437,True,human_holdout,,
UgxcJEqBjc7hRtb-sVl4AaABAg,"Кроме самого процесса зашивания ,они еще зашивали обычными нитями,не рассасывающимися,которые еще после вытаскивают без анестезии ,как будто режут по живому!!",neu,mono,ru,Eu7BZbKr3So,22,enriched,human,reviewer_A,,,neg,0.609245,False,human_holdout,,
UgxVCNl4Og1P2fFYJyN4AaABAg,Квартира мечта — махаббаттары баянды өмірлері ұзақ саналы ғұмыр тілеймін❤,pos,med,kk,urAwRRfvCi0,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.575853,True,frozen_training,,
Ugz-cYATZOxYvHhjBgR4AaABAg,Маган хабарлас мен карандыда турамын жалгыз адаммын аган аиел керек,neu,mono,kk,RLuI2xYJOJ4,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.553941,True,outside_frozen_training,,
Ugy1CEkR58yVoptajb94AaABAg,"Айжұлдыздың сұлулығына таң қалып отырмын🥰🥰🥰😍😍😍 Ішкі дүниесі де, ақылдылығы, сөздік қоры 🥰🥰🥰 Әр қылығына сүйсініп отырмын. Бақытты бол, жолың ашық болсын❤️",pos,mono,kk,wwhzswJvKvQ,20,enriched,human,reviewer_A,,,pos,0.820993,False,human_holdout,,
UgxjFSuu5mPy753P0ip4AaABAg,Көтімде күлмеді на тортеуине Адам сойлеп жатса арзан приколдарын тыгып Еркебулан келгенине окинип кетти ау,neu,low,kk,LMzpJ6T0DL8,15,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.404131,True,outside_frozen_training,,
UgxEu16PTCTfWXtftWZ4AaABAg,Уйи жаксы барак казакылыгы жок ен болмаса бир жихазы немесе казак екендигин билдиретин ештенежок орысша сайраганга маз 2ши гул ага коринбейди. Айтканыма ренжимендершиартыкайтсамкешириндер,neg,low,kk,dCCNmla8a7Y,23,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.408715,True,outside_frozen_training,,
UgwlC_v0MR8r3ZHTiB54AaABAg,Турция. Измир. Сижу на кухне кушаю суп. В спортивной бежевой одежде. Мило улыбаясь смотрю этот подкаст. И еще добрее в миру❤ Сыновья по комнатам играют в шахматы. Льет дождь за окном.,neu,low,ru,kPv6Ic_6A9Y,31,enriched,human,reviewer_A,,,pos,0.742482,False,human_holdout,,
UgwPF_-W3suFUpFBVsJ4AaABAg,Токтар отырыкты сыгып жатыр соган сенып отырсындар ол пидр лудоман болган акша урлап журген балаго ол,neg,low,kk,-4hUqqm7pr0,16,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.411709,True,outside_frozen_training,,
Ugz33dQ7MDLT50YkjPl4AaABAg,Господи боже! В декрете вы моя отдушина!!! Офигеть вы дуэт ребята 🔥🔥🔥 Надеюсь к вам на шоу как нибудь прийти 🤞🤞🤞,pos,mono,ru,76M5I0WzoaI,19,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.910531,False,frozen_training,,
Ugy7qyaW69yAttYdXct4AaABAg,(Совпадение) 2024 1мартта достарыммен калжындасып айткам пондельник(4март) жел сылкынеды дедим.И уш куннен кейын(4март) землятресение болад,neu,med,kk,B9FV_r7LZKQ,17,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.475377,True,frozen_training,,
UgycF9VEq8AlAiB60Hd4AaABAg,Мяяя маскара тил байлыгы вообще жоккой,neg,med,kk,H7WYMAHIOTE,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.669477,False,outside_frozen_training,,
Ugwlbh7y2kpx41oP_X94AaABAg,РУХАНИ БАЙЛЫК 🎉🎉🎉 БИЛИМДИЛИК ОТЕ ДУРЫС АДЕБИ КИТАПТАР КОП ОКУ КЕРЕК🎉🎉🎉,pos,low,kk,06GiIJVk3Gs,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.498499,True,frozen_training,,
UgzXVbkSb7cD_Tz7yjt4AaABAg,Жарайсындар жигиттер кызык ангиме болды,neu,mono,kk,p8OPy9mn54w,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.457042,True,frozen_training,,
UgwMzlRcfFOccoqma8B4AaABAg,"Соның арқасында -Спирттің арқасында шықтық қой негізі десе, даниярдың ""ШҮКІР"" дегені ше)))!",neu,mono,kk,CbNVw0gBoeM,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.570493,True,frozen_training,,
Ugx6LwaLNwfU_KgqCFF4AaABAg,Әлгі қызды өлімге шақырған яғни қайтыс болған жақыны немесе танысы деп ойлаймын) сол себепті ол шаршаудыда тоңудыда білмей жүре берген) ондай сәттер өмірде көп болады. Жалпы Жын жыпырлап лас жерде көп жүреді және лас адамды азғырады. Немесе лас адамның көзі байланады және өз өзімен бөлек әлем болады.,neu,mono,kk,FoD3kTwy4JI,47,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.496655,True,outside_frozen_training,,
UgweMnvtlfthXAf5ex54AaABAg,"Такая прекрасная пара! 💞 Амир красавчик, жена очень нежная, умная, мудрая. Респект из Талдыка!",pos,low,ru,R8oVrPHmDMg,13,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.929089,False,outside_frozen_training,,
UgxP0fnSKOqApNkgGRd4AaABAg,"Данияр,в следующей игре обязательно ваш главный приз, Иван тоже молодец, следующие вы❤",pos,low,ru,nKIj3_e_mjM,13,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.917712,False,frozen_training,,
UgwNq7jUQd0udYJOKuJ4AaABAg,"Гала мен Дархан 2 брата-акробата боп отыр гой😍 Стильдери matching боп, бир-бирне уксап",pos,med,kk,WlD1k76N_bU,14,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.678454,False,frozen_training,,
UgyxKmWLWo2wimmtAYl4AaABAg,"Сколько мудрости вложено в каждое слово, сколько опыта за этим стоит,слушала два раза с большим удовольствием. Большое счастье, чил есть такие благородные, благостные люди на этой Планете!Благодарю❤искренне 🙏",pos,mono,ru,zV7lrWumc7U,30,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.926056,False,frozen_training,,
UgxjlMDKv_sCRk1o8Ap4AaABAg,"Поражает как легко Павел то и дело в своих выпусках вставляет что-либо хвалебное в адрес израиля, называя его «хорошей страной». Павел, ответьте, пожалуйста, может ли «хорошая страна» сбрасывать б*мбы на головы женщин и детей вот уже как 700+ дней, равняя с землей целые кварталы? Может ли «хорошая страна» устраивать полную блокаду и голодомор, что официально признали множество международных организаций и первых лиц государств? У вас есть масса интересных выпусков и вы производите впечатление человека миролюбивого, но как это может сочетаться с варварством, которое вы так или иначе поддерживаете называя эту страну «хорошей»? Как представитель умного еврейского народа вам следовало бы первым осудить эту кро*авую бойню. Покайтесь.",neg,low,ru,8Of7EpWjy6Q,108,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.6685,False,frozen_training,,
Ugy_DZxj-N8v5uFKZFh4AaABAg,Это братья не мужики если поступили сестры учеченцов насильников давно шакали сели б братья не мужчины оны рабы свой жён какой пазор для казахов,neg,low,ru,TDOUbNTKmU8,24,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.886793,False,frozen_training,,
UgzSHF9hf53-AjuFdVF4AaABAg,"Айжулдыздын характери, харизмасы кушти екен полюбила",pos,med,kk,wwhzswJvKvQ,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.682116,False,outside_frozen_training,,
UgxQGw2xU1z25Qa3NCN4AaABAg,Ельдар Махаббатка емес Марат ага мен Еркебуланга подкат жасап кетти гой😂,neu,med,kk,PpgbM5bGg9o,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.494225,True,outside_frozen_training,,
UgyMDTOyuel8lU0B67N4AaABAg,"Керемет! Сөзім жоқ. Қалай осылай ұлы болуға болады. Жанар, саған рақмет. Осы кісіні жарыққа шығарып, танытып жатқан. Сұхбат тамаша👍",pos,mono,kk,DF2wRecVKc8,19,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.837603,False,frozen_training,,
Ugyw_sp5FF9mbjgZxh94AaABAg,Жакшы тартылган сериял. Уктабай кордум 🎉🎉🎉,pos,mono,kk,WjIMIRApBLY,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.8607,False,frozen_training,,
UgyQLBR1XVEyCb4Uh_p4AaABAg,Алдик нашёл с чем сравнить😂😂😂 34:05 Гарри Поттерге жатып алғанғо таза)😂 Слизерен дейма😂😂,pos,high,ru,GVyoPzYmA8M,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.613742,False,frozen_training,,
UgwsvG9rPtK5E5BQKgd4AaABAg,курлы мурлы деген осымен азамат мусагаливпе,neg,high,ru,U1A2ZrXEwxE,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.40866,True,frozen_training,,
Ugx1kxuXMlvSFN0lZsN4AaABAg,"Прикольно, что тут боты так очевидно пытается писать не настоящие комментарий Ребята молодцы что дали прикурить олигарху",pos,mono,ru,MYMYJbOMBnk,17,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.531472,True,frozen_training,,
UgyT0cSFa_ULoD6t5AZ4AaABAg,Единственное что не понравилось так это кухня,neg,mono,ru,kyd10xWQSbc,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.854824,False,frozen_training,,
Ugxk41LrRnTqmcbahMZ4AaABAg,"Гала көп боқтады, так не приятно слушать!!",neg,high,kk,9fCCz8ugVqs,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.496976,True,outside_frozen_training,,
Ugw4lt7eWoydeSi5cml4AaABAg,От и до күліп отырдым😂 как будто я там сидела. Шымкенттеде жасаңызшы барайыққ🎉 қолдаймызғой❤,pos,high,ru,lF8WjnpGM14,14,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.646177,False,outside_frozen_training,,
Ugyw2OzzqCvVnegUdqN4AaABAg,"Какой же Куаныш, образованный, с широкими взглядами на жизнь, глубокий, истинный патриот своей страны 😌✊🏻, гордость за таких ребят распирает!",pos,mono,ru,skLvb0JCNJk,19,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.918843,False,frozen_training,,
Ugy0ukp5LdoLn3cmyl54AaABAg,Айген деген кок пакетти абап бомж боласын Мефтен кейн,neg,med,kk,EPuHmFo_ip4,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.565996,True,outside_frozen_training,,
UgyIEfFDGdBZeg-_pvB4AaABAg,Акжол 7 рет олгенде неден передоз болды екен😅,neu,low,kk,d_a4gOV4BLw,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.48181,True,frozen_training,,
UgzzMTRS2B6hcLIlsJd4AaABAg,О коти бок сен каидан билесин ешак .уры назрбаевтын силимтиги сука,neg,high,ru,i6oDkkHm0HI,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.493537,True,outside_frozen_training,,
UgzCW95wUU2GuatKJqd4AaABAg,Шетелге кошип кету керек Бул кызга Казахстан,neu,high,kk,RLuI2xYJOJ4,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.452292,True,outside_frozen_training,,
UgwvZvDTdmxTPXA1uUN4AaABAg,"Тәуекел, сен мықтысын! Жарайсың! Лучший пример для молодого поколения! Тек алға! 💪❤️",pos,high,kk,3Twb3mKi0k8,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.929208,False,outside_frozen_training,,
Ugz1pVDIlxyplvT-gO14AaABAg,"Первая мысль, которая пришла в голову - посидели в кафе, друзья удалились в эту квартиру и ждали, пока ЭТО заманит девушку. Когда Вероника поняла, что происходит либо начала угрожать полицией сразу, либо после группового насилия. Вот её и убили. Мамочке сил 🙏 Пусть всех причастных и виновных настигнет наказание 🙏",neg,mono,ru,zUa-Vh-75Hs,47,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.590944,True,frozen_training,,
UgxTggG_o3l9VjpaGj54AaABAg,Е мое реклама тыға бермеңдерші “авиасейлс арзан билеттерің” барғой),neu,med,kk,R1K99ibjwRY,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.65529,False,frozen_training,,
UgxWB5yHkLfXpDBGEnN4AaABAg,"Я минималистка оказывается, мына үйді көріп көзім ауырып кетті",neg,med,kk,sTD-hZBRqt4,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.723996,False,outside_frozen_training,,
UgwLf0tbqXQJl1KMCst4AaABAg,Мені шакршы падкаст даахуя ышыме толып калган😅 все честно,neu,med,kk,0gvUhWSjcg0,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.389622,True,frozen_training,,
Ugw9jHqg39RGFQnrp5B4AaABAg,Турсунбек омад Санга гап йу́к зу́р,neu,high,ru,B-8dY4bLU8A,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.561558,True,outside_frozen_training,,
UgzJEScDbi5Zn7dXDTp4AaABAg,неге жека орысша сөйлеп отырр түсініксііз,neu,mono,kk,4_zQuScH9wQ,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.548064,True,frozen_training,,
Ugzi3HXrMUgjU5qjv7V4AaABAg,Айнур ханымды тыңдасам разы боламын.Не деген терең тусиник сөз ийирими тазалығы келтиретин мысалдары.Айнур ханым рахмет еңбегиңизге,pos,low,kk,06GiIJVk3Gs,18,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.360752,True,frozen_training,,
UgyBbxMhSJecucBN0Zp4AaABAg,Данияр нервм устайды сол ущрн кормим,neg,med,kk,A7WgPYkO_do,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.786111,False,frozen_training,,
UgwAxlg2KZuf3jNC9sR4AaABAg,Деля кудыртып жыбереды 🥸 Алдикпен быр волнада отырасынгой;),pos,low,kk,b-EzQ5fT4hM,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.409885,True,frozen_training,,
UgxJzV7flkSsi_xoZtl4AaABAg,"Удивительное сочетание религиозности и бизнес-мудрости. Каждое интервью с Маргуланом Калиевичем - море инсайтов. Спасибо 🌷 Марғұлан аға, жасыңыз ұщақ болсын. Сізбен мақтанамын!",pos,med,ru,zV7lrWumc7U,21,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.863153,False,frozen_training,,
UgyXBJxfG7Lc8L50PHJ4AaABAg,Козимнен жас шыкканша кулдим гой,neg,med,kk,b2SowuDp9B8,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.385193,True,frozen_training,,
UgxkXmuhswd2FKN2UZl4AaABAg,У вас дорогие маи братья казахстанцы корупцыя в Узбекистане также.да призидента дастучаца тежело да господа бога Иисуса Христа быстрее.,neg,low,ru,ZS-wqjALctQ,20,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.599874,True,frozen_training,,
UgxE_KvoaObEyqooIiB4AaABAg,Да хранит тебя Аллах. Ахи. Амин.,pos,mono,ru,UWgvtJEPt5Y,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.773153,False,outside_frozen_training,,
UgxFquAl5zqxl4bS1bp4AaABAg,"Спасибо больше за такое откровенное интервью, не каждый сможет так оголить свою душу, Диас, вы заставили задуматься о многом, спасибо вам!",pos,mono,ru,tA0lDlE2PWc,21,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.913723,False,frozen_training,,
Ugzk_97wPAz28xKeWed4AaABAg,"Давайте честно: Турсен в куртке из кожаных мячей и обуви с пальцами это самый смелый и уверенный в себе мужчина страны. Чтобы ТАК выглядеть и ТАК любить свою женщину, нужен железный стержень💪🏻. Пока другие строят заборы, эта ультра-пара строит свою Вселенную, где всё крутится вокруг Баян и их дочек. Алиса и Алмуша растут в эпицентре этой любви. Лайк, если считаете, что такая гармония в семье это и есть истинный успех, а не просто бренды и метры!🙏🏻🙏🏻",pos,low,ru,kuo9BY2AF3g,77,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.553544,True,frozen_training,,
UgzlDWCefhZWe6x9CYl4AaABAg,Биз узбеклар хам томоша киламиз,neu,high,ru,cp5Cq8y6aUo,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.445411,True,outside_frozen_training,,
Ugy92Dqfwp8zOCIQYLt4AaABAg,Алма быш оозума түш болгон экенда,neg,med,ru,8JWrm9kXMyk,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.428144,True,frozen_training,,
UgysRm3P02v1ADHNAFl4AaABAg,"Акерке мен Абилмансур жарасады екен екеуи, Макс жаксы коргенин мойындай алмай турган сиякты😅",pos,mono,kk,KBx4KZAbC0A,13,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.407699,True,outside_frozen_training,,
UgxgTsJXO_tXSV5sKwN4AaABAg,"Уатсон, ТА2000, Малик, Шигетсу. Дота2",neu,med,ru,QNuaCOqkHJU,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.898109,False,outside_frozen_training,,
UgxA52mm2Cj9SxV0G4l4AaABAg,Аман бол Қуаныш! Ойы дұрыс жастардың бірі. Біздің қазаққа берері көп.,pos,mono,kk,p8OPy9mn54w,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.849892,False,frozen_training,,
Ugw2t2r0FJDyDZKglmV4AaABAg,Бул подкастка медиктер мен охраналарды шакырту кереккой нагыз тылсымнын тубин корген,neu,low,kk,4_zQuScH9wQ,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.450849,True,frozen_training,,
UgxLU7hkzgqNXAxOcSd4AaABAg,"Маме особая благодарность за доверие и веру в молодое поколение, за мудрость , поддержку, воспитала доброго сына, любит сноху как дочь, поставила их на ноги, здорово , что в Казахстане поднимаются такие интеллигентные бизнесмены, просто уважение и респект❤❤❤",pos,mono,ru,9gouqsMUGZE,36,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.918818,False,outside_frozen_training,,
Ugxy5MO-HaIGHolne8d4AaABAg,"Күшштіі подкаст болыпты!! Күні бойы көрдім үзіп үзіп)көп нәрсе түйдім өзім үшін!! Қарағандыдан сәлем! Сіздей адамдармен замандас болғаныма қуаныштымын❤❤ Кстати я тоже из тех людей кто радуется маленьким вещам, кто может дарить позитив)) я рада что таких как мы много)",pos,high,ru,kPv6Ic_6A9Y,41,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.824261,False,outside_frozen_training,,
Ugy-TvJJVp0SgxAJvfl4AaABAg,Ризамын сiздерге ! Бакытты болыныздар ! Кøп жасаныздар !🎉 icке сǎт ! 🤝🖐️🙏🫰💪👍👏👏👏,pos,high,kk,JKvxig4cZjw,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.775847,False,outside_frozen_training,,
Ugy-DW0nWvMoB8KAgT94AaABAg,Нұртас Адамбаев красавчик Он легенда,pos,med,kk,UWgvtJEPt5Y,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.84137,False,outside_frozen_training,,
Ugznak_im2lYFGNa_Gx4AaABAg,"""- Откуда у тебя русский язык? - Не поверишь, это то немцы!"" И на этом моменте я сложился пополам😂😂😂",neu,mono,ru,nKIj3_e_mjM,17,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.452991,True,frozen_training,,
Ugzz43VAngvP0E9-e8t4AaABAg,"Қазыр күшті шығар намаз тахаджуд пен сұрайды ,шын береді но... Оның сұрауы бар потом спрос будет жестко😢",neg,med,kk,wwhzswJvKvQ,17,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.495919,True,outside_frozen_training,,
UgzmzhirSLDGjpTYiL94AaABAg,"Менде кыттайымда давление болган казыр кудайга шукыр давление кеттыма или паузада турма билмедым, давление дегенде коркынышты алы тусымен кыреды кыттай кездерым узынды узынды турдеше. Есымде бала кезымде велосипед коп касенетынмын и суйтып быр куны алы есымде касенып келе жатамда и бац ыштене есымде жок(судыргы дима кароч сордай устапкалганго) кадымгыдей ми ошып калама бырдене, уйыктаганда былып отырасынго жанжгынды естып, ойлана аласынго ал судыргы устаганда кадымгыдей ыштене жок,сен ешкым емессын, ешкымды танымайсынго. Оянгандада андайкып оянасынго мен кыммын деп и сосын есыне туседыго бары, вопшим коркынышты бале ешкым басынан кешпесын.",neg,high,kk,Q-e6H8FJXD0,89,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.384585,True,frozen_training,,
UgzBfUe6YTJ8TbGTXAh4AaABAg,Әңгімеңізді естіп біраз ақпарат алдым,neu,mono,kk,gn1H0kaYKX0,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.547663,True,frozen_training,,
UgyTbt4wkWksO_yYzwp4AaABAg,Мен универ бытыргенге дейин токтатпандаршы осы подкасты🤣Сабактан стресс нерв болганда рахат антистресс.Небары 4 жылда кудай каласа бытыремын💃🏻🎉,neu,low,kk,Rq5cVjsg2KY,18,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.400075,True,outside_frozen_training,,
UgySd752xS5-3poKg4d4AaABAg,"Больница едим отадан кейн көңілди котерди, ой салды да ракмееет",neg,low,kk,SS0wsidBXCg,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.395353,True,outside_frozen_training,,
Ugx8vWHUJf1Z7g6G6pp4AaABAg,"Бұрын көрмеуші едім, тиктоктан жыртыңдап шыға берген соң до конца көргенсің ғой😅",neu,low,kk,Ygk0glqHWTA,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.45431,True,outside_frozen_training,,
Ugwq97qTB4DyiTv51zh4AaABAg,"60мын хуйня, 1млн 300 адам очередьта турды БТС-та 1 билет үшін😭😂",neg,med,kk,91FWcOzit7o,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.610659,False,frozen_training,,
Ugwmy_N6TkVYRtYQMzV4AaABAg,Акшасы бар казактарда жексенблер ходят,neu,med,kk,jl75iLGqagU,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.612554,False,outside_frozen_training,,
Ugwl8oxJwLKSJtAypE54AaABAg,Жолда коян кагу обал емес пе? Жер бетиндегылерге камкорлык кылындар деген Алла,neg,mono,kk,eJeKm7XwS3Y,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.407958,True,frozen_training,,
UgwiH3G3tkTb8CATwet4AaABAg,Инна лийлахи уа Инна илайхи рожиун Аллах өз рахматына алсын сабр кылгыла,pos,low,kk,uqcYSvEK0gY,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.425022,True,frozen_training,,
UgyZn4EVN2-7iJX9uqB4AaABAg,Неге соз бермейди ужас не уважение бир нарсени до конца айта алмады гой,neg,med,ru,M3b8vaVQvMU,13,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.764762,False,outside_frozen_training,,
UgxCoe7P0WjB5PMjq9h4AaABAg,"Қай институтта оқығанын Айтбай отыр,рукводителі кім болған екен тек мектеп жасындағы өмірін айтып отыр ақшаның арқасында ленингадта қорғаған сияқты бәрі бос сөз...",neu,low,kk,z_qrzejWz8k,23,enriched,human,reviewer_A,,,neu,0.527133,True,human_holdout,,
UgxW1wKNxfvgM7csXU54AaABAg,"Героиня Аяла правильно сказала - лудоманы жадные люди ,в плане того ,что на себя не тратят ,но в тот же вечер выйгрышь всадить обратно за «здрасьте» иногда по игрываю в онлайн казино ,само много выиграл 610 тыс из 20 штук ,потратил на нужды тыс 400 остальное обратно всадил 😂 по началу не понимаешь ,что втягиваешься ,но не дай Аллах втянуться ,зависимости ,как таковой нет ,каждые две недели играю ровно на 20-30 тыс и все",neg,low,ru,8JWrm9kXMyk,68,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.420077,True,frozen_training,,
Ugxe_0sAw4TU9ZDakVt4AaABAg,"Атабабаларымыздан кележатқан болсун:"" үлкенді силау , кішкентайды қорғау, ал қыз баланы аялап өсірген. "". А то что творится сейчас это надан енелер( зависть + обделенность, ненасытность )және көргенсіз келіндер( тупость , ненасытность и нетерпимость )и в купе получается кошмар, екі ортада жігіт ия анасына ия келіншегіне болыса алмай күйеді и так рушаться семьи и судьбы.",neg,high,kk,TdwUfSnjbn4,51,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.463974,True,outside_frozen_training,,
Ugyw_lCUbD21Gcg-HVJ4AaABAg,"Интересный подкаст получился🤗 хочется больше подобного контента на своем ютубе. Енді қазақша контенттің деңгейі көтеріліп, осы подкасттар қазақша жүргізілуіне жетейік👍🏻 А так вперед и удачи🔥",pos,high,ru,UrchHv-2lMo,25,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.8489,False,outside_frozen_training,,
UgwUsRsBVx9f7W170np4AaABAg,"Производство Казахстан! Вот ,что слышно очень часто от хозяйна,чувство гордости,за это огромная благодарность!",pos,mono,ru,iufdIidhOi8,15,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.883563,False,frozen_training,,
UgyZr5V0Ho51sIgzFzV4AaABAg,"Бурындары тренировка жасаганда шет елдин рэптарын тындаушы едим, казир озимиздин рэперларымыз шыгарып жаткан олендерге ризамын. Молодцы жигиттер.",pos,mono,kk,5ug3TfxJAaU,17,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.617037,False,outside_frozen_training,,
UgyXicp7N9tC60doHwl4AaABAg,ЖАХАН КИДАЛА КОЯНБАЕВ СИЯТЫ БИР СОСТАВПЕН КИНО ТУСИР,skip,low,kk,KBx4KZAbC0A,8,enriched,human,reviewer_A,,,neu,0.488353,True,excluded,human_skip,
Ugwf3Ahifa3pecy_yPt4AaABAg,"Шетелдегідей теңізшілерді әуелі бассейндерде үнемі жаттықтырып үйретулері керек бірден Каспий теңізіне апарғанша, ондай жаттығулар өтпейтін боп тұр ғой, көзбояушылық жасайды біздің әскери басшылар, тіпті құтқаратын әскери техника, қайықтары жоқ боп тұр ғой, құтқару жилеттерін де кигізбеген сарбаздарға",neu,low,kk,_f_JBYcG3SY,37,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.395084,True,outside_frozen_training,,
UgzrIx_ajrdGy_MF-994AaABAg,Біз нәғып өстіп отырып әңгіме отырып айта алмаймыз?! Сликом тұнықпызба білмим әңгіме бастасаң невтему бітіп қаладығой😂😂😂,neg,low,kk,l7sLh2WJAtg,16,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.447818,True,outside_frozen_training,,
UgzVMp1zpfIKpZU062h4AaABAg,"Больше всего мне понравилось когда вы рассказала, что прежде чем строить побеспокоились об озеленени. Но мне кажется, что пальмы это банально. Пол жизни живу под пальмами и они уже остое... ли. Хоть и они с финиками и разных видов. Понятно что не нужен особый уход. Но и тени нет. Почему не посадить чинар, ливанский кедр, и пр. Как я понял из проекта он вырос в проектище. Может стоит разбить его на районы по составу туристы, жители, гости купившие и гости из города. Может стоит открыть школы, в том числе музыкальные, художественные, спортивные секции. Чтоб продлить срок туризма открыть водный комплекс . Всех благ ❤.",neu,low,ru,J7td6jni4vM,102,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.432441,True,frozen_training,,
UgxW1i20DLLqHznFasF4AaABAg,История Рустема про сестренку это последняя серия Мошенников,neu,mono,ru,KUMQdU6zpAQ,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.513118,True,outside_frozen_training,,
UgzngZbOSJfLQUGYnMl4AaABAg,Сіз өзіңіз до конца просветление алмағансыз,neg,high,kk,889fr3XwCTQ,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.712486,False,outside_frozen_training,,
UgyWFcXX5aXVkKTQ7aZ4AaABAg,"Сабит агамыз кыздарды жек коретин еркектин сортынан болды гой. Калай тойга комек бермей, тойга келмей уйинде отыр? Тунгыш тойы, кудалары. Минези ит деп естиген едик, сол рас екен гой. Кыздары мен араласпай омир суру 😢недеген надандык.",neg,low,kk,qJu2aMg3eqE,36,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.463392,True,frozen_training,,
UgxnERHtTe9aixu7Sxt4AaABAg,0:55 коззидың жүрісііі 😏😏🔥 qozzy owns the stage frrr 😎😎,pos,high,kk,D8OIXhnbyHA,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.638576,False,outside_frozen_training,,
UgyofP5N2RYeKpVY3Ol4AaABAg,Жандарим сол бахытлы твхтлы болындар бул дунья о дунья манги бирге болындар🎉🎉🎉❤❤❤,pos,med,kk,wl2h15adbwc,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.582507,True,outside_frozen_training,,
Ugx78oNjJ_rOQkd_hw54AaABAg,Тауржан Айгулды эмиратка апарып журдигой сойтып курткангой,neu,low,kk,MaH33Iduxv8,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.418537,True,frozen_training,,
UgyKfvcPKUN0WpTHxSt4AaABAg,🥹🥹🥹 блиннн так мило козиме жас кеп кетты гой 41:50💔💔🥹🥹,pos,high,kk,5ug3TfxJAaU,8,enriched,human,reviewer_A,,,pos,0.434913,True,human_holdout,,
UgwamjR7Ttt5GmJV-A14AaABAg,36:13 те сырт жактан кандай дауыстар шыкты?,neu,mono,kk,2wWPO3hyJjU,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.60726,False,frozen_training,,
Ugy9b4PW-t23YJD6Qvp4AaABAg,Шизаға қарағанда мына шығарылым күшті көңілді өтіпті. Осылай отыру керек ко ❤,pos,low,kk,04cSPQ9lS-A,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.810004,False,frozen_training,,
UgzaIpn971C2BkG86bd4AaABAg,"Жаным Ансаган, ози сондай жап жаксы, барлык видеолар с твоим участием калдырмай корем 👍.",pos,med,kk,P8cPGHIjM7o,13,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.706234,False,frozen_training,,
UgycXVR29rR1v88hoZJ4AaABAg,Приколдары да интеллигентно болса ғо) қонақтардың алдында мен ұялып тұрмын,pos,mono,kk,Vn1h6kpGx9M,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.537042,True,frozen_training,,
UgzoSWMd3AFCAyYcwD94AaABAg,Осы составтағы Актерлармен тағы киносы болса екен тосамыз👍🏻👍🏻👍🏻,pos,mono,kk,uV2A8LvBSVw,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.701876,False,outside_frozen_training,,
Ugy8QllqjjVVI4CPVEd4AaABAg,"Сперва что-то было пресно, а потом как закрутило! Спасибо за приятный и веселый вечер!",pos,mono,ru,M6Rk9zsIgds,15,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.916806,False,frozen_training,,
Ugxt2HGm9WZMiDZlL4p4AaABAg,"Өте керемет сұхбат,қазіргі заманымыздың батыр қызы , аман болсын!",pos,mono,kk,Q-e6H8FJXD0,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.879131,False,frozen_training,,
UgxFOnWELPAHDTitv9V4AaABAg,Есет Азамат Нурсултан сильно Уважаю ❤❤❤ Респект Из КАРАКАЛПАКСТАНЕ ❤❤❤,pos,med,ru,PpgbM5bGg9o,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.807298,False,outside_frozen_training,,
UgymoSe6rbaxS600YnJ4AaABAg,"Я начал смотреть этот подкаст и когда досмотрел, узнал что у меня братишка Marble, выиграл какой то турнир местный в Дубае, буквально вчера) Ребятам респект за выпуск) Much love)",pos,mono,ru,QNuaCOqkHJU,29,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.893652,False,outside_frozen_training,,
Ugw6C03ZAu9tVMz-yHF4AaABAg,менін нагашы атам дукен устаган кісі болган сол бір куні көрші ауылга баруга атпен кетіп бара жатканда бузылган ескі тамнын касынан өте бере кызыл көйлек киген екі кызды көреді кулкісі сынгырлап есік алдында кіріп шыгып жургенін.содан атам ә мына бәтшагарлар мына жерде журсіндерме деп токтамай өтіп кеткенго.егер токтасам аузым кисайып жын урар еді деген екен .анам айтып отырады.,neg,mono,kk,FoD3kTwy4JI,60,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.371755,True,outside_frozen_training,,
UgzZ_xGEpJjajwagVkl4AaABAg,Керемет уй расында берилсе комент ушин мен оте ризамын канша комент калдырсамда😢,neg,low,kk,kyd10xWQSbc,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.393924,True,frozen_training,,
UgwxwnuD3IuWp5VighB4AaABAg,"Капец приятно смотреть и восхищаться. Буйырсын, жугысты болсын🥰❤️",pos,med,ru,Z97s1aUS3LM,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.930126,False,frozen_training,,
UgysJPHjDdTbB1P0MvN4AaABAg,Жаксы кирисип сауда жасаса кутылар бари болады омирде барлыгы болады,neu,med,kk,MaH33Iduxv8,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.552009,True,frozen_training,,
UgyFkK3g8aHyMRNNK2p4AaABAg,"Оказалось Данияр верующий, открытый и любящий парень. Ақ жол, бауырым! Тек алға! Газ!🫂❤️🇰🇿🙌🏼",pos,high,kk,nKIj3_e_mjM,13,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.876317,False,frozen_training,,
Ugwmc3befWx3lSQIKMB4AaABAg,Нуржан агадан угли Алу керек семья сын тастаган жок айелине адал екен балаларын уйлендирип молодец нагрыз угли тутатын адам,neg,low,kk,EhBTTNjO3Kc,19,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.368045,True,outside_frozen_training,,
UgyI-FjBkFMgV-FoB7R4AaABAg,ОКР - обсесивно кампульсивное растройство. Дұрыстамағанша тыным тапайды,neg,high,ru,Va2EsJSjRoM,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.484775,True,frozen_training,,
Ugwz37l31bBTioFPR4Z4AaABAg,Келинин тури биркызыктайгой. Баласы симпатичный,pos,med,kk,XxUKf7hcMy4,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.711825,False,frozen_training,,
Ugwyfa9wtvOUSNqcvNh4AaABAg,Служба защиты келинок точно нужна… и смех и грех(,neg,mono,ru,9pt1tWI1txM,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.900791,False,frozen_training,,
UgxLPVde6gu15XJKyzx4AaABAg,Мааа радной зор шыкты кайта кайта коргын келе береды ары карай тусыре бер токтама тек алга,neu,low,kk,HgnaaWHD_nk,16,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.413818,True,outside_frozen_training,,
UgzXKW6ScPxxjewbL9l4AaABAg,"Аңсағанға папасы туралы прикол көөөп болды,приколғо конечно,Аңсағанға тимейтін шығар но обидно😢Акесі тірі ма өзі тірі болса қарасай сенің ит тірлігің үшін балаңа кері әсері тиіп жатыр",neg,low,kk,a1cDRMDe83I,29,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.613941,False,outside_frozen_training,,
Ugw2ySowkxi2BoVi1Ql4AaABAg,"Рысбаланы тексеру керек, үйді туысқандарына әперді в основном, елдің ақшасына әкесіне ас берді, қосдайық қа келгенде, колхозница болып келген, соның арқасында халықтың сеніміне кіріп, ойына келгенін істеді",neu,low,kk,GXpR0akqJBQ,27,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.412903,True,frozen_training,,
Ugw9Z1Ak6Gmqswswssd4AaABAg,Худо раҳмату магфираташон гардонад. Хамдарди ба тамоми мардуми Қазоқистон.,neu,med,ru,uqcYSvEK0gY,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.43256,True,frozen_training,,
Ugycd0L43JAIlaEnpMp4AaABAg,Кинога антиреклама болып не истеп отсындар,neu,low,kk,uV2A8LvBSVw,6,enriched,human,reviewer_A,,,neu,0.515069,True,human_holdout,,
Ugw12uKu5FrapX0wPR54AaABAg,Бокболатты бул созди агызат созбен устаи алмаисын аратор го,neu,low,kk,z_qrzejWz8k,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.394583,True,outside_frozen_training,,
UgxTbbDBypp3WEB_vW94AaABAg,Үкіметтің көтін жалап медаль алған сорлы,neg,low,kk,-4hUqqm7pr0,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.675044,False,outside_frozen_training,,
UgzI3hgVnGgxiuNI6_14AaABAg,"Рахмет, Нуртас ага, сіз ғажап адамсыз, сіз менің балалық шағымсыз, бір демде қарап шықтым’",pos,low,kk,UWgvtJEPt5Y,14,enriched,human,reviewer_A,,,neu,0.390341,True,human_holdout,,
Ugwi95sn5B85j1m_KQ54AaABAg,Что за жк где нет паркинга?жк жас канат?😂,neg,low,ru,Z97s1aUS3LM,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.554318,True,frozen_training,,
UgwK3kzjnvZcQtHgEEd4AaABAg,Ертерек Жазира шықса екен деп өткізіп-өткізіп көрдім. Жігіттер өтее арзан әзілге күле бересіңдер. 😢 15 жасар подросток сияқтысыңдар. Үлкен кісіге қойып отырған сұрақтарың да ұят тіпті.,neg,low,kk,93GKnLcvqeE,25,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.429454,True,outside_frozen_training,,
Ugz_bEBcOHJJiWSGc5h4AaABAg,"У меня кстати возникали мысли о том что скоро молодых баб будут просто отдавать за мужиков с деньгами, типа ""доченька у тебя будет всё квартира, машина, не то что с этим Петькой одноклассником, будете в коммуналке с тараканами ютиться, любовь пройдёт..."" , а толстосум пару лямов кинет родителям, и не важно что он старше на 15 лет",neu,low,ru,i9znMTmqWMc,55,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.597655,True,frozen_training,,
UgyHa20Fqpe_7eLGJjZ4AaABAg,"Аллаһ өзі керемет жаратқан сұлулық әр қыз келіншекте бар , индивидум Назгуль ханымның табиғаты ерекше , образ рольді шынайы шындық жеткізеді көрерменімін, от басылы мықты актерлар ❤❤❤",pos,low,kk,cDewemM3MY4,24,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.663818,False,frozen_training,,
UgyuMEZm1Edp8zdikHB4AaABAg,Уберите маску эту сзади Расула на полке,neg,mono,ru,P7xE8HKkAlM,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.652837,False,outside_frozen_training,,
UgzbnYQNLw97_Vxj_NF4AaABAg,Оте керемет браз нарсе тусндым Алла разы болсын❤,pos,med,kk,cZmSUujnDK4,8,enriched,human,reviewer_A,,,pos,0.706717,False,human_holdout,,
UgzWLnK4y-zYellBjHR4AaABAg,"Падение с четвертого этажа (высота около 10–12 метров) часто приводит к тяжелым травмам или смерти, но есть много случаев выживания. Исход зависит от того, куда и как приземчился человек.Возможные последствияСмерть: Высота считается критической, велик риск летального исхода из-за разрывов внутренних органов или травм мозга.Тяжелые травмы: Переломы ног, рук, таза, позвоночника и черепно-мозговые травмы.Счастливый случай: Редко, но возможен исход с легкими ушибами, если падение смягчили сугроб, кусты или мягкий грунт.Если это реальная ситуация, срочно вызовите скорую помощь (по номерам 103 или 112). Нужна ли вам информация о первой помощи при падении с",neg,low,ru,zUa-Vh-75Hs,94,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.553927,True,frozen_training,,
UgxUrrD4DzR_quyPgid4AaABAg,Мен хакынар болом кинога тусем кошосуздарма,neu,high,kk,Ygk0glqHWTA,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.382548,True,outside_frozen_training,,
UgydgJDryS1Zml7C6-d4AaABAg,Нурмахан лишний сиякты приколдары отпейди,neg,low,kk,d8jzjZtcfi0,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.813129,False,frozen_training,,
UgwHPnNgfMuLYhWq52t4AaABAg,"Прекрасные отношения ене и келін. Очень воспитанная семья. Дом шикарный все обдуманно до мелачей. Даже с обслуживающим персаналом уважительно обращаются. Обычно келін не хотят жить с енешками, а тут наоборот я очень рада за вашу семья. Здоровья и счастья вашей семье.💐💐💐",pos,low,ru,9gouqsMUGZE,41,enriched,human,reviewer_A,,,pos,0.906368,False,human_holdout,,
Ugwit8ztiZ577XGd54J4AaABAg,Ще ще деген окончание коспасаныз оте керемет болар еди,neu,high,ru,Kp02J2lblkI,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.415895,True,outside_frozen_training,,
UgzLlZQ0I3GGr5YCG1B4AaABAg,"вот этот гул барханский, видимо наши принесли эти дуделки",neg,mono,ru,qZwu-uXyKH8,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.516841,True,outside_frozen_training,,
UgwMiLe3W4zZLJsPfvV4AaABAg,"Потолок, Мадияр ағамыздың қазақтың даналығы жайлы айтқаны өте ғибратты болды . Алла разы болсын!",pos,mono,kk,Rq5cVjsg2KY,13,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.734708,False,outside_frozen_training,,
UgyGY-4B_BgtDq_pIYt4AaABAg,37:57 минут а бляяя тышып жбердм зачем так😂,neu,med,kk,OQYZFM8F5_4,7,enriched,human,reviewer_A,,,neu,0.405819,True,human_holdout,,
Ugw2wAAu7CuVNz2BeGN4AaABAg,Ведущий пожалуйста әңгіме айтылып жатқан кезде до конца тыңдашңызшы өтініш. Прикол қыстырып іртпи.,neg,med,kk,P7xE8HKkAlM,13,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.484437,True,outside_frozen_training,,
Ugyhn2SnzJJ5DSdGEmZ4AaABAg,Талант жігіттердің екінші аты 😊👍🏻 керемет,pos,mono,kk,Ygk0glqHWTA,5,enriched,human,reviewer_A,,,pos,0.888586,False,human_holdout,,
UgwBmAcQnJPfjERyAIp4AaABAg,Аллахым озун кешир мени саган наалыган болсом,neu,med,ru,h63Ah2haLbg,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.372212,True,frozen_training,,
Ugx2PtFtlo_dfYdXFOp4AaABAg,Сойлегыш болсан Баян Максаткызынын уйыне барганда сойлемедынба. Аузына кум куйылып Бай болгасын кайда не коярынды не сойлерынды былми быр жагымпазданып кеттынго сол кезде. Акшамен сыйласатын омыр болды гой,neg,low,kk,jl75iLGqagU,28,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.368347,True,outside_frozen_training,,
Ugzlc3Lqtf04tQuZFf14AaABAg,"Обожаююю🥹❤️🫂келгендеріне рахмет,табыс тілеймін",pos,low,kk,NnRW4-oSF48,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.823499,False,frozen_training,,
Ugxmx4UNbvbP1k5_iZJ4AaABAg,Марат аға ютубының парольын есіне түсірді 😂🎉🎉🎉,pos,low,kk,59uAGYe58TE,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.472647,True,frozen_training,,
UgzP8Q8tlEoMefdyYI94AaABAg,Менго энергеничный достарым арасында чотам😂😅,neu,med,kk,lF8WjnpGM14,5,enriched,human,reviewer_A,,,neu,0.423174,True,human_holdout,,
Ugwcuocwp7aw-k1Z8wd4AaABAg,Үшеуі де күшті айтты 👍👏 но мен Жансаяның фанатымын 😉,pos,low,kk,9fCCz8ugVqs,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.809839,False,outside_frozen_training,,
UgxhNjbB69z-Y_coJIR4AaABAg,"Назарбаевтын нагыз озин суретеп кетти гой , уры назарбаев барин саты барин шет елге сатып кетти халыктын каргысын ата бабанын каргысын жибермесин жерин саткандарды елин кайыршы кылгандарды Аллах жазаларын берсин !!!",neg,low,kk,gn1H0kaYKX0,29,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.399197,True,frozen_training,,
UgzW2rfc9lLrYbXuq994AaABAg,Жаным ❤ абууу адемы болып турсын,pos,mono,kk,D8OIXhnbyHA,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.698193,False,outside_frozen_training,,
UgxSbaANjIlRFeTAkIt4AaABAg,"сәлеметсіз бе? шығарасыз ба? түске аян береді деген рас ангіме. мен түсімде кейбір нәрселерді көремін. туысқан әпкем қайтыс боларда жылан куадады бізді. и апкем кетті. папам шахтада құламай тұрып, мен түсімде папаның белін дәу қара жылан қысып буындырып жатыр екен. и папам құлап белін сындырды. және бір әпкем екіқабат екенін түсімде көрдім. тоже жылан да жүрді қасында. и абайлап жүрсін деп ойландым да қойды. но баласын туғанда баланың денсаулығы не то болды. арасында болады ондайлар. және соңғы көргенім тоже бір әпкем қайтыс болды. естідік. бардық. и уйге кайтып келіп ұйқтағанда түсімде сол әпкем атпен артынан қарамай шауып кетті. мен боспын деп. неге қарамады деп ойласам аварияда басы шашылып кеткен. содан ба деп ойладым. менде сондайлар болады. түс көргім келмейді сол үшін. и мен біреумен ұрысқанда менікі дұрыс емес болса мен бастырыламын. ал ана екінші адамдікі дұрыс болмаса оған бірнәрсе болады. сол туралы айтсаңыздар",neu,low,kk,ivM-hWJ47eM,143,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.473921,True,frozen_training,,
UgzOQhsw-UbBcvxaZ-54AaABAg,Один травит второй лечит деген комбо екеуі🤣🤣 Дәл Мәке мен Кеша сияқты😌😅,neu,high,kk,NnRW4-oSF48,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.532219,True,frozen_training,,
UgyH8-gZ4F1YbBifdct4AaABAg,Гала Дархан Нуреке одной тоже приколдар. Данчо хорош,pos,med,kk,L9DIuJaBAmM,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.578431,True,frozen_training,,
UgywgGUwEqyRABW534t4AaABAg,Бляяя какую чушь несут... собрали недалёких зрителей и типа смешат.,neg,low,ru,76M5I0WzoaI,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.720124,False,frozen_training,,
UgyT-EFXgpep7LRIKmN4AaABAg,"Так хочется послушать Айман, но юрист перебивает и рассказывает свою историю.",neg,low,ru,1EO8eGv-ugw,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.745107,False,frozen_training,,
UgycGs1cRRnhFulKOUh4AaABAg,Джиги жалпы әзіл жақсы силайм барғо ✊🏻 а так көкені сәл күтіп сөйлесеңдер четко кетушеды,pos,med,kk,93GKnLcvqeE,14,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.486351,True,outside_frozen_training,,
UgxG2kB3zaj8yfckQMF4AaABAg,"Когда умный и богаты можно и нужно рано жениться, иметь семью: жену и детей. К 40 годам уже будет Ата и Аже молодые.",neu,low,ru,urAwRRfvCi0,22,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.557318,True,frozen_training,,
UgxhcVgRYKc30eybOeZ4AaABAg,"Марат , Еркебұлан қолдауларыңыз не деген керемет😍😍😍👍🏻",pos,mono,kk,uMjQdiHwm74,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.761107,False,frozen_training,,
Ugwo_DCYg7pByqZXcIJ4AaABAg,"Красавчиктер оте тапкыр азилдер, бастары истейтин казахтын дарынды улдары",pos,med,kk,Ygk0glqHWTA,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.393708,True,outside_frozen_training,,
UgyMS1RIXOV7FWA3UZx4AaABAg,"Очень классный подкаст Айсауле 👍 имея двух маленьких детей и выглядеть так шикарно не всем дано.. Сома очень сильная девочка, восхищаюсь этими девочками👍👍",pos,low,ru,8mfvCIWLhmY,22,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.930086,False,outside_frozen_training,,
UgxC9z-FP9s5onCq8g54AaABAg,Сіз неге кітап оқымайсыз дегені қалай болды осы сұхбат алатын қыз біртүрлі,neg,mono,kk,cDewemM3MY4,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.518368,True,frozen_training,,
UgyeFkmOSXrxTpwJWzd4AaABAg,"О дүниені көріп, қайта оралған Айғанымның бұл дүниеде аяқталмаған ісі, өзіндік миссиясы бар! Сізді Алла қолдап, екі дүниенің бақытын нәсіп етсін! Сіз мықтысыз! Жанар ханым Батыр қызға арналған подкастыңыз керемет болды. Көріп отырып тәубемізге келіп, шүкірлігіміз артып, көзімізге жас үйірілді. Айғанымның мықты энергетикасы мен өмірге деген құштарлығы, күресуі керемет мотивация болды. Алланың берген денсаулығынан асқан нығмет жоқ қой білген адамға. Аман болыңыз🙏",pos,low,kk,SyOU3EVzr20,62,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.590078,True,outside_frozen_training,,
UgxANUu0RGIOfLa6FCt4AaABAg,"Классное выступление! Много ржачных моментов😅. Хотя я как тот ..,с голубыми волосами.. ну сами знаете..😅",pos,mono,ru,mBKoIFzTV5U,15,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.739416,False,frozen_training,,
UgzpINPnllGIZaHN7zh4AaABAg,Стиль Таза Казакстанды киып салыныздаршы машинада тындайтын күшті кетіп жатыр 🎉❤❤❤🙏🏻🙏🏻🙏🏻🙏🏻🙏🏻🙏🏻🙏🏻🙏🏻,pos,low,kk,5ug3TfxJAaU,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.639428,False,outside_frozen_training,,
Ugw3eSW3Mfen5bpaxmR4AaABAg,Кемрмет❤❤лесбек❤❤коз❤жок❤нужан❤❤❤л❤❤❤алматы❤❤кутем❤❤❤ллл❤❤ннн,neu,med,ru,EhBTTNjO3Kc,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.42438,True,outside_frozen_training,,
UgzEMk9v9KjBZR-1PxF4AaABAg,Интелегентно қу деп бұны айтпайды.Сендердікі тәлпіштік,neg,mono,kk,8LWlsgNR98M,7,enriched,human,reviewer_A,,,neg,0.419071,True,human_holdout,,
Ugz19cNPyhTPSu6fU9h4AaABAg,"13:34 ""мен студент болып жүргенде инстаграм, ештеңе жоқ тек айна ғана бар"" 😂😂🤣",neu,med,kk,Vn1h6kpGx9M,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.590149,True,frozen_training,,
Ugx7tth7mAFRoAqFHQR4AaABAg,"В начале было «Шок Ирины Кайратовны» и это было интересно. + стали они музыку писать, это тоже интересно. Но блин, все же не хватает старого контента ❤",pos,mono,ru,tiCpRMTarzk,25,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.818521,False,frozen_training,,
UgyVkX6OG4stJ_ThJkB4AaABAg,Алматынын табигатына коз тоймас расында керемет уйде уйден табигатка видда бари керемет,neu,low,kk,f0Dw2xg3jmk,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.415996,True,frozen_training,,
Ugz2DIKvWVbxwjbHg5x4AaABAg,Турысбек - Өте дурыс ! Сізбен келісемің!! Екі жүзді!!,pos,mono,kk,z_qrzejWz8k,7,enriched,human,reviewer_A,,,pos,0.480929,True,human_holdout,,
UgxTZRYQ6koPa5DcupZ4AaABAg,"Қазақ тілінде подкаст түсірсеңіздер орысша қосудың не қажеті бар…“имына” дегені мүлдем жараспайды, қазақша әдемілеп жеткізсе болар еді, бұл әйел кім???",neg,mono,kk,Kp02J2lblkI,21,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.476286,True,outside_frozen_training,,
Ugzqv5jneNYRrnKUQTl4AaABAg,1:55:15 за штурвалом отырм жұмыста Airbus 321neo-да 😂,neu,high,ru,-4hUqqm7pr0,7,enriched,human,reviewer_A,,,neu,0.770112,False,human_holdout,,
Ugz4_ht6acnLh-BvP2l4AaABAg,Дәстүр әнгиме емес. Тренинг от коуча болды гой😂,neu,high,kk,m6Qxcd9kK1I,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.62465,False,outside_frozen_training,,
Ugx7fK22h5clJJ7KsqF4AaABAg,"мистика ху..я ""акикат"" ен коркынышты",neu,med,ru,KUMQdU6zpAQ,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.418811,True,outside_frozen_training,,
UgxeGQPaCS1F0keYwSl4AaABAg,"Дизлайк не из за гостя это подкаст осуждения они не раскрыли проблему просто судили гостя анализа или раскрытия проблемы вообще не было в ""подкасте"" ...",neu,mono,ru,4L47drxDTsI,24,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.534782,True,frozen_training,,
UgwfIUeMMF8w7P3R0wB4AaABAg,аты дастур бырак орсша солиды ито казактар аснавном,neu,med,kk,GVyoPzYmA8M,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.44984,True,frozen_training,,
Ugw5WnC05_GBYZf9CL14AaABAg,3жыл осундай болдум😢денем каты оруду. Рукыя кооп окутуп арен озума келдим,neu,med,kk,LzlGnOkySdo,12,enriched,human,reviewer_A,,,neg,0.413874,True,human_holdout,,
UgzqX6sH_mWDM1PLzHt4AaABAg,Круто было бы если выступали в одежде с акцентом на казахский стиль. Вы были бы самыми лучшими из лучших. Нағыз ұлт жанашыры екеніңді түрлеріңе қарап ақ айтар едік. Сахнадағы орындауларың өлеңдерің супер. Просто киім және стиль де қазақша фантазировать етуге болады. Қазір қазақша стиль модада. Әр түрлі қылып жасауға болады 👏🙌🙌,pos,high,kk,D3C8Yckcaa8,50,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.588289,True,frozen_training,,
UgxxsPewvBVA9pSIGaR4AaABAg,Адам сиякты сойлесеш Президент тылын жутып койдын ба.,neg,mono,kk,_f_JBYcG3SY,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.520228,True,outside_frozen_training,,
UgwVrvVigxs87Qil6ih4AaABAg,Реально тонкий и хороший юмор 🎉🎉🎉 салам из Бишкека,pos,low,ru,9pt1tWI1txM,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.915212,False,frozen_training,,
UgwdrzMIZ9xpaZQPfPB4AaABAg,"Данчо составтын душасы, конакпен косып калган ушеуин кулдиреды гой! Гала и Дархан составтын стильы, лицосы гой! Нурмахан составтын уюты гой, салмакты, жигиттерды басып, калган ушеуине адеми пас берир отырады❤️ молодцы!",pos,high,ru,M3b8vaVQvMU,30,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.597998,True,outside_frozen_training,,
UgxnIlBsROG7VS29yhN4AaABAg,"Как жаль маму 😢Такая красивая, грамотная женщина 😢Қызынын жаны жәннәттә болсын 😢Алла сабыр берсін. Әділдік орын алсын .",neg,high,kk,IkNUGh17_yA,17,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.885642,False,frozen_training,,
UgwRUNeIb0AbW6ls8ZR4AaABAg,"Я желаю Диасу здоровья и счастья ! Мне ,69 лет , сондыктан сынак Берген , Аман бол балам !",pos,high,ru,tA0lDlE2PWc,14,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.567105,True,frozen_training,,
Ugy9I6h2OtKn8BmTGKJ4AaABAg,"хочется отметить как она возвышает Ерболата, не понтами типа он такой он сякой, а именно красиво возвышает, абыройын, енсесің көтеріп! 😍Очень теплые, искренние слова!",pos,med,ru,8mfvCIWLhmY,24,enriched,human,reviewer_A,,,pos,0.861187,False,human_holdout,,
Ugw8r2oItJWdGn6BEM14AaABAg,Өй фаризаға тисе беретін нес еркебұлан,neg,mono,kk,JKvxig4cZjw,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.427461,True,outside_frozen_training,,
UgxR4UapdrbwHXDs4XF4AaABAg,"Ои есек сен просто касяк шектин, и аушып каиф устадын болды!",neg,high,kk,d_a4gOV4BLw,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.47677,True,frozen_training,,
UgzLIqPazE2IpQcwCFt4AaABAg,Ема мынау выпуск реально от болды чем шизамен,neg,high,kk,04cSPQ9lS-A,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.441905,True,frozen_training,,
UgxINsW10N3bmdyiJzt4AaABAg,"Бейбіт менын уйыме келші ипотеканы калай алдым,канша толеймын айына. Ремонтка канша кредит алдым,мебельщиктар калай лактырды барын айтайын Пжл или вы ниже Аль Фараби не приезжаете в гости🌝",neu,med,kk,jl75iLGqagU,29,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.479501,True,outside_frozen_training,,
UgwcP76756fb0BF-Rht4AaABAg,Мә неге менде ана звук ойнап кетті мыйымда Сегодня или завтра деп айтканда рекламада. Мем барго сегодня или завтра паразам деген,neu,med,kk,LvypS01UNs8,21,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.552461,True,frozen_training,,
UgzU5C_l0OG641kwVJB4AaABAg,Лакур лакур деген сайын лағад екен дб енді шақырмаңдарш сайқымазақты жүргізуші қылып,neg,low,kk,f7v0hwkt-e0,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.378086,True,frozen_training,,
UgynsOu_zxt9mPqTsK14AaABAg,2 ки Онбаган какпас отырган уакытта Казак елинде жаксылык кутпендер 😮.,neu,low,ru,IT31RA_xfPw,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.371522,True,frozen_training,,
UgwHSOZltkQs1g6oPLp4AaABAg,"Ратбек вообще қарама қарсы тарапты мүлдем тыңдай алмайды ғой. Жүргізуші тоже, ужссс",neg,med,kk,GVyoPzYmA8M,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.586279,True,frozen_training,,
Ugz_PY7eW2wiAKoEwN94AaABAg,"Аллам шипасын берсин,аягынызга турып кетуинизге тилекиеспин",neu,mono,kk,h63Ah2haLbg,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.371411,True,frozen_training,,
UgyE1aFXt-iiF71OV154AaABAg,Қуат дегенге қуа бермеңдер жігіттер тұрғызу аймаласу сипау деген не әңгіме,neg,mono,kk,L9DIuJaBAmM,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.415416,True,frozen_training,,
UgzTx3F1LnV5Lr7HT7N4AaABAg,Жанымм Жансая такая комфортная.Стендапты жалгыз озы жогары деңгейде алып шыкты гой. Реально корып отырып демаласын ❤️❤️😍😍😍,pos,med,kk,HzMW4T_EHG0,16,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.82665,False,frozen_training,,
UgxwBwu_V5yYQuJJjjJ4AaABAg,Фу свадьбу на пенсионные умершей жены,neg,mono,ru,3Xql0Z3kPFI,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.463694,True,frozen_training,,
Ugz-JtcFu2l1tfLhwYh4AaABAg,"Что самое удивительное они не вызвали чувство зависти и.т.д. а наобарот искренно порадовалась за их семью. Очень приятные, гармоничные, счастливые, образованные, простые без понтов ЛЮДИ. Так хотелось попасть туда вживую увидеть и позднакомиться. Желаю всем иметь такую же счасливую семью и красивый дом как у Алагузовых!!!😘🥰😍",pos,mono,ru,kuo9BY2AF3g,48,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.874781,False,frozen_training,,
UgwxGJuPt9ihLxcxGpd4AaABAg,"Жауапты жігіт. Ер-азаматтың бәрі өз жауапкершілігін осылай сезінсе, қаншама отбасы сақталар еді",neu,mono,kk,yEVF-sMq9g0,13,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.450149,True,outside_frozen_training,,
UgzJnw2UtAZtsYEt04R4AaABAg,Как можно остааить такому мужу ребенка.Забрать отдать маме Мадины.И сын и мать черти.,neg,low,ru,NUBQCjm3Oxc,15,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.615391,False,outside_frozen_training,,
Ugyo0p-uhDMzs60JqVd4AaABAg,"14 жыл балаларының анасын осылай жынды қылу енді сұмдық, Тұрсынбекке байкот, басқа әйел тапса кету керек еді, ең қиыны жынды қылу ғой, денсаулығын ойламай ма, қайта мықты екен, жүрегіңді ойла Мөлдір, денсаулық болмаса бәрі бекер болып қалады",neg,low,kk,k1yAokNZFtk,36,enriched,human,reviewer_A,,,neg,0.414784,True,human_holdout,,
UgzM39IrMdjZVqod-eR4AaABAg,Тұқымың өскір деп ұрсатын атам,neu,mono,kk,M3b8vaVQvMU,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.394515,True,outside_frozen_training,,
Ugx9OCzfq1maw4VQ6Xh4AaABAg,когам озин озгертпей Аллах онын жагдайын озгертпейди деген болып турго Куаныштын ангимеси.,neu,low,kk,Z1nEDQRR8IQ,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.430003,True,frozen_training,,
UgxC45ibTGJwiIFIsgt4AaABAg,Аты бар заты жоқ мемлекет халық болдық қой не шығарып не ондирип жатырмыз жалғыз плассмас картадан басқа мақтанып көрсетеримиз жок буындар. Алматының апортымен. Қазақстанның алтын астыгымен мақтану шедик казир еш нәрсемен мақтана алмайтын болдық өзге елге пазор болып жатқан жерлеримиз жетерли казир тек мақтаншақтық пен мақтанып журмиз,neu,low,kk,EGeakUBW_Aw,47,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.397285,True,frozen_training,,
UgzsIBj3uE_dWWPgMo54AaABAg,"Жаксы, жарайды, Мереке, Кутты болсын, Умочка моя!!!❤❤❤",pos,med,kk,mBKoIFzTV5U,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.908789,False,frozen_training,,
UgyDOYsjTRYHl6sfeZV4AaABAg,Каракалпакстаннан салем фанатынызман бахтлы тахтлы даулетти ауметли семья болып журеберин,pos,med,kk,wl2h15adbwc,10,enriched,human,reviewer_A,,,neu,0.430627,True,human_holdout,,
UgwwdF95rG9wo6KZB5R4AaABAg,"Менің атам мен апам бар жасы 87 ге келді Аллаға шүкір ,екеуі бір бірімен әдемі күліп ұрсысып тисіп қалжыңдасып отырады әлі күнге дейін, менің анам келіні ,ана айтады екуініздің ұрсысып отырғандарыныздың өзі әдемі жарасып отыр деп , сол құсап екеуін қандай жарасымды ,әдемі жұп сындар, әйел мен күйеу болу деген бір саты төмендікте емес ,ең бастысы бір бірінді проста тындау керек, барі жарасып отыр. Ұл қыздарын көп болсын!. Ажырамандар.",neu,low,kk,yEVF-sMq9g0,67,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.419858,True,outside_frozen_training,,
UgyKcKYDSBCdsLbPd114AaABAg,Через экран бизде Эльхам аганы в живую корсек коркамыз😅 озимизде отырма деп,neu,high,ru,B9FV_r7LZKQ,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.43016,True,frozen_training,,
Ugx1NKvr16XNAvRqL2x4AaABAg,5 Республикани бирлаштириб 1 муштга айлантирадиган бу Қозоқистон. Олга,pos,high,ru,aD1ybj4f0bA,7,enriched,human,reviewer_A,,,neu,0.470654,True,human_holdout,,
UgzyMckH4q6lTRnxO_94AaABAg,қарақалпақстан нөкиске кел брат фанаттарын күтіп тур сені,neu,mono,kk,y5X8BQ5Jw7c,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.501391,True,frozen_training,,
UgzwAVCne4futbGH7hN4AaABAg,"Кай район ? Кандай квартира, точно жаза салындар а то мен Уй алганда сол квартираны сатып алып коймайын😅",neu,high,kk,f7v0hwkt-e0,17,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.440535,True,frozen_training,,
Ugypc-t-6aQaAPLAWT94AaABAg,Ужас мыналар қалай қалай жүргізеді Еркебулан үшін көрдім ведущий лар низкий интелект тындау невозможно,neg,med,kk,LMzpJ6T0DL8,14,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.820424,False,outside_frozen_training,,
Ugw7cirXUWf4ybfnhMt4AaABAg,На твоëм фоне — остальные это декор!,pos,mono,ru,BB6kwOzoVXo,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.49459,True,frozen_training,,
UgwGo946iSg3anQd_054AaABAg,"Көз тимесін екеуіне Мықты жұп,жарасымдыБақытты болсын қазақтың нағыз мәдениетті ,білімді жаствры",pos,mono,kk,wl2h15adbwc,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.622914,False,outside_frozen_training,,
Ugz096KkPY217UHV3eN4AaABAg,"Ребята, так Эркебулан сам спел песню? Или он просто роль сыграл?",neu,mono,ru,cp5Cq8y6aUo,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.763346,False,outside_frozen_training,,
UgwhwXdwqRXkegOeaHB4AaABAg,"Карина такая искренняя, милая, жаным бақытты бол кіммен болсаң да ❤",pos,high,kk,yEVF-sMq9g0,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.874915,False,outside_frozen_training,,
UgxweQVuQhnqU7cxccJ4AaABAg,Бұл қыздұрыс айтып отыр Назарбайлар биліктен кеткен жоқ! Билік зомбиге айналды??!,neg,mono,kk,IT31RA_xfPw,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.6485,False,frozen_training,,
Ugyd2kunVbecNd9N89J4AaABAg,Абай похож на Гарри Поттер!😂,neu,high,kk,QNuaCOqkHJU,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.489567,True,outside_frozen_training,,
UgxVQ2EdqXA-7YfHV9R4AaABAg,"Қандай Ашық қыз,Керемет қыз,Аузын ашса жүрегі көрініп тұр,Жолың ашық болсын🙏🏻",pos,mono,kk,heBbNw2ZO0w,13,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.756355,False,outside_frozen_training,,
UgyZWpJxlBuQVBAVDFh4AaABAg,Там из всех светлые это дизайнер и сам Алибеков,neu,mono,ru,oElIf8JI7tQ,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.621702,False,frozen_training,,
UgwbIQ72-FZ-rUspXEB4AaABAg,"Ата енемен тұру не многим так везет! Менің ене была собственником сына! Сын должен был только ей и принадлежать ей! Келіннің артын аңдып , алтындарына дейін ұрлап комнатасына спокойно кіріп іш киімдерін ақтаратын енеден не күтесің! Надан адамдардан !",neg,med,kk,1EO8eGv-ugw,37,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.389084,True,frozen_training,,
Ugwc54mlWjYq5a5-QjZ4AaABAg,"Канат ассалам магалейкум!!!Пожалуйста позовите солиста с Гетто Догс ,которого слушают сейчас во всем СНГ),а ведь он начинал помоему с нулевых,оочень хотелось бы его к вам😊",pos,low,ru,MYMYJbOMBnk,28,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.465507,True,frozen_training,,
Ugx8x-JbAoEjRjf-Po54AaABAg,Бос соз арзан кулки .Нурлан ага келгенине окинип калган шыгар.,neg,low,ru,Vn1h6kpGx9M,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.420769,True,frozen_training,,
Ugyeu-ww0LkGQvAn_uZ4AaABAg,Мадам инста дива дейды ма 😂,pos,med,ru,8fDPF2SKBxM,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.50428,True,frozen_training,,
Ugy6zrX6bycsFWdwcnJ4AaABAg,Молодецы ребята адеми отты Папасы вообще жарды,neg,high,ru,a1cDRMDe83I,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.38199,True,outside_frozen_training,,
UgzkMnU4CuiuPwBao_t4AaABAg,Ой Алибек барт денеси квадрат,neu,med,kk,f0Dw2xg3jmk,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.503038,True,frozen_training,,
UgyDrxf-OyPydjKD1MJ4AaABAg,"Оте керемет жан екен.Акылы коркине Сай. Зарина туралы олай айтпаныздаршы грех на душу не надо.Ол кыз ози биледи,ози жауап бередиго если ондай жагдай болса.",pos,med,kk,H7WYMAHIOTE,27,enriched,human,reviewer_A,,,neu,0.374257,True,human_holdout,,
Ugz5H-UBp8OrCLnlTEt4AaABAg,осындай көңілді адамдар шақырып тұрыңыздаршы,neg,mono,kk,NnRW4-oSF48,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.537921,True,frozen_training,,
Ugx8CGd8dxZRKBqDnVx4AaABAg,"Назарбаевга ризамын , токалгып казак кыздарын алган! Ал казир бастыктардын аелдери коккоздер, жане токалдар ак кулактар! Сонда баллалары к им боп осет!? Биреунен де естигем жокпын- МЕН КАЗАК пын! Мама русская , папа ( аке де емес!) казак( казак та емес.)🎉 17:06",neu,low,kk,xzeLdYzW9-s,38,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.4048,True,frozen_training,,
UgxbRfN1QkfgZ8Wpg9x4AaABAg,"Габа қандай трек айтшы, пох тыңлайм шщ😅",pos,high,kk,R1K99ibjwRY,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.414149,True,frozen_training,,
Ugzvled0KYu9Uc8uwYp4AaABAg,Сұхбат битпесе екен дедимгой❤❤❤. Керемет Сұхбат болды,pos,mono,kk,_qj0KYXzoNo,7,enriched,human,reviewer_A,,,pos,0.695577,False,human_holdout,,
UgxBHVeRqYUn_10DeXB4AaABAg,"Неге 3 те біздің үйде де 3 те басталады сондай нарселер, қазір до такой степень ұйықтайтын дари ишемін түнде.",neu,med,kk,TdwUfSnjbn4,17,enriched,human,reviewer_A,,,neu,0.418968,True,human_holdout,,
UgycuEdfSJ4DxXYjC7l4AaABAg,Кажетта апай может. Откроем. Сбор. На. Закрепление границы. .Шекараны окыту керек. .счет асыныздаршы. Журналист кыздар отиниш .Бул ойнайтын зат емес 😢,neg,med,ru,gn1H0kaYKX0,20,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.472438,True,frozen_training,,
UgxHEWly2pywAMC-Mit4AaABAg,А че каждый шутка сайын лайк қоюға болмайды😂🔥,neu,high,ru,LMzpJ6T0DL8,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.503296,True,outside_frozen_training,,
UgxvZT_CLqYxGS74LGZ4AaABAg,Ваш контент не интересен. Потому что под мефом будет вся страна.,neg,mono,ru,EPuHmFo_ip4,11,enriched,human,reviewer_A,,,neu,0.543245,True,human_holdout,,
UgzxowDnZFbe41-ein14AaABAg,Аябай мыкты кыз экен өмүрүң узун болсун жумуш умду токтотуп койуп уктум кандай аянычтуу,pos,high,kk,SyOU3EVzr20,14,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.640642,False,outside_frozen_training,,
UgztuSJaskeBHS0a0f94AaABAg,Лифта мама турып Гала кайда 😂😂😂,neu,med,kk,93GKnLcvqeE,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.591492,True,outside_frozen_training,,
UgyoBdtGqJHn0812GqR4AaABAg,Начал Нан! А потом Пинчук! В акимате работает 30 лет ! Построил себе торговые центры в Семее и Павлодаре! Вор! 😢😢😢,neg,mono,ru,sGB3P0vlLpY,18,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.433076,True,frozen_training,,
Ugy8_DJl1ON4CkM-I-x4AaABAg,Что за ересь про джинов и промытые мозги верой. И это еще прикрывается это типа он эрудирован :(,neg,low,ru,Z1nEDQRR8IQ,17,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.914596,False,frozen_training,,
UgwsdJObelnaN8NZmKt4AaABAg,"Абрашит мырза кеше гана Бизнес Психологиясы тренингте сізден офлайн сабакта оте коптеген керекті дуниелер уйрендік!!! Рахмет ,саттілік,подкасттарда да",neu,med,kk,ofOExoa06_Y,19,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.402761,True,outside_frozen_training,,
Ugzmtwdal7ckNqJ3el14AaABAg,"На деньги народные ничего не жалко для себя купить деді ғой, чуть что налоги платим деп осылар өмiрлерi мiндет сияқты және осыларда ғана непонятно қандай келiн бар, дайынға үйренген ұл мақау қатыны, тб!",neg,high,kk,9gouqsMUGZE,33,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.45335,True,outside_frozen_training,,
Ugzd1fwVJaJxCGaaaXJ4AaABAg,какая ты мудрая ❤ Алла жар болсын!!!,pos,high,ru,8mfvCIWLhmY,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.917548,False,outside_frozen_training,,
Ugwr6hUDiRBvd6id4X94AaABAg,"Урганго ,кулаганнан ондай болмайды . Кайта гематоманы сразу алганго ,айтпесе комага кетип калатын еды .",neg,med,ru,k1yAokNZFtk,13,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.412035,True,outside_frozen_training,,
UgySvW7LtyVuOfjpb2p4AaABAg,"Тоакев кету керек...барин булдирди...Путиннин астына кирди абден..оз халкын кырып 2022 де ботен елдин аскеримен, енди ресеи фсб толып отыр парламетте...барн озгерть керек...бул таза саткндык..орсытар авторитет емец биз ушин...ссср кезинде истеген иттиктери жетеди.саткндардь турмеьге отыргызп казактын намсть азамат...ры басккру керек",neg,med,kk,_f_JBYcG3SY,47,enriched,human,reviewer_A,,,neg,0.394786,True,human_holdout,,
UgxyAzTB8E-00sr_sbx4AaABAg,Ана тесты калай тапсырса болады Жека аиткан ?,neu,mono,kk,l7sLh2WJAtg,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.706713,False,outside_frozen_training,,
UgyfxGUEo74WpXiCr2B4AaABAg,"келинка Сабина кино в маган унамайды,бирак наша казаша, кз ландиядпгы Сабина катты унайтын ,помню ждали ,олип коретинбиз ,сондагы Сабинага жыртылып отырып кулетинбиз ,Вообще Нуртас Адамбацдын кинолары мыкты,особенно Аким, Сильбаевамен тускен кино тоже есте каларлык,Нуртас мыкты режисер,кайтадан орала а екен экранга🙌 Нуртас мы любим вас скучаем ,сизде барлыгы жаксы болып кетсе екен,",neu,med,kk,UWgvtJEPt5Y,55,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.423358,True,outside_frozen_training,,
Ugyn0b5pKQYWQpW_4uZ4AaABAg,печенье жендерш алдында тұрған общение печенье болад 😅,neg,high,kk,FoD3kTwy4JI,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.454507,True,outside_frozen_training,,
UgyIz3Cith_8VLDvCc54AaABAg,"Руслан молодец, Аллага шукир осындай азаматтын барына",pos,med,ru,1Mg7trENuNg,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.7732,False,outside_frozen_training,,
Ugy0kahSuS7ZHTgqdCh4AaABAg,"Алла күйеуіңе разы болсын! Шынында нағыз ЕР АЗАМАТ екен. Екеуің бірге қол ұстасып, мәңгі өмір сүріңдерші! Аяғыңның жағдайы да оңынан шешіліп, жеңілдігін берсін Алла! Мойыма, БАТЫР ҚЫЗ",pos,mono,kk,SyOU3EVzr20,27,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.589323,True,outside_frozen_training,,
UgyAi7rqL1vo5_Hub0V4AaABAg,"Осы Жансаяны баяғы 2015 ж бастап көремін. Неге сонша вайндары родной десем, өзіміздің шығыстан екен. Дидар Екеуі саналы отбасы. Нағыз ер, сценариймен көмектеседі. Екеуі жалға алып тұрды, кейін баспаналы болды, қызды болғанына куә болып қуанып, тамашалап келеміз. Аллаһ тіл-көзден сақтасын. Жансаяның айтқысы келгені ер адамды басы емес. Қыз баласын қорламау, бағалау, тең көру, ұлдарға дұрыс тәрбие беру деген мәселені қозғады. Керемет. Жылап та, күліп те көрдік.",neu,low,kk,HzMW4T_EHG0,66,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.475729,True,frozen_training,,
UgzjjeJhA9PTYcwhk4p4AaABAg,"Серавно этому парню нет оправдание,мог бы просто ждать годовщину жену ,это же элемантарно уважение покойной жене ,аруағын сылай керек еді ғой",pos,med,ru,3Xql0Z3kPFI,22,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.407409,True,frozen_training,,
Ugz4f922T-Albl00Sqd4AaABAg,Жыйырма жетиде дейби мынча жаш корунот бала,neu,high,kk,3zzoM4e5qsk,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.439894,True,frozen_training,,
Ugy18AfedOuLvWLzv1J4AaABAg,"Чел за камерой никто и звать его никак СИСТЕМА ВИНОВНА, камеры все есть видео тоже укрывают ,если он родственник хоть в 4 колене или друг друга его друга знакомого то все на мази.УБИЛИ, и помните, пока все вы будете волноваться о расовой идентичности, вас, двулапым, будут уничтожать независимо от нации, придется либо проснуться, либо...",neg,mono,ru,AJzBPa1nK0A,54,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.83795,False,frozen_training,,
UgxWFD4vN_jRDBa7nrp4AaABAg,Акерке даусы керемет жанды дауыста казак эстрадасынын отирик аншысымактарынан лучшее 90% нен лучше,pos,med,kk,KBx4KZAbC0A,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.691119,False,outside_frozen_training,,
Ugw5Vrz_lq031W9v10B4AaABAg,Очень красивая семейная пара ❤❤❤любви и процветания вам🫶🏻🫶🏻🫶🏻🫶🏻🫶🏻,pos,mono,ru,Ojshj5Ada10,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.929703,False,frozen_training,,
Ugyd44ZbbHN2fpBTvU14AaABAg,"Я где-то слышала хороший афоризм: ""Коль есть разум - мы сами фортуна"". Это, конечно, истина безусловная, но частичная. Мы - лишь часть фортуны, а она - капризная дама. Хочу сказать, что Амиру очень повезло с Зульфией. За ее трудолюбие созданного уюта, за ее благополучие и достаток, которые все мы видим здесь. Всякая женщина должна быть Евой, умеющей создать рай вокруг себя. Желаю дому вашему: Коль весточку - то добрую, Коль дерево - плодовое, Коль дочку - то красивую, Коль сына - то могучего, Коль друга - друга верного!",pos,mono,ru,R8oVrPHmDMg,81,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.545964,True,outside_frozen_training,,
Ugx6nSbrNG2dc2iCExp4AaABAg,"жасанды ақсүйектілікпен болатын интерьвю күтіп едім фонға қосатын , болмай қалды ойлағаным)))",neu,low,kk,xPu4YE8U5-c,11,enriched,human,reviewer_A,,,neu,0.441425,True,human_holdout,,
Ugw1_ZGa40bPEC6_NPt4AaABAg,"Какой умный Куаныш, восхищаюсь 👏 Үлкен белестерді бағындыр, жарайсың 🫶",pos,high,ru,Z1nEDQRR8IQ,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.923379,False,frozen_training,,
Ugwl3161Inr8n2DjpIt4AaABAg,"Оте акылды,устамды,онерли азамат👍Дин туралы оте дурыс айтты,оразада ауыз ашкан сон барине рухсат,асиресе жыныстык катынаска да деп,ол кунани ким котереди?айели карсы болсада дегенине жетсе😮Динди бузып жатырганы оте дурыс!Байдалы бидин айтканын кагазга коширип алдым,кайталай тындап😮Аншилердин бари осылай жауап бере алмайды,оте ойын,пикирин кен,терен оймен жеткизе алады екен.Мыкты!Онеринизди Алла котерсин🤲🤲🤲",neu,low,kk,EGeakUBW_Aw,62,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.377622,True,frozen_training,,
UgxG_gCbv_372qXNRtt4AaABAg,Мен сага негызы уксаймын сенын фонатынмын сены шын омырде коргым келеды,neu,med,kk,B-8dY4bLU8A,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.425586,True,outside_frozen_training,,
UgwBLczhRtrlbMphhkd4AaABAg,Миди ашытып жибереди екен очень шумно и беталды шаят,neu,high,kk,WlD1k76N_bU,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.380819,True,frozen_training,,
UgyxXSxOr5E9kCzpWLV4AaABAg,Неге дарк тан өзінін мысалы кинонын атын сұрап жатқан кезде дарк тан сұрамай өтіп жатр,neu,mono,kk,D8OIXhnbyHA,15,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.463446,True,outside_frozen_training,,
Ugyn5yWiIdO6knlWQEh4AaABAg,"Аиым красавица , воспитанная прекрасными родителями! Все благодаря ей.чувствуется.!😍👍👍👍",pos,low,ru,dCCNmla8a7Y,9,enriched,human,reviewer_A,,,pos,0.931208,False,human_holdout,,
Ugxm8bxa7wBcva3hSat4AaABAg,"Насчет трансгендеров еще понятно, ко когда она чувствует себя то она, то он, то они, это, по-моему, уже дурь",neg,mono,ru,HU_DDDWK0jc,20,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.699416,False,frozen_training,,
Ugz1EcoM3EEx0AwH29Z4AaABAg,Ильхам акаға канал ашып берсеңдер күшті болар еді😊,pos,mono,kk,cmJWdsSY27M,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.546256,True,frozen_training,,
UgyKvo-c4axkH_TPprl4AaABAg,"Так и знала :Казахстан и казахи зорошие,Росия и русск е плохие !По поводу на.ора в армию -брехня!На.ор иде равный.Айран лазит,вынюхивает.Не журналисты это,а настраивают народы друг на друга !!",neg,low,ru,TYDA3lpqLfg,35,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.879249,False,frozen_training,,
UgwWvo82SLg9U2lacHJ4AaABAg,Пайгамбарлар жаман аурумен ауырмаган дедигой Ерлан устаз именно Курт тусип аурган деген жери отирик деди Кабылбек устазда,neg,med,kk,5wDnYZaEvIQ,17,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.492136,True,frozen_training,,
Ugwm_JhUhzE5SyQ6yMN4AaABAg,Неге нормально ангиме айтып отырса каям жеп созди болип отырсындар асиресе бас киым киып отырган 2 жигит. Кусандар да дурыс азил айтып кусандаршы Бл9д,neg,med,kk,Vn1h6kpGx9M,24,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.414366,True,frozen_training,,
UgywGocM748OpBBWDJt4AaABAg,"Почему трое детей?! Надо много детей, есть же возможность их содержать и дать им хорошее образование.",neu,mono,ru,f0Dw2xg3jmk,16,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.404589,True,frozen_training,,
UgzAHXkzNaLqkvtMoBh4AaABAg,ЕМИН МАЛАДЕЧ. НЕМАЛИКИ ГОРОД..АГЫЛЫ АДАМЛАР ЙАРАДЫРЛАР. .СИБРИЗ БАКЫНЫН КРАСИВА ШАХРИ ОЛАР. ПАКА ЯНЕ ВИДИЛ КАГДА ДЕНГИ БУДЕТ ПАЙДУ ТУДА.❤😂😂😂,pos,med,ru,J7td6jni4vM,20,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.476697,True,frozen_training,,
Ugxgk7ZSS8QyzU_66oR4AaABAg,"Рахмет за настроение, отдельно Эльмирам😂😂",pos,med,ru,76M5I0WzoaI,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.613396,False,frozen_training,,
Ugycj54ldsNiLFCwDmZ4AaABAg,МВД сами их услугами пользуются😂😂😂,neu,low,ru,mUh62DzcU_Q,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.548478,True,outside_frozen_training,,
Ugwc3TSbBzRG2c3n4xd4AaABAg,"Алдик,футбол туралы айтканын таза кореалмаушылык болды,мен Алматылыкпын бирак Ертис Кайраттын денгейынде котерилип ойнап жатса колдайтын едим",neg,mono,kk,91FWcOzit7o,18,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.403944,True,frozen_training,,
UgzSQsP7BaPKysy_Txp4AaABAg,"Наше государство уважало свободу совести и вероисповедания , на этой позиции и остаётся ! Госорганы были лояльны и к хиджабам в школе и к прочему... Но нужно быть слепыми , чтобы не понимать разницу между политическим, радикальным исламизмом и исламом, как духовной практикой и вероисповеданием! Наше государство пострадало в январе-2022 года- исламисты сожгли пять городов на юге страны , в том числе и колыбель Независимости Казахстана город Алматы! Пошатнулась , но удержалась наша государственность! Ата-бабаң аңсаған тәуелсіздікке енді жетіп , енді дамыған мемлекет боламыз дегенде, осы хиджаб мәселесенің керегі не? Қай сасқандарың бұл? Исламисттердің көздегені Хоросан халифат ... Өркениетті Қазақ елі оларды қызықтырмайды. Үкімет өзінің Концепциясын шығарды, бағытын анықтады - Яссави тариқат және зайырлы қоғам! Біздің балаларымыз математик, технократ болуы керек!!! Бұндайларды шақырғанша , академик Асқарды Жүмаділдаевты шақырып , сөйлетіңдер , өтініш. Жетпіске келген Асқар ағамыз осы леволиберал , қыртпа Кукаларға қарағанда , жаңашыл, білім мен ғылымға сүйеніп жолды сілтейді жастарға ! Қазақ жаппай технократ елге айналуы тиіс!!!",neu,high,kk,p8OPy9mn54w,145,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.526752,True,frozen_training,,
UgxFCSRyySXKoVwvGdp4AaABAg,Асекеңды шақырмаңдарш не срёзный адам,neg,med,kk,cmJWdsSY27M,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.676366,False,frozen_training,,
Ugwq-k0bYhusyi057G94AaABAg,Феруза срочна планета ауыстыру кереа😂😂,neu,med,ru,JKvxig4cZjw,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.521181,True,outside_frozen_training,,
UgzSd9KnUnbbOAbGsO54AaABAg,"Марғұлан ағаның келгенінің өзі подарка болды. Түүүууу керемет сұқбат болды, рахмет Ағалар!",pos,low,kk,cZmSUujnDK4,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.849901,False,outside_frozen_training,,
Ugy88tyJXyt11UJy0PN4AaABAg,"Снуп Дог өлен айтып , сен вертолётпен келіп,қолына ірі пит буль ит ұстап түссен тема болады .",neu,med,kk,-4hUqqm7pr0,16,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.44437,True,outside_frozen_training,,
UgzvknKyqVRBq7jwF3V4AaABAg,"Найнти уан уан лав, керемет сөздер айтып жатыр мач лаввв🥰🥰🥰",pos,med,kk,D3C8Yckcaa8,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.741753,False,frozen_training,,
UgyR65BS_j-uLYQMmwx4AaABAg,Деля сурагына жауап таба алмай жур гой😂 уже 3 выпуск🤣,neu,med,kk,f7v0hwkt-e0,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.38698,True,frozen_training,,
UgwOlLNX3zjPgQndGOh4AaABAg,Калифариниянын шашы фык фык етип кущти эффект берип тур историяны айтватканда 😂😂😂,neu,low,kk,0gvUhWSjcg0,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.416283,True,frozen_training,,
UgzoFWuuhg1Ir8Eb5oV4AaABAg,Айгуль оте бакытты айел. Оте сауатты актриса болыпты. Тек бакытты айел осылай омир суреди.,pos,low,kk,XxUKf7hcMy4,14,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.426098,True,frozen_training,,
Ugwx5uwCbL4ppKhOwFF4AaABAg,"Өзін өзі жоғалтпаған жігіт! Көзқарасы өзгерген, адамдығын сақтап қалған..Жолың ашық болсын, Диас! Выпуск, который должны посмотреть наша молодежь и их родители! Преподал урок многим... Ведущим, рақмет! Но, хочу сказать, что Диас в отличие от вас не использовал матерные слова, несмотря и вопреки...",pos,med,ru,tA0lDlE2PWc,43,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.501191,True,frozen_training,,
UgwFCcilRWCMFtwONV14AaABAg,"Жаным Аека ❤❤❤честная,трудолюбивая,заботливая, любимая наша Аека ❤❤❤",pos,med,ru,_qj0KYXzoNo,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.818769,False,outside_frozen_training,,
UgzJEqTTPbo3JG_1Y_l4AaABAg,Керемет квартира ия..12этажда екі этажды хата,neu,high,kk,mk_Hh4THd_U,7,enriched,human,reviewer_A,,,neu,0.798447,False,human_holdout,,
UgzXzRIGcN1ADxGs6KZ4AaABAg,Х деген римски 10гой айфонХ ол айфон 10,neu,high,ru,nGyMAPSZATI,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.85643,False,frozen_training,,
Ugw3beW6PwZdVkJpO_94AaABAg,Міне нағыз үміт күтетін азаматтар. Осындай замандастар болғаны керемет! Можно их ещё раз пригласить,pos,high,kk,q9DPrptVi7s,14,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.802956,False,frozen_training,,
UgwomrCbGOqo_CkNfTB4AaABAg,"Никаких поучительных уроков не вынес. Не сожалеет о дружбе с террористом. Не сожалеет что покуривал. Такое впечатление, что воля что неволя.",neg,mono,ru,tA0lDlE2PWc,21,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.817435,False,frozen_training,,
Ugy6wrgKnwtrzMvcYCl4AaABAg,"Жанар ханым сізге рақмет, қонағыңыз мықты, зейін туралы сұхбатты күтеміз, бір сұрақ жалпы мидін этнос , ұлтқа байланысты ерекшіліктері болады ма?",neu,mono,kk,ofOExoa06_Y,20,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.454027,True,outside_frozen_training,,
UgxC17w6IIWqeWFMWyh4AaABAg,Наши Казахи топ😂👍👋🤝салам с 07,pos,low,ru,e8OQ7a13JVM,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.85047,False,frozen_training,,
UgzZPMQwlvGC6srJGct4AaABAg,"Уаууу,кушти болд шыгарма,маган катты унад Марат ага отинем 91 тобын шакырып койсаныз кушти кетед❤️‍🔥🔥",pos,low,kk,NnRW4-oSF48,15,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.404707,True,frozen_training,,
UgwJWSxli1YEVZuJAbZ4AaABAg,Туған қызына көмек бере алмаған инфатиль екен ғой фууу!,neg,low,kk,kfcntGCF6hI,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.664794,False,frozen_training,,
UgzEHAH68fjew0caQAZ4AaABAg,"Дудь: Алдик, что такое ""ойбой""? Алдияр: Ну это ""одағай сөздер"" Дудь: 🗿",neu,med,ru,skLvb0JCNJk,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.685902,False,frozen_training,,
UgytyqC08hCkkPZMHEB4AaABAg,"Күшті подкаст болды, душевный, семейный❤",pos,med,kk,MtWWvuqq7Eo,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.642581,False,frozen_training,,
UgxlXmui3xLHs72jg5Z4AaABAg,"Сонда аскынганша жаткызганба,осы быздын медицина кашан дамиды,",neu,low,kk,h63Ah2haLbg,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.41674,True,frozen_training,,
UgyJWWTownumaHcn5hJ4AaABAg,"Керемет🔥 Стэнд ап дегенді қарамайтын ем, бірақ, Жансая, жүрекке жеткіздіңіз. Мурашки по коже. Нет слов, одни эмоции. Представляю, что чувствовали те, кто был на концерте. Бұйырса, Ақтөбеге келгеніңізде барамын, Алла қаласа. Рахмет!",pos,high,kk,HzMW4T_EHG0,32,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.638553,False,frozen_training,,
UgysYz2TwM0xeSbQMnd4AaABAg,Жастар бакытты болсын кудалык мын жылдык болсын 🤲❤❤❤,pos,mono,kk,qJu2aMg3eqE,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.769816,False,frozen_training,,
UgyaWLO5lJbrI1dq9xN4AaABAg,"Очень рад, тем что именно вы начали записывать подкаст. Впервые с вами познакомился на подкасте у Олжаса Бейла с «Занамиужевыехали» и уже после посмотрел ваши док. Фильмы. И знаете любимый фильм из всех ваших это именно “gap year” с Ержаном. И все происходит так что первое с вами знакомство мое было через подкаст и был влюблен в фильм с Ержаном. Поэтому очень люблю ваш подкаст с любимым документалистом и с любимым персонажем! Удачи и процветания вам❤️",pos,low,ru,8_KaCscwLnk,76,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.830441,False,frozen_training,,
Ugya-yWHLNDGXIoK5O14AaABAg,Айшолпан үшін тик токка шыққан сайын қайта қайта көрем,neu,mono,kk,b2SowuDp9B8,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.503431,True,frozen_training,,
UgwHeruX_8Dc5IUfptl4AaABAg,Яя және компьютерлік техника ууу мен я так понимаю және и,skip,high,kk,D8OIXhnbyHA,11,enriched,human,reviewer_A,,,neu,0.585859,True,excluded,human_skip,
Ugw8ki2nbZQMlscTgZB4AaABAg,"Келіні жақсы, тід көзден аман болсын",pos,mono,kk,XxUKf7hcMy4,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.47743,True,frozen_training,,
Ugxm8R3xeCO8Jio4OQh4AaABAg,Ма Ша Аллах1’ какая прекрасная аура у этого брата 😍 очень приятно его слушать и смотреть 🫂 дай Аллах1 тебе здоровья и долгих лет жизни’ чтоб ты был здоров счастлив ❤️,pos,low,ru,sbXYf7LnI7U,28,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.91018,False,outside_frozen_training,,
Ugx85f5VkpdO5--jF8F4AaABAg,Жигиттер сендердики не осы Шымкент Тараз деп болип Бари бир казактын баласы го 🤦‍♂️ негизи озим Шымкенттен боламын Кайта Тишонга уважение корсетип откандарына рахмет айтсандаршы!,neg,low,kk,Htmm1iD3yM4,24,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.518503,True,outside_frozen_training,,
Ugw6ewj9fFImEl3BXX54AaABAg,"Мы должны нашей молодежь в школе говорить о мощных армиях инужно говорить о наших батырах то,сен огорчена вашимы разговорами это прямой сабоьаж давайте большедуиать о реалиях иговорить онаших детях С добротой изпботой в сен вместе ине надо себя показывать экспертом Алла колдасын кого вы в эфир приглашает не выносите сор из избы",neu,low,ru,0LLTVBsC56M,53,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.452248,True,outside_frozen_training,,
Ugw2_m9age4J7DVkCKp4AaABAg,"вообще ничего не понятно, какое было в итоге заключение-причина смерти??? травмы на фоне падения или чего? было ли изнасилование? дальше, ни при самостоятельном прыжке, ни при принудительном сбрасывании девушка не могла оказаться сбоку балкона, значит ее вынесли и положили, но тупанули и положили слишком далеко для того, что бы подумать, что сама прыгнула",neg,mono,ru,W7y5gO4upmg,54,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.751922,False,frozen_training,,
UgyTM1WqiOFdv3XyAIh4AaABAg,"Когда то в начале отношений мой муж притащил ,,камасутру,,моя маман обнаружила под матрасом.потом камасутра исчезла,я даже полистать не успела.догадываюсь кто взял,но для чего?папа уже с нами не жил.😂",neu,low,ru,SDw56YBq7kI,34,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.496339,True,frozen_training,,
UgxUg4n53nFwwfGCxvp4AaABAg,Мерей молодец барлыгы жинакы таза😊,pos,low,kk,jl75iLGqagU,5,enriched,human,reviewer_A,,,pos,0.806699,False,human_holdout,,
UgxzT0eDmdm7-HzToRN4AaABAg,1 емес 2 емес НАДОЕЛО УЖЕ НАЗИМ болмайтын шуткаларымен,neg,high,kk,OQYZFM8F5_4,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.507803,True,outside_frozen_training,,
UgyfDlHjTN3_IcB5jLd4AaABAg,"Галада тіл бар еді я, Сырда қалып кетті ма? Әлде ғашықтың тілі , тілсіз тіл ма😅",neu,low,kk,93GKnLcvqeE,15,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.60334,False,outside_frozen_training,,
UgzsV5heK2O8Qcz1CHt4AaABAg,Марат ты караш краш боп тур го.,pos,low,kk,JKvxig4cZjw,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.474798,True,outside_frozen_training,,
Ugz_qRJCfqgxZKeQk-l4AaABAg,От души кулип алдым😅😅 Айшолпан жарайсын❤❤❤,pos,med,kk,b2SowuDp9B8,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.856677,False,frozen_training,,
Ugw-BCuEiAtynlklBid4AaABAg,Сэй мо Шамалғаннан баа? Базар жоқ. Қайсысы станция или село?,neu,high,kk,R1K99ibjwRY,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.580326,True,frozen_training,,
UgwVaBHbQK75BT7BBU54AaABAg,Тишоннан мынадай күтпедім. Жарды мықты👍,pos,mono,kk,Htmm1iD3yM4,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.682592,False,outside_frozen_training,,
UgxuDDT21LvZuezLnRZ4AaABAg,"1:11 Воспитала изменника. Вот так живи с мамой мужа, все для него, а он то ли бросил Айым, то ли развились они что там у них случилось точно не знаю. Но оч жаль.",neg,mono,ru,dCCNmla8a7Y,32,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.851612,False,outside_frozen_training,,
Ugz6QdSuIXBMQuxza6J4AaABAg,Здраствуйте Ансаган мы бы хотели организовать тур концерт по России деп ангимени жибере салсам калай?,neu,med,ru,y5X8BQ5Jw7c,15,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.723903,False,frozen_training,,
UgwdgkQ5LiE13z790DZ4AaABAg,"Салам алейкум Ильхам! Просьба большая! У нас на заводе Казахстана. Живёт хороший парень, всё есть и семь и работы была . Но в один момент что случилось порезал себя и сейчас не выходит из дома и замкнулся в себе. Не могли бы вы помочь?",neg,low,ru,OQYZFM8F5_4,43,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.558676,True,outside_frozen_training,,
Ugz2STF6C_bQRDWD4-d4AaABAg,"Ой, меня тоже не забирали из садика и тоже воспитатель к себе забрала😂😂😂 А ещё как-то потеряли пока домой на санках везли😂😂😂",neu,low,ru,w25BBF43seo,23,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.525933,True,frozen_training,,
UgztmrcsuKxQ9fX6OQR4AaABAg,"Марат и Еркебулан были мужественные 😂а эти неженки ,соскалар",neg,low,ru,D8OIXhnbyHA,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.456723,True,outside_frozen_training,,
Ugx67f70HjKQm8Gjnr14AaABAg,Көлікті қатты айдайды екенсіз дейтін сұрақтың Саят үшін не қажеті бар еді?,neu,mono,kk,EGeakUBW_Aw,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.470902,True,frozen_training,,
UgwE4cGPka3gDDpQ2dp4AaABAg,Негізі жын шығаратын адам өте қауіпті адам оның баласы немесе немересіне тиседі,neg,mono,kk,f7v0hwkt-e0,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.881246,False,frozen_training,,
UgzueLBLfVu09jAPJQ94AaABAg,"Елдің алдына шығып осындай сөз айту дұрыс емес, Адилет уже отказался от статуса потерпевшего",neg,high,kk,3Xql0Z3kPFI,14,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.794267,False,frozen_training,,
UgzapCnjPjjqr8-6gGB4AaABAg,Ема жыртылып күлдім ема 🤣🤣🤣 Тоқтамай күлген шығарм,neg,mono,kk,59uAGYe58TE,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.364746,True,frozen_training,,
UgwP-3oE4krnKozU0iV4AaABAg,"Ассалам алейкум казак эли, Мергулан сейсенбай агабыздын тек гана орусча угат элек бул жолу Казакча болуптур бул деген абдан сонун азаматсынар ❤❤❤",pos,high,ru,cZmSUujnDK4,21,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.645037,False,outside_frozen_training,,
Ugw9Tn2QJc1yGcGuMLR4AaABAg,Аелдерди томен устайди былимды болмайди,neu,med,kk,YIZvaIFLZJo,5,enriched,human,reviewer_A,,,neu,0.429699,True,human_holdout,,
UgzFgkDZVmh3G3VSuYZ4AaABAg,Орыс ғой сөйлеуді қатырады😅 я про дизайнера😅,neu,high,kk,sTD-hZBRqt4,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.62754,False,outside_frozen_training,,
Ugy_pYCIR0bGtYJtA2N4AaABAg,марганцовка деген кличка барго ема ахахахах,neu,med,ru,ntlF0G7nJwE,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.573762,True,frozen_training,,
UgwJDEf3lmy7xnYhAqx4AaABAg,Осындай адамдардың алдында көзің сығырайып жалаң бас неге отырасың?! Әдемі ғып басыңа шарф салып отырғаның тәрбиеге келер еді Ер-азаматқа деген сыйластық кем немесе жоқ!,neg,low,kk,21dJoJPByZc,25,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.383896,True,frozen_training,,
UgxNzRaDnjxekv1p2pZ4AaABAg,Не болды басы бар аягы жок бы́рдене бастап арты жок ужасс😮,neu,med,kk,kfcntGCF6hI,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.497034,True,frozen_training,,
Ugx1AYLPrqITWrwkesZ4AaABAg,"Натворят делов на своде, потом в тюрьме становятся верующими. Котакбаксы йобанные",neg,mono,ru,ZS-wqjALctQ,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.726523,False,frozen_training,,
UgyOmAb87cVkKDpoTtN4AaABAg,"После того что произошло в тгк Ксюши на этой неделе, данное интервью смотрится совсем иначе, чем я предполагал, когда буду его смотреть. Юле, конечно, дизлайк за такой поступок, а Ксюше спасибо за то, что поступила профессионально и выложила подкаст, и я очень прошу тебя, моя любимая, не останавливай выпуск подкастов, да, ты говорила в своём глс что скорее всего после этого случая ты прекратишь и перенастроишь себя на что-то другое, но твои подкасты — самое лучшее и интересное что есть на ютубе для меня, ни один канал с подкастами я не смотрю с таким интересом, как у тебя. Твоя речь, умение раскрывать гостя, быть эмпатичной, не боясь своих эмоций — моя личная Римская империя ❤ Люблю тебя, мама Ксюша ❤, не сдавайся, мы с тобой маааяя хааароошшшая ❤",neu,low,ru,bbqFOD4s1MQ,124,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.435531,True,frozen_training,,
UgyIF2_QD2QNwNNIJz94AaABAg,Қызымның азабы маған коментарий жазғызды мені түркістаннан келген аман алып қалды гинекология бөлім меңгеруші мен бар дәрігерлер аман алып шықты неге мұңаасың десе мен өлем ғой десем сен қайта өмір бастайсын деп ешкім өліп жатқан жоққой деп мен аман қалдым астаналық дәрігерлерге тізе бүктім олар менің немеремдіде жүрегіне ота жасап аман алып қалды ұлттық біз тіріміз ❤❤❤жанар қызыи размет сұхбатка жан ұясы алламның қорғауында болат,neu,low,kk,SyOU3EVzr20,65,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.421548,True,outside_frozen_training,,
UgzXy8ih49htTyqmH2R4AaABAg,❤я мама троих дочерей❤❤❤у меня внуча❤в 19 лет тоже подверглась насилию...и прекрасно понимаю нарыв Натальи...это невозможно проговорить...я поддерживаю сопереживаю женщинам❤❤❤,pos,mono,ru,TDOUbNTKmU8,24,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.771329,False,frozen_training,,
Ugy6cgLprLq2X9ogbAF4AaABAg,Катты жаксы коремин Айкынды. Оте карапайым. Ен катты жаксы коретин аншим номер один❤,pos,med,ru,ywVUKL19F2I,13,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.680812,False,frozen_training,,
UgwiVWO5Ow9txhzbmeJ4AaABAg,"Спасибо, посмеялся с историй, местами возбудился.",pos,mono,ru,mUh62DzcU_Q,6,enriched,human,reviewer_A,,,pos,0.885098,False,human_holdout,,
Ugz8Ythye7qOBVzSLO94AaABAg,Кекс шоп Мерей заходи не робей 😂😂😂аахахахаххаххаха убил,neu,med,ru,Xd8zyaVfp0Y,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.435507,True,frozen_training,,
UgwuUhzq-pEzv58a0DF4AaABAg,Можете взять интервью у девелоперов Сенсата и Саба групп,neu,med,ru,iufdIidhOi8,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.86092,False,frozen_training,,
UgyZZ84GUmWyh0ElsPR4AaABAg,"Бокты жепсиндер, билгиш Казактын батырлары. Больше домыслов, искаженное восприятие и поверхностное понимание... Билетиндеринди айтындар. Баска адмнын шекарасын курметтеу керек, кимсиндер сендер биреуди сынайтын... Не киетинимизди не ишетинимизди айтындар тагы( Ореси биик сендер болсандар окиништи",neu,med,kk,q9DPrptVi7s,34,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.440365,True,frozen_training,,
UgxSQrRaTxtY3T04ZlV4AaABAg,"Қорыққанға қос көрінеді👐 Неге айта бересіңдер мұндай тақырыпты? Айта берген сайын көбее береді! Пісмелля деп жүре беріңдер қорықпай! Мен мән бермеймін, далалық жақта жұмыс жасаймын түнде тарсылдатса сүремді оқып жата берем, бір рет қоймай жатқан қасымнан тарсылдатып ""Әй кет, таңда ерте тұрамын, ұйқтайыншы!"" Деп айқайлап жібергем, қойды. Қорықпау керек! Арасында кейде дұрыстары болады, бір рет мен таңда шарбақтағы үйде жалғыз өзім киімімді өтектеп тұрғанмын, кіреберістегі есікті тарсылдатып ұрды, кім екен деп шықсам ешкім жоқ, аулаға қарасам - түтін бұрқыраған, тауық қораның төбесінде провод өртеніп, сол жерден рубильник сөндіріп шлангымен тез тез өшіре бастадып, даладан інім келіп бірге өшірдік. Соны мен тұра берсем, есікті біреу тарсылдатпаса тауық қора өртеніп бері қарай үйге келетін еді, бер жағында газ баллон - біттіғо шаруа онда... Сондықтан қорықпай, көп әңгімелемей дұрыс жүру керек, сонда кейде көмектеседі!",neu,low,kk,GVyoPzYmA8M,129,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.422739,True,frozen_training,,
Ugw1Au8Up1-f0wub-Jp4AaABAg,"3 номердеги Турганов таза агаш! Ордабасыдада косалкы курамда отырады, Шыкса сразу ошибка и гол жибереди! 1 труда Иртыш карсы канды ишкен, содан сон банкада отырады!",neu,high,ru,qZwu-uXyKH8,23,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.410462,True,outside_frozen_training,,
UgyB3Q3bz72edGiyWIF4AaABAg,"Бірнеше бағдарламада айтып жүр осы әңгімені, сосын жәй сөз емес іс жүзінде же бастамалары бар, 20 мың ту сатып алып стадионда керемет атмосфера жасағаны, Қазәлемі инстаграм парақшасын ашып , жүргізіп жатқаны осы айтылған идеяларға бастама деп білем. Сосын жігіттердің деңгейі төмен деп жазып жатқан ағайындармен мүлде келіспеймін, әңгімені күлкіге айналдыру олардың жұмыстары шығар, интеллекттері болмаса жайдарманда жетістікке жете алмас еді бұл азаматтар. Осы стильді қолданып көп шаруаны бітіруге болатынын біліп ашқан бағдарлама деп білемін, өйткені жастарға осы тілде тез кіреді. Деееп ойлайм",neu,low,kk,Vn1h6kpGx9M,80,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.463898,True,frozen_training,,
UgwV6ejx6s5OilTeJ-p4AaABAg,Кеша сенен конилим калды тым озинше болып калдын аттен,neu,mono,kk,PpgbM5bGg9o,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.388008,True,outside_frozen_training,,
UgxVRjt7cI2S6d5twKJ4AaABAg,"Я оказывается счастлива 😊 всю жизнь мечтала жить на юге☀️мечта сбылась❤ сейчас период благоустройства, уррааа, благодарю Вас 🫶",pos,low,ru,UrchHv-2lMo,17,enriched,human,reviewer_A,,,pos,0.903461,False,human_holdout,,
Ugwk0si1Bv77io6F4894AaABAg,Дархан ағаның образы мен ой өрісі Данияр ағаның әзілдері алып шықты ең қатты өткен выпуск болды😂😂😂,pos,low,kk,CbNVw0gBoeM,16,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.493592,True,frozen_training,,
UgzDwiu7Jy_9TRGjbwB4AaABAg,"Ведущий как дым көрмеген: “Вау, супер, классно, фантастика, обалдеть, кайф…”😅",pos,med,ru,mk_Hh4THd_U,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.919182,False,outside_frozen_training,,
UgyY-mT88LOGnl17C6V4AaABAg,Маскара мынау немереси гои.Аигыр екеш аигырда уирне шаппаиды..О тобете уят жоккои.Назарбаевта ..,neu,mono,kk,xzeLdYzW9-s,14,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.382773,True,frozen_training,,
UgznXuphbkuHtuA0oVp4AaABAg,"Мирас Калифорния Турар друзья, Мына екеуи лучше друзья деген тема гой 😂😂😂",neu,high,kk,bSSxPQEuSz0,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.490471,True,frozen_training,,
UgyOhBPi0T8tHEXG_bZ4AaABAg,"Сіңіліме қарап пышақ лақтырыпты байы, жұмысқа шығам десе 😭",neg,mono,kk,m6Qxcd9kK1I,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.568996,True,outside_frozen_training,,
Ugw1HxwkEW4zhk-t4Ix4AaABAg,"«Вот это уровень! Баян Алагузова и Турсенгали Алагузов — это уже не просто выпуск, это целая атмосфера ✨ Смотришь и понимаешь: настоящий уют — это не только интерьер, а люди, которые его создают ❤️ Хочется пересматривать и вдохновляться снова и снова!» Это не “По домам” — это по вдохновению прямо в сердце 🔥",pos,low,ru,kuo9BY2AF3g,47,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.769116,False,frozen_training,,
Ugwwyp5K_R7QJ-HP-UZ4AaABAg,То что надо была деген болды ғо осы бөлімі,neu,high,kk,Vn1h6kpGx9M,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.613779,False,frozen_training,,
UgwkEarZ7LsixGxSe1t4AaABAg,"Жаным Талгатта крашкой, баскаларга караганда сонын азили отед😊 ТАЛГАТ АЛГА",pos,med,ru,uMjQdiHwm74,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.506865,True,frozen_training,,
UgwA1n-G6mzBsmvb_gR4AaABAg,Дымнан корыкпайтын едым брак тунде коруге болмайды екене,neg,mono,kk,l7sLh2WJAtg,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.43627,True,outside_frozen_training,,
Ugwl4g4f9Ow_LvsmjiB4AaABAg,"Ожидала большего, на зашёл мне выпуск, с Мирасом был интересный выпуск, Аскар Лерасын айтып бастағанда ұнамады, енді ғана қазақ тіліне келіп жатыр ма десем",pos,med,kk,VD8ZePMUn-M,24,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.495146,True,outside_frozen_training,,
UgykmDDaRSUCL59gErd4AaABAg,"Я е*у, каждый минут сайын реклама тыкпадындарма",neg,med,ru,tiCpRMTarzk,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.605485,False,frozen_training,,
Ugy7aNdBkSfVRnbhm514AaABAg,"Моей маме за 70 лет...,мне ближе к 50 уже,спасибо ей что услышал про эту группу)),на полном серьёзе говорю,на казахском петь так круто✊🏽✊🏽✊🏽🇰🇿",pos,mono,ru,D3C8Yckcaa8,24,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.888411,False,frozen_training,,
UgxARo27EFhNySzruLd4AaABAg,Про енешку что расказала тура басына келеды. Руские воспитание . Бумеранг.,neg,med,ru,SDw56YBq7kI,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.532379,True,frozen_training,,
UgzEzNddHBEeefEf8p54AaABAg,"Одним словом Wow!!! Красивые , умные люди-казахстанцы. Я горжусь , что это моя страна , она так и осталась моей . 27 лет живу в Америке",pos,mono,ru,UrchHv-2lMo,22,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.912208,False,outside_frozen_training,,
Ugww0a5Hbt94RK0rB6J4AaABAg,"Юридически наоборот : россия , является колонией Казахстана ! Кенесары Хан , не сдался русским , а русский царь ,сдался живым , НО не признал ссср и не передал , по акту , право собственности РИ-- ссср ! Пора астану переименовать , в город АЛТЫН ОРДА , окончательно , иначе предатели : Гнус--токаев и амсултан назарбаев , могут развязать , гражданскую войну в Казахстане , как в Украине ! Попытка уже была : в Қанды Қаңтар Қырғыны ! Бекболат Т.С.",neg,low,ru,H7ovg9Ojgig,63,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.43786,True,frozen_training,,
UgyhHEcT0K0D60G0B2J4AaABAg,аскардын айткан досы значит ол Акжол болып турғой иа мен негізі бұл каналдын бар екенің вообще білмиді екем и бірде прост алдымнан шыгады қызығып карағам казір уже жатып алғамғо,neu,low,kk,d_a4gOV4BLw,29,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.456582,True,frozen_training,,
Ugyf6na3cKnx4dGawDl4AaABAg,Дания ага оте дурыс айтып отыр.Бул кисини жаксы танимын. Адал киси.,neg,med,kk,21dJoJPByZc,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.519219,True,frozen_training,,
Ugz5BB6RZ1KqRenffQF4AaABAg,"25 жас аралыгында, откат кету омирдин калаудун маңызы кетип жатканда не истеу керек",neu,med,kk,Y2T__fYAOIY,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.520544,True,outside_frozen_training,,
UgyT1f7Skev-1nrM2UN4AaABAg,"Провкационные вопросы у толстой интервьера, да и зачем на русском спрашивать. Бәрі қазаққой қазақша сұрап кейін аударып шығарса болатын еді",neg,high,kk,NUBQCjm3Oxc,20,enriched,human,reviewer_A,,,neg,0.549396,True,human_holdout,,
UgySaMOZRJLRb2OJ6cF4AaABAg,жаңа сезон қашан шығады? Уже по 3 кругу смотрим. Тездетіп шығарыңыздаршы плиз. Күтіп шаршап кеттік.,neu,med,kk,l7sLh2WJAtg,14,enriched,human,reviewer_A,,,neg,0.437784,True,human_holdout,,
UgwoneBWrWDYgzysM-N4AaABAg,оте акылды жигит ози тил козден сактасын осындай болу керек жигит нагыз казак БАУЫРЫМ ОКЫСАН ТОКТАМА!,neu,med,kk,-4hUqqm7pr0,16,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.389094,True,outside_frozen_training,,
Ugxq30q92KcJcOQ2vK14AaABAg,мыналарга кой деу керекко оздеримен оздери ажептеур ангмени боле бередиго оздери тусинбимекен,neu,mono,kk,LMzpJ6T0DL8,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.389763,True,outside_frozen_training,,
UgwVLhGZd6qr8Ccil4Z4AaABAg,Потолок болды. Найзағай. Керемет өтті. Особенно боксшы Еркебұланның ән айтқаны және тауығын жақсы көрген бала. Сол балапанды елемей кете ма деп қорқып едім. Бәрі мықты. Димаш Құдайберген шығып қала ма деп күттім.❤ Қайрат Тунтеков керемет❤,pos,low,kk,cp5Cq8y6aUo,35,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.723718,False,outside_frozen_training,,
UgwAdM_04g8GOeT0Btl4AaABAg,"Супер, если коротко,главное здоровье адам ивашим родным!!! 🎉🎉🎉",pos,low,ru,kyd10xWQSbc,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.909321,False,frozen_training,,
UgysF3ZQaPb-gADjJMx4AaABAg,Нурмахан саган ешкым айтпайма коя салшы деп. Честно брат коя салш,neg,high,kk,nGyMAPSZATI,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.440935,True,frozen_training,,
UgyOtzKJMoKMSXrdCR14AaABAg,Мляяя...я влюбился!!!Выходи за меня!!!❤❤❤ 💘💘💘,pos,low,ru,az4HMAEV2fs,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.8544,False,outside_frozen_training,,
Ugxg4F3kGVhyIb-OYxZ4AaABAg,Огонь😂😂😂 Неше күн кордим Семейден салем,pos,med,kk,d8jzjZtcfi0,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.405052,True,frozen_training,,
UgwwLE2Iss4derMNXLV4AaABAg,Инсульт алғам деген отти отти 😂😂😂,neg,med,ru,eJeKm7XwS3Y,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.573483,True,frozen_training,,
UgydxtUrQ_xVilaCwWZ4AaABAg,Действительно смешно да и вправду,pos,mono,ru,B-8dY4bLU8A,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.648764,False,outside_frozen_training,,
UgyIluDPo50hUtK_R194AaABAg,"""Сен ана психөлогты завязывай уже, елки-палки!"" 🤣🤣",pos,high,ru,VD8ZePMUn-M,7,enriched,human,reviewer_A,,,neg,0.443984,True,human_holdout,,
Ugzkr7zkpj_Th_a0Mqx4AaABAg,ёлгон узбекстон аввало халкига нисбатан сиёсатини яхши томонга узгвртирмас экан нафакат козолврга якинлашвмиз балки оркага бундандв бвттвр авхолга тущамиз,neu,med,ru,aD1ybj4f0bA,19,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.442535,True,outside_frozen_training,,
UgyzVvqIQlqvCUEb-0t4AaABAg,Хасбуналлох лаа илаха иллахува алайхи таваккалту вахува роббул Аршил ьазийм,neu,med,ru,IkNUGh17_yA,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.396198,True,frozen_training,,
UgwWEdb8qGCXWmz0zGB4AaABAg,Киімді жүргізуші(атын білмеймін өкінішке карай) көтере салганы дурыс еді одан кішірейіп калмайды сыйластықты білдіреді Нуржан өзі көтерді,neg,mono,kk,EhBTTNjO3Kc,18,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.541484,True,outside_frozen_training,,
Ugy_NOj8Rm2KsMBI14Z4AaABAg,Быреудын семьясын буздым деисынбе обал жок екен Саган. Быреуды жылатып жетысем дедынбе,neg,med,kk,LzlGnOkySdo,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.523479,True,outside_frozen_training,,
UgzB_yi9x2ObEydBBYl4AaABAg,"Мен 33 теги бойдак жигит.😅. 3 болмели жер уйде, оз болмемде тунги сагат 23:22 де тосекте шешинип тастап, тек турсимен жатырм подкаст корип. Турсиiм тоже клетчатый синий, с белыми полосками😂. Если честно еркек басыммен козге жас келди подкаст корип. Ардан красавчик бауырым, еш мунайма, керисинше куан Ержан мен Кана сиякты достарын барына.",pos,med,kk,kPv6Ic_6A9Y,49,enriched,human,reviewer_A,,,neu,0.377856,True,human_holdout,,
UgxWurK7t6g7ztePfTJ4AaABAg,Да уж это дунья . Изучайте Ислам букіл бақыттын бәрі Исламда,neg,high,ru,RlApaMZ08co,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.430852,True,frozen_training,,
UgyIaWEN6b-3hC_bTp94AaABAg,"Вроде всегда так стильно одевается и красится красиво. Тут как то не о чем, накрасилась не удачно, особенно тени нанесла слишком ярко. Либо камера так передает. И лицо накрасила так что, лицо кажется огромным, хотя Аека у себя на странице такая красивая, ухоженная, хорошо одевается.",neu,low,ru,_qj0KYXzoNo,45,enriched,human,reviewer_A,,,pos,0.6714,False,human_holdout,,
Ugzx1Anhn-Vgv8IT3U94AaABAg,Индира Расылхан ЖАРАТЫЛЫС РАББЫМ АЛЛА ДАН ӨМІР СЫЙЛЫҚ ТА ДЕНСАУЛЫҚ ТЫ БАҚ ДӘУЛЕТТІ БОЛҒАН АССТАҒИФИРРИЛЛАҺ СІЗ МОЙЫНДАМАҢЫЗ РАББЫМ АЛЛА ДАН ҚОЛДАУ ҚОРҒАН ПЕРІШТЕЛЕР ШЕРІУІ МЕН БОЛҒАН АЛЛАҺУ АКБАР АУМИН,neu,low,kk,LzlGnOkySdo,29,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.507577,True,outside_frozen_training,,
Ugy0XVYo8nIGBQA0okN4AaABAg,До нашей эры деген кино шыкты емеспа?,neu,high,kk,2wWPO3hyJjU,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.550226,True,frozen_training,,
UgxAjgtFxCn-2FrWV254AaABAg,После этого подкаста я считаю себя настолько тупым 😢,neg,mono,ru,Z1nEDQRR8IQ,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.926024,False,frozen_training,,
UgyyveUZaCyC26s_1Md4AaABAg,Диананын ози жигиттин артынан кобирек жугиргени коринип тур !,neg,high,ru,wl2h15adbwc,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.363451,True,outside_frozen_training,,
UgxCi_rvQc_oYA-jsBJ4AaABAg,"Онер кырандары,ористерин орге жугирсин",neu,med,kk,eJeKm7XwS3Y,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.563309,True,frozen_training,,
UgwEcJIMt3ydZSw5WHR4AaABAg,Осы уақытқа дейін көрген подкасттардың ішіндегі ең топ подкаст. Оны Алдиярдың сұрағының аздығынан және көрермен рубрикасының жоқтығынан байқауға болады. Кейбір шайып кететін қонақтардың артын рубрикамен жауып кетуші еді ))),pos,mono,kk,Rq5cVjsg2KY,28,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.511815,True,outside_frozen_training,,
UgzyZ_-XmG6wmw2vZ-Z4AaABAg,"нужно было кайсака в 91 году отпускать именно с тем с чем он пришел к русским - мешок блох и 2 горки сухого кизяка! От Павлодара до Верного русские города, земля русских казаков на которой кайсак пришлый. Казанбасы допрыгаются и русские города вернутся на родину в Россию. а кайсак вернется на родину предков откуда был выгнан Джунгарами в СУАР - китайскую уйгурию. Китайцы очень ждет возвращение кайсака, даже лагерей с заборами настроили для перевоспитания кайсака. Алга кайсак в каменный век, вы не достойны не одного подарка от русских.",neu,low,ru,di0-I7EPpUA,84,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.399267,True,frozen_training,,
UgzFgYGYgIW01FM-GJh4AaABAg,"Очень понравился выпуск! Узнала, какой прекрасный человек Данияр, не говоря уже о его таланте, о его работе! Рада, что Данияр очень тонкий и душевный человек,который пережил многое и, как он сам сказал в интервью, рано повзрослел, остался отзывчивым человеком! Спасибо ведущему! Он очень тактичный, переживающий за своего гостя человек, это чувствовалось через экран телефона!👍🏻👏👏👏❤️🙋🏻‍♀️💕😍",pos,low,ru,nKIj3_e_mjM,55,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.919695,False,frozen_training,,
UgywRJrk2MjW0xKKCsl4AaABAg,"Делай то, не знаю что деген ғой Халық кеңесі. Уақыт көрсетеді...",neu,med,kk,_f_JBYcG3SY,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.727788,False,outside_frozen_training,,
UgxUBm1pyFLrz7GO-it4AaABAg,"биздин адамдар осознанный емес, сол ушин курс сатып, акша истеп жур. Днище",neg,low,kk,wwhzswJvKvQ,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.507099,True,outside_frozen_training,,
UgzBpMZTw66hIsVEmdl4AaABAg,"Я, яяя все она сделала",neu,low,ru,qf-EDQr5W0w,5,enriched,human,reviewer_A,,,neu,0.577052,True,human_holdout,,
Ugw_NCqjrEej9wADXDJ4AaABAg,"Очень талантливые ребята, жастарымыз бәрі осындай болса за будущее не переживаю, молодцы ребята, так держать дерзайте❤❤❤",pos,med,ru,WjIMIRApBLY,16,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.895676,False,frozen_training,,
Ugx0uYoGmHZDJWvO8LF4AaABAg,Киноға қарағанда подкасттар қорқынышты болдығой хаахахахах😂,pos,low,kk,Rq5cVjsg2KY,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.390131,True,outside_frozen_training,,
UgzFSGgBnNqh-YSoxI94AaABAg,Ну наконецто дождались твой концерт🙏🙏🙏,pos,mono,ru,9pt1tWI1txM,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.862368,False,frozen_training,,
UgydiieUyJQOlyoCjGx4AaABAg,"Салам из Узбекистана. Турсунбек , я два раза уже вспотела от смеха ! Я вас в Ютубе смотрю и по КВН помню. Спасибо вам что на Русском ведёте концерт, спасибо , что вы есть ! за ваш Юмор !",pos,low,ru,B-8dY4bLU8A,34,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.84715,False,outside_frozen_training,,
Ugzn_iMuYuZjojbQzjt4AaABAg,Кун түн күшін салып жұмыс жасасын ұялмай пенсионер апаның ақшасын алып 25.000салды дейп отыр ұят мыналары халық өздерінің қарызын кредитін төлей алмай 2-3жұмыс жасап жүргенде ұялмай айтып отырғандарын қалай,neu,low,kk,MaH33Iduxv8,29,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.440799,True,frozen_training,,
UgyQqn1PcnYfPLk4Pqx4AaABAg,"То есть обсуждения своей матки на публике для взрослой женщины это нормально? Где и в в каком месте мы взрослые люди,РОДИТЕЛИ(пример подражания наших детей) свернули в не туда что обсуждения таких прям интимных моментов стало нормой? Это все могут увидеть или услышать её дети же. Может по этому муж съеб...лся от неё? Я бы не хотел жить с женой которая даже для заработка обсуждает свою матку в концертном зале на всеобщее обозрение.",neg,mono,ru,SDw56YBq7kI,75,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.571161,True,frozen_training,,
UgxRakyb5bz0xPKl5ul4AaABAg,За каждым успешным человеком мощный тыл! Агамызбен женгемыз 100 жасасын❤,pos,high,ru,Cmlbs-yLacU,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.747788,False,frozen_training,,
UgyZ3oqOgyA8Xufx-2l4AaABAg,28:10 Кананы корсетып жатырма созын болед дегенге😂,pos,med,kk,a1cDRMDe83I,6,enriched,human,reviewer_A,,,neu,0.406974,True,human_holdout,,
Ugy3_X4t0_m-1aN-X9B4AaABAg,1:17:57 мына жакта боп жаткан кандай отсылкалар? Жарты бет дегендер? Или просто догонять етип жатыр ма просто?,neu,med,kk,CbNVw0gBoeM,16,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.553585,True,frozen_training,,
Ugzk_GV-aKVz6RvUINN4AaABAg,"Ах какая женщина,какая женщина .. !!! Керемет Адам, актриса, жубай Ана!!! Красивая,скромная, обоятельная ,а воспитанность ,культура речи просто очаровывает...!❤❤❤🎉🎉🎉",pos,med,ru,cDewemM3MY4,19,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.903327,False,frozen_training,,
UgzaIg03FTrKTldPLyV4AaABAg,Она такая простая и комфортная😍,pos,mono,ru,MdhnH5lwcFA,5,enriched,human,reviewer_A,,,pos,0.872027,False,human_holdout,,
UgzMRRIZKaXdRzWVZvZ4AaABAg,:Санжар оте терен ойланатын билимди жигит оте иманды жигит,neu,med,ru,nX-DG0GGjGU,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.573404,True,frozen_training,,
UgzkFz0oO5y-SKfarEB4AaABAg,Ерболат ағаның руханияты мощъ екен,pos,med,kk,ivM-hWJ47eM,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.385568,True,frozen_training,,
UgyeOmSIVei11WlP0ch4AaABAg,Тангы 5 ке дейын барын карагансынго,neg,low,kk,f7v0hwkt-e0,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.372772,True,frozen_training,,
Ugxx7q-14uT7DvTugKh4AaABAg,1:21:55 Данияр неге Бакытка котинди кысып отырасын гой деди,neu,med,kk,91FWcOzit7o,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.464932,True,frozen_training,,
UgwwPTnKuG85oZk9nEN4AaABAg,Мирастын 3инши окигасы коркыныштв болды ия,neu,mono,kk,LvypS01UNs8,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.418565,True,frozen_training,,
Ugyzix4blsJf9YhtWyl4AaABAg,"господи, какая натужная пошлость! ((( ни ума, ни харизмы, ни интеллекта, ни юмора...",neg,mono,ru,az4HMAEV2fs,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.909684,False,outside_frozen_training,,
UgyoJFMgl2_vSSU2NZ54AaABAg,32:32 у меня вопрос на вас а что будет если ен мықты адамға ең әлсіз жын кірсе,neu,high,ru,cmJWdsSY27M,16,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.598475,True,frozen_training,,
UgwOu9f-0QpLCOuAtIZ4AaABAg,"Мен подологпын, биз туралы алы ешким азил шыгармаган😂",neu,high,ru,L9DIuJaBAmM,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.462746,True,frozen_training,,
UgxbdiDJO22XVbLB0vx4AaABAg,"Тағыда жалғастырған жақсы шығар,😊 Дәстүрді?",pos,mono,kk,ivM-hWJ47eM,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.570588,True,frozen_training,,
Ugypo5GHcBeoQfJdPsl4AaABAg,"асСалям Уағалейкум уа РахматулЛаhи ау баракатуh из Казахстана. Богатейте братья узбеки пусть Аллаh ﷻ дарует вам процветание, крепкий иман. В хадисах нашего Пророка ﷺ говорится, что Аллаh ﷻ не принимает дуа тех у кого соседи голодают. Пусть наши соседи и наши братья будут сытыми и живут в достатке.",pos,low,ru,aD1ybj4f0bA,45,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.517983,True,outside_frozen_training,,
Ugwi7cti7MmiHjmfTJZ4AaABAg,Замандас уан лав пен мач лав қой 🫠❤️,pos,high,kk,VD8ZePMUn-M,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.636619,False,outside_frozen_training,,
UgyPPBv0NxyTWlBxLYN4AaABAg,Эркеболан Саган ангеме жок Сен едий и не павтаримий .алга,neu,med,ru,gQ2r5A3-YYs,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.450112,True,frozen_training,,
UgwFHt46YZAC2xSD-Dh4AaABAg,Перчатки в автосервис простым пацанам,neg,mono,ru,xPu4YE8U5-c,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.697425,False,outside_frozen_training,,
UgzzWSycu2Dfi6kZobR4AaABAg,Фадиді ғана шақыру керек пе еді қалғандары әлі подкадска шығуға дайын емес секілді өзім ойым!,neg,mono,kk,B9FV_r7LZKQ,15,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.517323,True,frozen_training,,
UgxZBX_MjDnL-62S14l4AaABAg,Анна подкастқа кейіпкерді дұрыс таңдаған екен. Керемет сұхбат болды. Екі қызға да табыс пен бақыт тілеймін,pos,mono,kk,H7WYMAHIOTE,16,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.759905,False,outside_frozen_training,,
Ugz9mK9TYsIewYYwerR4AaABAg,Негизи кызыктаимска ризамын казактарды котерип журеди. Онда багалау керек,pos,mono,kk,EhBTTNjO3Kc,9,enriched,human,reviewer_A,,,neg,0.499257,True,human_holdout,,
Ugw28vLykxzwEsn462t4AaABAg,казагымнын кызары кереметкои каны теги таза,neu,low,kk,9gouqsMUGZE,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.408945,True,outside_frozen_training,,
Ugz24rQueCL9XdIjFEN4AaABAg,Салем. Якутиядан жигиттер рахмет озим казахпен осында турам жаксы,neu,med,kk,NFfOIt9slRY,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.391489,True,frozen_training,,
UgyKItEngwiKKfDQ4T54AaABAg,Сұрақ ? Слова пацанада неге қазақтың аттарын қойған хотя орыстар түсірген ???,neu,med,kk,m6Qxcd9kK1I,10,enriched,human,reviewer_A,,,neg,0.473442,True,human_holdout,,
UgynKtZ8nURthSIo1wB4AaABAg,Допу кийген бала маладец жарды,neg,med,kk,nGyMAPSZATI,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.525295,True,frozen_training,,
UgzjYOLt7Um-JQ39xIF4AaABAg,"Устанымы мыкты адам екен, Данияр устаз. Истеринизге саттилик тилеймиз! ❤",pos,med,kk,21dJoJPByZc,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.824336,False,frozen_training,,
Ugxv_Tx94mhcwM4cf1p4AaABAg,Келесі жылы Михаил Шайдоров ты шақырасыздар деп үміттенемің🥹,neu,med,kk,cp5Cq8y6aUo,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.508852,True,outside_frozen_training,,
UgzEem3o7SkGQZu50fZ4AaABAg,Жугысты болсын бизге осындай шанырак 🌈🤲🏻🤲🏻🤲🏻🤲🏻🤲🏻🤲🏻🤲🏻 Динара красотка ❤ обожаю ее❤❤❤,pos,high,ru,sTD-hZBRqt4,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.866637,False,outside_frozen_training,,
UgxXSBnt9Fn9o1AEQAt4AaABAg,4 еуинде жаксы жегызып тастады акылмен особо Дарханды озы мойындамай отырса да,neg,low,kk,8LWlsgNR98M,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.420154,True,outside_frozen_training,,
UgyVg5wB7VSrhg8_M2V4AaABAg,"Мүшел это 13, и добавляете дальше по 12, то есть мүшел не 24, а 25",neu,med,ru,b-EzQ5fT4hM,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.718576,False,frozen_training,,
UgzdsBOfD5f7JNyKont4AaABAg,"Мөлдір айналайын,жылап отырып көріп отырдым.68-жасқа келген ана,әжемін.Өзіңді қолдаймыз.Алла бәрін реттейді,мұңайма,қызым!!",pos,mono,kk,k1yAokNZFtk,17,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.780291,False,outside_frozen_training,,
UgzvTwcguE2ijLOntvt4AaABAg,"Жігіттер жарайсыңдар, батырсыңдар. Меніңде қөз-қарасым сіздермен бірдей. Өкінішке қарай соғыстың арқасында саха бауырлармен қауышып жатырмыз. Көзіміз ашылып кімнің-кім екенін түсініп жатырмыз. Соғысқа қарсымыз. Әр ұлттық негізі , коды тілі, тілімізден айырылмайық. Сахаларға тәуелсіздік,рф деген түрмеден бостандық тілеймін.",neu,low,kk,NFfOIt9slRY,39,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.458454,True,frozen_training,,
Ugxufsb5td01H9jmIrJ4AaABAg,"Мен басқалар сияқты өз эмоциямды көрсете бермеймін. Бұрын осы туралы көп ойлағанмын, кейін бұл жай менің болмысым екенін түсіндім. Особа комплекс деуге келмейді",neu,low,kk,P8cPGHIjM7o,23,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.472434,True,frozen_training,,
Ugz7QnI7Pwt_x7FsOu14AaABAg,Акболат агамыз жаман ұялып отырдыгой😂🤭,neu,mono,kk,SS0wsidBXCg,5,enriched,human,reviewer_A,,,pos,0.34952,True,human_holdout,,
UgzovY38mfZZvaCBAld4AaABAg,Жаниим Молдир отеткарапайым жансын Турсынбек Ози кетти Ол тирлиги ешкимге угар Турган жок сениникадиринди билмеген Адам ушин коз Жасынды токпе Сен бакытты болуга лайыктысын сен Атына жатыр Сай моп молдир Молдир жансын жаниим журегим Аман бол !,neu,low,kk,k1yAokNZFtk,36,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.387899,True,outside_frozen_training,,
UgyoTGMB0-iiLelAWl54AaABAg,"Narikbi live #78 подкастында Сажар Керимбай котерди бул маселени, сол жерде айтылды",neu,low,kk,m6Qxcd9kK1I,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.626441,False,outside_frozen_training,,
Ugw1Dq8p_z5j5VQKzFJ4AaABAg,"Не люблю когда мужчины много смеются 🤦🏻‍♀️ воо Ильхам Ака даже не засмеялся когда они смеялись, просто сказал سبحان الله так ведь тоже нельзя он рассказывает они перебивают его и смеются неуважение к этому человеку он хочет рассказывать они затыкают рот ему 🤦🏻‍♀️🤦🏻‍♀️🤦🏻‍♀️",neg,mono,ru,OQYZFM8F5_4,39,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.691421,False,outside_frozen_training,,
UgydC65Fm_rkMJN2rW14AaABAg,Ойбоююю ауыр кетти отдуши кулдим ау 🤣🤣🤣,neg,med,kk,59uAGYe58TE,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.360724,True,frozen_training,,
UgwJI3NO2KIfD1LVj2V4AaABAg,"Кааныштай адаммен замандас болганнын ози куаныш действительно. Киносына бармап едим , но тагы тусирсе барамын обязательно ❤❤❤",pos,high,kk,Z1nEDQRR8IQ,15,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.548172,True,frozen_training,,
Ugy0U41l2XudMvZa0w94AaABAg,ДЦП диогноз негизи адамдардың кателиги нен болады негизи,neg,mono,kk,Q-e6H8FJXD0,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.590999,True,frozen_training,,
UgzrCcvPk2P8LKBXIyl4AaABAg,Куандык шакиржан ды корсем деймин,neu,med,ru,EhBTTNjO3Kc,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.512623,True,outside_frozen_training,,
UgznoEWmPdZmbcLwH894AaABAg,😂😂😂 - Спасибо ш... - Не(и) за что 🤣😂🤣,pos,mono,ru,Xd8zyaVfp0Y,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.577579,True,frozen_training,,
Ugwtt_Rzzts9BYgygXR4AaABAg,Дисциплина катысты= вход женил болуы кк+ сразу лаззат беру кажет,neu,med,ru,Y2T__fYAOIY,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.771613,False,outside_frozen_training,,
Ugxz8pTp2yNt38_77P14AaABAg,Ой хорошо то как. Спасибо!,pos,low,ru,Eu7BZbKr3So,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.933022,False,outside_frozen_training,,
UgyEL5MiOGfctxI9SdR4AaABAg,Как раз ішім пысып отыр еді рақмееет😂❤,pos,med,kk,NnRW4-oSF48,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.616912,False,frozen_training,,
UgwK0rm5WtUXJS8970B4AaABAg,Ягода - яхуд Сталин - әйелі яхуд Голощекин - яхуд Берия - әйелі яхуд Каганович - яхуд Ленин - яхуд Свердлов - яхуд Троцкий - яхуд Дзержинский - яхуд Ежов - яхуд Люксембург - яхуд Апфелбаум - яхуд Розенфельд - яхуд Молотов - әйелі яхуд Куйбышев - яйелі яхуд Киров - әйелі яхуд Бухарин - әйелі яхуд Калинин - әйелі яхуд,neu,med,ru,di0-I7EPpUA,43,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.670891,False,frozen_training,,
UgxgZk8hUDnQFr7SHvZ4AaABAg,Мен әлі столбыны айналып өтемін😂,neu,mono,kk,HzMW4T_EHG0,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.478704,True,frozen_training,,
UgzgClamLRYIIxu8L3t4AaABAg,Очкиынды шешшеш аушып алгансынба. Ертен балан оскесин :Пахан ты забыл серьги нацепить десе кайтесин ? Атак оленин базар жок. Тек сырга шешип тасташ х₽й с ним очкимен отырабер считается 😂,neg,high,ru,Ojshj5Ada10,29,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.422581,True,frozen_training,,
Ugw13X-QCSdS54TQ2iF4AaABAg,Назарбаев елге жаксылык коп жасады. Она жокка шыгармау керек,neg,low,kk,IT31RA_xfPw,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.35196,True,frozen_training,,
UgzoJ0fsUyoOAnmnFWV4AaABAg,Барлығы Талғатқа жазып жатыр. Лайк ❤,pos,mono,kk,nGyMAPSZATI,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.820137,False,frozen_training,,
UgxZzsTiUzgMFqjB-FV4AaABAg,Жетимнинг кунин жетим тусинеди . Озинг ушин озинг ол жетим деген осы гой.Я рабым куш куат озингнен.❤🎉🎉🎉,pos,med,ru,x3ibT8DJzBA,17,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.542202,True,frozen_training,,
UgxeiT9wuUtKcGpNZ2p4AaABAg,"Марат пен Еркебұланнан бастап мен өзіме Замандас подкастын аштым. Өөөөте ұнады ол выпуск. 2ші подкаст Нагимушамен көріп отырмын. Мои наблюдения: Кана (бұрын көрмеген екенмін екі ведущийды да(или оларды қалай атайды) өз мнениесін басқаларға “тыққысы” келетін кездері болады екен, до конца айтып “менімен келіс”, “менікі дұрыс” дегенге жеткісі келеді екен. Маған Марат пен Еркебұланның оның бұл провокациясына*** көнбегені ұнады. Маған всегда Марат ұнайтын оның мудрый адам екенін бұрыннан байқаған едім, но Кешаны басқа жағынан аштым 😍 Нагимуша бұұұрын көретін едім, қайта көргеніме қуаныштымын. Құлпырып кетіпті ❤ Ержан да екінші адам мне кажется он пофигист 😂 и мне это нравится Ввообще выпусктар күшті дальше қараймын ❤❤❤",neu,med,kk,8_KaCscwLnk,101,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.427198,True,frozen_training,,
Ugyrkg1IHDWXLtkb0n14AaABAg,Просто ЫРБАҢДАТЫП жіберген гой айтқанын істеп. И всё!,neg,high,kk,MaH33Iduxv8,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.558031,True,frozen_training,,
Ugwh7mY0PLkt5xarvXV4AaABAg,"Мен сиздердин постоянный корерменимин, мени живой концерттеринизге шакырыныздаршы.Шымкенттен 😂Киши жуз руынан❤",pos,med,ru,cp5Cq8y6aUo,12,enriched,human,reviewer_A,,,pos,0.406814,True,human_holdout,,
UgzIuXD70FUELSKdawV4AaABAg,"Бир биринин созин болип,дурыс тындамайтындары унамайды)",neg,low,kk,4_zQuScH9wQ,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.495122,True,frozen_training,,
UgxX_neIOw9dDO_E1S54AaABAg,Данияр братан как всегда жыртқышқо👍👍👍,pos,high,kk,LTQP6bpRx-o,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.856726,False,outside_frozen_training,,
UgwV6JKRYCjXr1pDAZ54AaABAg,"Кажета пророссийская шаманка, ол казактарды жек кореды.",neu,med,kk,gn1H0kaYKX0,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.504848,True,frozen_training,,
UgxnPZvGJF2xgEHPTzl4AaABAg,"Я как будто снова очутился в Казахстане 🇰🇿! Благодарю судьбу, что вырос среди казахского народа, в степях Ерейментау! Мудрость кочевников, обычаи, традиции! Как так? Быть русским, жить более 10 лет в России, но остаться патриотом Казахстана 🤜",pos,low,ru,skLvb0JCNJk,34,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.809868,False,frozen_training,,
UgyJKZo1FTTG8PyoQ1h4AaABAg,Санжар отенамысты Азамат осындай еркектер барма елимизде,neg,mono,kk,nX-DG0GGjGU,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.416717,True,frozen_training,,
UgxTouU_P5OFMmHYOUF4AaABAg,Үрей ғой Страх на генном уровне Тышады шегірткелер,neu,high,kk,EGeakUBW_Aw,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.497082,True,frozen_training,,
UgwJfYSC9-uQNx2RKOp4AaABAg,"Азамат Назгулдин касында не стоит, именно актерлык шеберликпен салыстырганда. Азамат переигрывает. Куйеуин алга коямын деп, озин курбан еткен. Айтпесе Голливудка лайыкты актриса. Еще очень красивая женщина.",pos,med,kk,cDewemM3MY4,26,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.455826,True,frozen_training,,
Ugxqw04K6Jhe97jkN0h4AaABAg,Префекционист Кате болса кеширим сурайм,neu,med,ru,Va2EsJSjRoM,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.537828,True,frozen_training,,
UgyisjEjhbF2NJ1bDSZ4AaABAg,"Турсынбек бетсыз Адам екенгой,Молдыр жылыма коз жасына турмайды, есуас екенгой бул, акымак, ертен окынеды",neg,med,kk,k1yAokNZFtk,15,enriched,human,reviewer_A,,,neg,0.398907,True,human_holdout,,
Ugy9kN2XbqVVdRii31N4AaABAg,Вся программа на легке пролетела 🔥 базар жоқ өтте керемет 🔥,pos,high,ru,SS0wsidBXCg,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.894277,False,outside_frozen_training,,
UgyC3PaWjau4cyhL57J4AaABAg,Кино шыккан сон подкастты токтатпандаршы отыныш💔Я живу ради этих подкастов🤣🤣,neu,high,kk,sbXYf7LnI7U,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.391283,True,outside_frozen_training,,
UgzrsloKvJs5vyWYo1J4AaABAg,Бир суракка жауап берген жок,neg,mono,kk,YIZvaIFLZJo,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.569302,True,outside_frozen_training,,
Ugx_ACzpjH3uguNo1qx4AaABAg,"Жанель, сіздің үйіңізді көріп қуандым. Байлығыңыз балаларыңыз сондай ақылды, сүйкімді екен. Үйіңіздің энергиясы алыстан сезіліп тұрды. Мықты ана, мықты әйел, бизнес леди.",pos,low,kk,RlApaMZ08co,22,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.845673,False,frozen_training,,
UgzWCiOPKVfqKRyfGOR4AaABAg,"Бул кисини танымаймын, бирак подкастты сонына дейын карадым, настолько искренний человек, не боится показать свои минусы и осуждения.",neg,med,ru,LzlGnOkySdo,18,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.417113,True,outside_frozen_training,,
Ugx6ZAkq1AAw1St8p-x4AaABAg,Красавчик Еркебулан кайтпайдыго тек алга деп тобелесе береди бирак байкау керек зиянго жассын,neg,low,kk,gQ2r5A3-YYs,13,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.410865,True,frozen_training,,
UgzCitvWY-i1VOscfBt4AaABAg,"Просторный дом — это когда ты идёшь на кухню, а по дороге успеваешь забыть, зачем шёл 😂 Әр қазағыма жұғысты болсын! Турсен қарапайым 👍👍✊🏻✊🏻✊🏻",pos,med,ru,kuo9BY2AF3g,21,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.612946,False,frozen_training,,
Ugys5H3OiibRVex6AWN4AaABAg,Бәрі түсінікті бірақ Тұрар неге Назарбаев тұралы ондай ой айтты интесно.Я люблю и понимаю у него быль ошибки но никто күшті частной адам бола алмайды иногда нужно и приходится быть дұрыс емес нәрсе жасауға бұлда менің ойым,neu,high,kk,4_zQuScH9wQ,38,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.388382,True,frozen_training,,
UgyS0JocPAGQGtap7R94AaABAg,Әділет балам осы Әділеттей салиқалы ұрпақ болсын әумин 🤲,pos,mono,kk,3zzoM4e5qsk,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.602813,False,frozen_training,,
UgwmzKN8QgGWhKk9pgV4AaABAg,"Мадлен, я не знаю, как тебе это объяснить, но после интервью осталось ощущение, будто познакомилась с тобой заново ❤️ Раньше видишь человека только через блог, красивые фотографии, видео, рекламу, а здесь вдруг раскрывается совсем другая сторона. И мне очень понравилось, что ты ничего из себя не строишь. Видно, что ты сама прошла свой путь, сама добивалась всего, ошибалась, училась и двигалась дальше. И самое главное — несмотря на всё, чего ты уже добилась, в тебе нет фальши и ощущения «я выше всех». Ты так просто и интересно рассказываешь, что тебя реально хочется слушать ещё и ещё. Честно, интервью закончилось, а я бы спокойно продолжила смотреть дальше 🥹❤️",pos,mono,ru,8fDPF2SKBxM,104,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.460325,True,frozen_training,,
UgxWtK0PnNwdGA4Izj54AaABAg,"Удивило что лексус и млн тенге считается богатством 🤔 в мск это средний класс. Ну а так, мило конечно.",pos,low,ru,MjvbNX-8HXU,18,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.711349,False,frozen_training,,
UgzHrEzrUeva9W73O1Z4AaABAg,Негізі адам тоңғанда денесі жылу көп береді сондықтан ми жылу сезіп киімдерін шешіп тастайды.Бақытсыз Жамалда дәл осындай оқиға болған бірақ соңы қаза мен аяқталған,neu,low,kk,FoD3kTwy4JI,25,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.390375,True,outside_frozen_training,,
UgwrAhhzqzWMxz7qejt4AaABAg,звуктарды коспаяк койындаршы и так коркынышты болып елестетип жатырмызгой 😂🥲,neg,high,kk,ivM-hWJ47eM,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.456566,True,frozen_training,,
UgxczHLxThFKmYOpkYZ4AaABAg,Алдик мырза сіз айткан история ( айелы куйеуін асылайын деп жатқан жерінен құтқарған) дал осы историяны басқа поткасттан естідім но это было вроде в якутии . Прям в точь-точь такая история . Нам было весело и олар асыл-асыл будет весело деп,neu,high,ru,B9FV_r7LZKQ,40,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.394094,True,frozen_training,,
UgxDM3QCwFxFscQXlXV4AaABAg,Аза красава рэпты өзі алып шықты,pos,mono,kk,PpgbM5bGg9o,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.511507,True,outside_frozen_training,,
UgwfyF0ydT-Wn8m6dOF4AaABAg,"Блииин, какой теплый выпуск! Нагимуша красавица, умница, такая мудрая🔥🔥🔥три раза поплакала, когда вы втроём рассказывали про болезни своих родных, про Бога и веру, про мечту. Оказывается, у меня нет мечты. Боюсь жить и боюсь умереть. Смерти боюсь потому что не живу жизнь так как хочу, дело только в рамках моей психики, не разрешаю себе жить потому что боюсь умереть. Парадокс. Вы побудили меня искать свою мечту, я и забыла что это такое мечтать, как в детстве. Мне всего/уже 39.",neg,mono,ru,8_KaCscwLnk,80,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.492829,True,frozen_training,,
UgxgkGyMNpyEcuuyTkJ4AaABAg,Сабиркинге ән шықсын деп бәріміз жазайвқшы өтініш я хочу эту песню слушать😢😭😭😭❤️❤️❤️❤️✅,pos,high,kk,LTQP6bpRx-o,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.535101,True,outside_frozen_training,,
Ugxw3jmD42L1PSefFvx4AaABAg,"Что ж, интервью всего 3 недели, а Юля снова занимается тем, что осуждала. Мне вообще ее не жаль. Теперь я убеждена, что она сама свой выбор сделала",neg,mono,ru,bbqFOD4s1MQ,26,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.873435,False,frozen_training,,
UgyEyN_FP-qzHmlMbqR4AaABAg,СНАЧАЛА НАДО ЗНАТЬ ПРАВДУ О ГОЛОДОМОРЕ О ГИБЕЛИ ЛЮДЕЙ В ТО ВРЕМЯ МОЙ ОТЕЦ С 1900 ГОДА МАТЬ 1914 И ОНИ ПЕРЕЖИЛИ ЭТО СТРАШНОЕ ВРЕМЯ И Я ЗНАЮ ПРАВДУ ТАК КАК Я СЛЫШАЛ ПРО ГОЛОДОМОР ОТ ЖИВЫХ ЛЮДЕЙ У ОТЦА НА УКРАИНЕ УМЕРЛА СЕМЬЯ Я НОШУ ИМЯ МОЕГО БРАТА КОТОРЫЙ УМЕР С ГОЛОДУ В 30 ГОДЫ И Я СЛЫШАЛ РАССКАЗЫ ОТ УЧИТЕЛЕЙ С ВОЕННОГО ЛЕНИНГРАДА КОТОРЫХ СОСЛАЛИ В ВОСТОЧНЫЙ КАЗАХСТАН ПРИ БЛОКАДЕ ТО ЧТО ВЫ СОЧИНЯЕТЕ В ЭТОМ ВИДЕО ПОЧТИ ВСЁ НЕ ПРАВДА ТАК КАК ЭТО СОЧИНЕНИЕ ЧТО В ГОЛОВУ ВЗБРЕДЁТ И НИКОКОГО СПЕЦИАЛЬНОГО УНИЧТОЖЕНИЯ КАЗАХСКОГО НАРОДА НЕ БЫЛО ЭТО КАК ПРОГРАММА СОЦИАЛИЗМА ДИКОЕ ВРАНЬЁ МЕЧ ДИКОЙ НЕНАВИСТИ ПОСЛЕ ГРАЖДАНСКОЙ ВОЙНЫ 18 22 ГОДА КОСИЛ ВСЕХ БЕЗ РАЗБОРУ ДО 53 ГОДА ИСТОРИЮ ЗНАТЬ НАДО АНЕ СОЧИНЯТЬ ИСТОРИЮ,neu,mono,ru,di0-I7EPpUA,121,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.429282,True,frozen_training,,
UgzCArEKXHsb8T4hvL54AaABAg,Неге заброшка калай 😮 гостиница бар почему нету маа калай жаман естиледи екен заброшка деп 🙄,neg,med,kk,Rq5cVjsg2KY,14,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.469595,True,outside_frozen_training,,
UgyMDbVEncagO61y3xV4AaABAg,Ұнамай қалғаны Аутизм сіздерге мазақ шығар..басына түскен адамға қандай екенін білесіздерма…👎👎👎Өте төмен …Ойланып сөйлеңіздер…,neg,mono,kk,eJeKm7XwS3Y,16,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.842494,False,frozen_training,,
UgwSku9sbmSDeGpWSjV4AaABAg,"Мадияр жаксы дейди, енеси жаксы дейди. Кыздын устинде сау тамтыгы жок, урылган. Фактимен сойлеик, кур бос созбен емес",neu,low,kk,NUBQCjm3Oxc,18,enriched,human,reviewer_A,,,neg,0.492145,True,human_holdout,,
UgwB4sZxGFDIBepY8hV4AaABAg,"Лайым байсын өзбек бауырларым - екесе емес он-жиырма, жүз есе байысын! Пусть разбогатеют братья-узбеки в 10, 20 и 100 раз!",pos,high,kk,aD1ybj4f0bA,18,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.676648,False,outside_frozen_training,,
UgxZCB-64wgqXwc16Mt4AaABAg,Обычно тунгы 12 жарымда салатын видеоны 2 салғаны қалай кетті😂,neu,med,kk,Rq5cVjsg2KY,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.644799,False,outside_frozen_training,,
UgyakQWycasUO75njUp4AaABAg,Әдемі қыз екен❤ Аллахым өмір берші батыр қызға😢,pos,mono,kk,SyOU3EVzr20,8,enriched,human,reviewer_A,,,pos,0.796934,False,human_holdout,,
Ugz2qgBH8i03o0vrdsN4AaABAg,"Басня И А Крылова *""КВАРТЕТ.""* А вы друзья, как ни садитесь! Всё в музыканты не годитесь!",neg,mono,ru,qVYRfIiCX7A,16,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.679593,False,frozen_training,,
Ugz_8ucB74stmydZYyx4AaABAg,Күшті өтіпті шығарылым👍🏻👍🏻👍🏻👍🏻😘😘😘 приятно было смотреть))),pos,high,kk,SS0wsidBXCg,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.910604,False,outside_frozen_training,,
UgyV5atzci-Evpmstwd4AaABAg,Мыналарын түсінбима или реально тупойма қалай четко айтып тұрғо по факту,neu,high,ru,8LWlsgNR98M,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.734549,False,outside_frozen_training,,
UgyCWYRzvWdh4OoC7vB4AaABAg,"Шашын жинамайды екен , прежде всего біз қақпыз . Вроде же они с Шымкента что то не видно . Ничего казахского.",neg,med,ru,oElIf8JI7tQ,18,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.540621,True,frozen_training,,
UgwGU7uCzkAZIhS-RxF4AaABAg,Балаларымнын моинында дөңгелек шар көрінеді ашуланғанда😢қорқынышты,neg,mono,kk,21dJoJPByZc,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.799558,False,frozen_training,,
UgwlqTqXG6NcML4nVrN4AaABAg,"Әңгімені бөліп бәлеее қылады ғо,қайтааа қайта күліп,болмайтын әзіл айтып😵‍💫😵‍💫",neg,mono,kk,LMzpJ6T0DL8,11,enriched,human,reviewer_A,,,pos,0.446852,True,human_holdout,,
UgxqvkXOtYG_NjnTkqB4AaABAg,"По мне, один из лучших выпусков 🥰 я как будто в гости к близким друзьям сходила Очень классный дом, все продуманно до мелочей. Поймала себя на мысли, что такой дом - мечта. Где есть свободный участок, где есть надежность, все практично. А семейная теплая атмосфера - только добавляет этому дому шарма 🥰 Спасибо за выпуск, желаю всех благ Вашему дому 🙏🏼",pos,low,ru,ywVUKL19F2I,56,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.903757,False,frozen_training,,
UgzuDzp2iMLlgYn7oPp4AaABAg,"Бррр, ыдыс жуып карап жатсам, раковинадан кап-кара паук шыгып келгенде боковым хрением корип, шошып кеттим гой",neg,high,ru,FoD3kTwy4JI,17,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.412875,True,outside_frozen_training,,
Ugy1CJtZEZ-t3u3TlwF4AaABAg,Неплохо. Но матерных слов многовато,neg,mono,ru,EKJU9Y2O9jg,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.716371,False,frozen_training,,
Ugyq32idw-rkX6sOH6l4AaABAg,Өля науың до такой степени депресняк боп жақтырмай отырғой🤣🤣🤣,neg,high,kk,uMjQdiHwm74,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.450895,True,frozen_training,,
Ugzd9xwdBAeekl89A294AaABAg,"Дом Динары лучше, светлее, уютнее, красивее и не такой огромный и не такой производственный как завод как у Баян!",pos,low,ru,sTD-hZBRqt4,19,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.619417,False,outside_frozen_training,,
Ugx8Y_ZNdmhoYvgGXp94AaABAg,"Енді қарызға батқан адамға ақша жинап беруіміз қалып еді, оданда мүгедек адамдарға жинап берсек сауап болады",neu,mono,kk,MaH33Iduxv8,16,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.477766,True,frozen_training,,
Ugyagf88j0rd-Q--XxF4AaABAg,ОСЫ АННА КАШАНГА БИР БОЛАЙЫК ТЫ ЖАМАНДАП ХАЙПОВАТЬ ЭТКЕНДИ КОЯДЫ ОЗИ ДЕ СОЛ ЖЕРДЕ ЖУРДУГОЙ,neg,med,kk,yEVF-sMq9g0,15,enriched,human,reviewer_A,,,neg,0.417848,True,human_holdout,,
Ugxrzzea3lU6GwTJVzl4AaABAg,Қайрат Боранбаев рахмет Вам за Қайрат❤🎉,pos,high,kk,MYMYJbOMBnk,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.849959,False,frozen_training,,
UgzTpWQGyPEMYsdCZJN4AaABAg,"ОТЕ АКЫЛДЫ КЫЗ ЕКЕН!😢❤ ДУРЫС АЙТАДЫ! ДУШПАННЫН БАСЫНА БЕРМЕСЫН, БУЛ ЖАГДАЙДЫ.😢",neg,low,kk,RLuI2xYJOJ4,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.455019,True,outside_frozen_training,,
UgxaMwBlKZip91lUINp4AaABAg,"Менің де әкем бір келіп, бір кетіп жүрген сәті есімде, кетіп қалып басқа әйелмен тұрып жатқан кнзі есімде, тіпті інім қалада кетіп бара жатқан әкемді көріп қап әке деп артынан жүгіргенде, әкем анау әйелмен кетіп бара жатып көрмегенсіп машинаға отырып кетіп қалған кезі есімде, анам соны естіп жынданып кете жаздағаны есімде, анамның аппақ арымды аяққа таптағаай деп жылағаны есімде, жүрегім қарс айырылғандай өксіп жылайтынмын, 5 жылдан соң бәрібір қайтып сүмірейіп келгері есімде 😭😭😭",neu,mono,kk,k1yAokNZFtk,71,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.450759,True,outside_frozen_training,,
UgzkbCFYk1hxhrPMcZR4AaABAg,Оте керемет ой саларлык❤ари оте ауыр сериал болды👍👍👍молодцы ребята только вперед 👏🏻,pos,high,ru,WjIMIRApBLY,13,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.905796,False,frozen_training,,
UgxPWn4W4Y9_S4NyxaJ4AaABAg,"ЖЁСТКООО😂😂😂 Емааа действительно было смешно(смелое вступление, открылся полностью и даже больше).",pos,low,ru,1Mg7trENuNg,12,enriched,human,reviewer_A,,,pos,0.854955,False,human_holdout,,
UgywConae44Wa4MKvOx4AaABAg,"Дауысы Кейде өзгеріп кетеді ия байқадыңыз ба. Бір Жұлдыз емес басқа біреу сөйлеп отырғандай. Мен бір видео көргенмін,адамнан жын шығаратын имамның видеосында,ішіндегі жынның дауысы прямо как у нее Алла сақтай гөр. Астағфируллах",neu,low,kk,heBbNw2ZO0w,34,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.396772,True,outside_frozen_training,,
UgzW3Uh1iZIRd8TsIMB4AaABAg,"Осыны карап отрп телефоным түсіп кеттіғо емааа , кө*м түсті",neu,mono,kk,TdwUfSnjbn4,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.453838,True,outside_frozen_training,,
UgxMMGrNoeXq2HxoiYR4AaABAg,001KВН это номер Нурлана Коянбаева 🤣,neu,med,ru,nKIj3_e_mjM,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.829899,False,frozen_training,,
UgyQdNDWcnkFPMnFHG54AaABAg,Ильхам ака түрі приятный адам екен❤,pos,med,ru,sbXYf7LnI7U,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.855697,False,outside_frozen_training,,
UgwtrKyNf5OZrdwjB414AaABAg,жан сенің өз оиың пікірің өзгеріп кете береді екен басқалардан қасқыр мінез іздегенмен өзің жалтақ екенсің бұл сенің кінәң емес жетім бала болып өскен екенсің наитумандар қаншама жастардың санасын улады сондағы мақсаттары танымал болу ғана болса олардан несне кешрім сурап отсын,neu,low,kk,njcMMv4wdLE,41,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.436452,True,frozen_training,,
UgzUcuoeW_12eYyUuQJ4AaABAg,Кащір осы әні қатты ұнайды ғрй мағпн😊,pos,mono,kk,kfcntGCF6hI,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.766111,False,frozen_training,,
UgzMVvHBgG-pOK-vQAh4AaABAg,Не думал что продажа сантехники прибыльный бизнес если даже оптом 😅,neu,mono,ru,urAwRRfvCi0,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.686157,False,frozen_training,,
UgziJzPMUmoaSejy4H54AaABAg,Жеп калдындаргои оздерин😂 от души кулдм Рахмет жигиттер,pos,med,kk,Htmm1iD3yM4,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.544504,True,outside_frozen_training,,
Ugyj7XYJ9CQg_ZdEm2h4AaABAg,Казах врет чтобы заслужить баурсак - дате ему баурсак .,neg,mono,ru,TYDA3lpqLfg,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.442272,True,frozen_training,,
UgxhV3S3EAMZ-0zHgs14AaABAg,Коз тийип кеткенго 😍Кудайим сага кудайим куч куват берсен Кыздардмн бактын берсен омин🤲🤲🤲,pos,med,kk,k1yAokNZFtk,13,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.505613,True,outside_frozen_training,,
Ugz1MhaUpcHDF4Nv0WV4AaABAg,Негізі ценарыи ма или шын ба ағайындар ???!,neg,med,kk,B9FV_r7LZKQ,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.477232,True,frozen_training,,
UgxQtTrMmcP6NCV7gst4AaABAg,Умному человеку иман фарз. А человеку с иманом намаз фарз. Абай.,neu,med,ru,i9znMTmqWMc,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.657306,False,frozen_training,,
UgwOyDZW_yXSyqHN7j54AaABAg,Вы очень много затрагиваете тему казахского языка. Просьба позовите Санжар Керімбай. Сендерге ж/е аудиторияларыңа үлкен ой салады.,neg,high,ru,D3C8Yckcaa8,18,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.724272,False,frozen_training,,
Ugw54BpouJUGvRAALX94AaABAg,"Түнде көре алмай,таң атқанда көріп жатқан түрім бар енді😅",neu,mono,kk,LvypS01UNs8,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.433005,True,frozen_training,,
UgzYv5LF7Ep8ug0CBTR4AaABAg,"Кателик, бир бирин тындамай отканда, Нурлан Коянбаев агамыз дурыс ангиме айтып отыр, тортеуи куып жатыр гой. Абай атамыз айткандай соз укпайтыннан коркамын деп",neg,low,kk,M3b8vaVQvMU,23,enriched,human,reviewer_A,,,neg,0.398385,True,human_holdout,,
UgyjkibNseWALyXS-wB4AaABAg,"😂я на 22 етажі мив вікна😂🎉, і згоден, що домашні обов'язки мають виконуватися разом, так веселіше.",pos,med,ru,Eu7BZbKr3So,16,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.882946,False,outside_frozen_training,,
UgzXzxMjf8Fg8Zl-czR4AaABAg,дархан редко но метко жегызып отырдыго 😂,pos,high,ru,8LWlsgNR98M,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.557133,True,outside_frozen_training,,
UgwEYGnhzodrFYqSELJ4AaABAg,"Блин жын, и зорлык зомбылык туралы темаларга шакырындаршы, пожкасттарыннын тубин тусирейн",neg,mono,kk,TdwUfSnjbn4,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.471636,True,outside_frozen_training,,
UgxALRa95H2Om1Mt7h54AaABAg,Нагып Казбек кыстырып айтабердиниз досы болсада бул еки жастын сухбатты гой,neu,med,kk,3zzoM4e5qsk,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.424389,True,frozen_training,,
UgzZh0kWE6gl7jZknP14AaABAg,"3 номер нестеп жур, бірінші гол жаксы автогол рикошетпен катты кінәсі жоқ, бірақ екінші гол анаған неше минут ойланып тебуге уақыт беред? Барда тез жауып тастайтын жерғо ударды, төртінші голда сол өзімен өзі қолын артқа қойып, допқа қарап тұр артында кім бар кім жоқ қарау жоқ немесе де допқа до конца баспен қағуға үлесі жоқ. Общем қуатын игрокко таза",neu,low,kk,qZwu-uXyKH8,58,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.477943,True,outside_frozen_training,,
Ugx4FNoTl6Dc9U61VLN4AaABAg,"Айткан ангымесынен жылап алдым, кейде шынымен баламызга карауга уакыт болмай кетеды 😢 осы ангымеден кейын катты ойланып калдым 😭 Расымен жакындарымыздан артык, денымыздын саулыгы гана оте манызды екенын умытпаган жон🙏",neg,low,kk,Q-e6H8FJXD0,28,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.374421,True,frozen_training,,
UgwVws7LvEx4VO1wCH54AaABAg,"Неужели у нас такое возможно, первые лица государства начали давать интервью?😮👍",pos,mono,ru,ASlXtubDKOU,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.612572,False,frozen_training,,
UgyfiLi0GNREVTb_4CV4AaABAg,"Отбасыларыңыздан сондай жылулық, сондай энергия сезіліп тұр. Аман болыңыздар. Мәдениетті де білімді адамдардың сөз саптауы да керемет. Сондай әдемі де жылы отырыс.",pos,mono,kk,MtWWvuqq7Eo,22,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.814872,False,frozen_training,,
UgxqY96YGzRNGjodSJB4AaABAg,Журналист кыз созду ото коп такалап талашат экен келген коноктун созун толук укпай сыйлабайт экен маган такыр туура эмес коз карашта болдум журналист кызга😢,neg,med,ru,LzlGnOkySdo,24,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.666022,False,outside_frozen_training,,
Ugyr4ity7c4JN7L7vyh4AaABAg,"Қусыңдарма?? Чем 10-15жылдықтан, 20-30-40жылдықтарға мощно жиналады негізінде",neu,med,kk,04cSPQ9lS-A,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.539413,True,frozen_training,,
UgxEG3l3oREeQWIymXR4AaABAg,Әлішер мен ең бақытты жандар болыңдар 🎉❤,pos,mono,kk,qJu2aMg3eqE,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.848413,False,frozen_training,,
UgwfsTAENBQbkNZ10yh4AaABAg,"Всегда с огромным уважением относилась к Марату и Еркеьулану. Умение шутить - показатель острого ума. Стабильные надежные ребята! Крепкая дружба между ними - тоже показатель их личности. Приятные 2,5 часа , смотрела с сыном. Обсудили во время, после поддкаста. Есть над чем и о чем поговорить после такой беседы современных образованных ребят. Марат, Кеша! Жарайсындар!🎉",pos,low,ru,5_GnBoxWKjQ,51,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.890161,False,frozen_training,,
UgzLHl1SI2stbGeXc5Z4AaABAg,"Прекрасные девочки, молодые, но такие осознанные. Восхищена вами, умные, характерные, такие уже зрелые",pos,mono,ru,8mfvCIWLhmY,13,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.909135,False,outside_frozen_training,,
UgwazbKH3UZamcKUBRt4AaABAg,"Нағыз трагедия . Иә олар ақылды , білімді шығар . Бірақ өз елінде туылып өсіп өз тілінде сөйлеуді білмейді . Олар жақсы өмір сүруді біледі . Бірақ Елі үшін не істей алады .",neg,low,kk,q9DPrptVi7s,27,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.704376,False,frozen_training,,
UgwN_fCqSyK_RkREwQx4AaABAg,"Емааа каеф болд, каеффф отдуши, қазақша подкаст ТОП",pos,med,kk,FoD3kTwy4JI,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.615234,False,outside_frozen_training,,
UgyXVtRLbkIbSnmpPwN4AaABAg,Женщины не идеальные дейсің ба 😂😂😂 ұялсаш. Стыдно за тебя 🙁,neg,med,ru,4L47drxDTsI,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.906662,False,frozen_training,,
UgxfFUVlq1-0FDM8LHJ4AaABAg,"Кто работает- это не активист. Это - образ жизни: мужика. Активист, это: кто работает на администрацию. Не в плане работать, а в плане стучать или надеть повязку и служить администрации- как цепнои пес.",neu,mono,ru,ZS-wqjALctQ,32,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.688657,False,frozen_training,,
Ugx2RZl_jmRXAVdjEjp4AaABAg,"Сабина мен Канат алып тастап калгандарымен тусиринзши😤 шынымен кино туралы, чувства , эмоции, кино магынасын обсуждать етип тындайк. Канат баринин создерин болип, не туралы солескендери тусинби кеттико. Темадан аусып кетип .",neg,med,kk,uV2A8LvBSVw,29,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.430219,True,outside_frozen_training,,
UgyF1ZrcHaI2UuXUOzt4AaABAg,"Уберите ведущих которые используют слова паразиты ""ТИПА"" и т.д неприятно слушать честное слово",neg,low,ru,P7xE8HKkAlM,14,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.889836,False,outside_frozen_training,,
UgyPLZJMNZpgCohEoE94AaABAg,59минуттагы Аңсағаннын ойымен 100% келісем и всегда так думала 💕,pos,high,kk,l7sLh2WJAtg,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.726318,False,outside_frozen_training,,
UgwqrfzTleGb4cvk2s54AaABAg,"Эээх Аллахыма шугур дейли,басып чуркап журобуз",pos,med,kk,h63Ah2haLbg,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.421553,True,frozen_training,,
UgzfGla1rmKm-9JyODN4AaABAg,коркак екенн гой алдик герой ма деп журсем,pos,med,ru,tiCpRMTarzk,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.472924,True,frozen_training,,
Ugx6JYCsDsy5PM94mW54AaABAg,Данияр порожняк куып кетеди екен приколдары отпит вашеее еще коп сойлит касындагылардын создерин боле береди Ози сойлеп куып отыр,neg,med,kk,ntlF0G7nJwE,19,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.50753,True,frozen_training,,
UgxuRwZ7PRZHltxyzlF4AaABAg,"Никогда не спорь с женщинами про обязательную девственность невесты! Ты пытаешься сотрудницам борделя рассказать про нравственность. Девственность это не гарантия чего-либо в семье, но это вопрос самоуважения мужчины. Не подбирай второсортных женщин, пусть выходят замуж за тех, для кого ноги раздвигали. Если другим можно их трахать и не брать в жёны, то почему тебе нельзя? Им можно было. А лохам и тряпкам - нельзя. Решай сам, кто ты. Если она не хочет выходить замуж за опытного мужчину - это её право. Если мужчина не хочет брать в жёны опытную женщину - это его право. Только вот не надо ""у тебя же были женщины, поэтому ты меня должен взять в жёны после десятого члена"". Нет, не должен. Мне такая не нужна.",neg,mono,ru,gtpfN-xejtE,118,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.551433,True,frozen_training,,
UgzPBQ87u7P1mDvl-UF4AaABAg,Осы видеоны көріп отырған психотерапевттер бар болса хабарласып көмектесіп жіберіңіздер бұл кісіге,neu,mono,kk,LzlGnOkySdo,12,enriched,human,reviewer_A,,,neu,0.578684,True,human_holdout,,
UgzwL7q2Ugy1zUd2NAJ4AaABAg,Ержан 😂вообще топ.Так настроение задавал подкасту.Аш всё время в голос смеялась. Кана его дополнял. Был позитивный и серьезный подкаст благодаря общей работе.Баланс❤,pos,low,ru,kPv6Ic_6A9Y,25,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.910257,False,outside_frozen_training,,
UgzDacZruBw7ufdQ33J4AaABAg,"Шыныменде Ержан айтқандай, мына бугінгі отырыс тек Махаббат куні болды, Батырдың бурынғы басқа топтың жігіті екенін бугін білдім. Батыр бұрынғы топтада дерский болып ерекшеленіп журетін, ал казір өте керемет жігіт, өте керемет Әке, керемет тамаша куйеу, Жарайсың Батыр 🎉🎉🎉❤❤❤",pos,low,kk,Ojshj5Ada10,38,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.630171,False,frozen_training,,
UgztAKmZCmwCfkcgBKZ4AaABAg,Дрон жасау керек милиард дрон әртүрлі жағыдайға. Дрон көп болса Оператор Казыр роботар соғып жатыр,neu,high,kk,0LLTVBsC56M,15,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.642756,False,outside_frozen_training,,
UgyaYHlN0-7tLJ12CJB4AaABAg,"түк мағынасы жоқ бағдарлама болды, бірақ әбден күлдім, осы қалпыда жалғастыра беріңдер (негативсіз) p.s Данчо красавчик",pos,low,kk,ntlF0G7nJwE,17,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.514458,True,frozen_training,,
UgzTMk828mv4egckpCh4AaABAg,Сабиранын аягы калай калай буралып жатыр и?,neu,mono,kk,LTQP6bpRx-o,7,enriched,human,reviewer_A,,,neg,0.425947,True,human_holdout,,
UgzhJ-1St0Zw_TgdQbR4AaABAg,"Жанара сіздің сұхбаттарыңыз, ақша табу жолындағы сұхбат, бәрі тек бас пайдасын ойлап келеді, өз кітаптарын, сабақтарын немесе киноларын жарнамалау үшін келеді. Сіздің сұхбаттан рухани әсер алмағаныма көп болды. Маған Ақберен мен Азаматтың жолдастары берген сұхбат өте керемет әсер берді, себебі екеуіде ешқандай пайдасын ойлап келген жоқ. Жанара сіз продажный журналист болып баражатсыз. Сізде руханиятты емес пайданы алға қойған сияқтысыз. Дариға тек актриса ретінде ұнайды. Адамгершілігіне көз жеткізе алмадым.",neu,low,kk,Va2EsJSjRoM,68,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.541311,True,frozen_training,,
UgzSwmhTtxLghkz0X6d4AaABAg,"Зачем вам его позиция о войне, он комик артист,а не военный,или же политик",neg,mono,ru,U1A2ZrXEwxE,15,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.78121,False,frozen_training,,
UgwBPywuv4B5a6hDDUx4AaABAg,"Бляяя, люди вам реально нравиться это безобразие 😅",pos,mono,ru,qf-EDQr5W0w,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.681034,False,outside_frozen_training,,
UgzO10QkM_CuUag_VU54AaABAg,"Видно из речи молодых наркош, да и они сами говорят, что в принципе из обеспеченных или по крайней мере не бедствующих семей... Это все от упадка духовности, моральности и нравственности в нашем обществе. На уровне семьи эти вещи не культивируются ща ненадобностью. Только одна мерила успеха- материальное.",neu,mono,ru,i9znMTmqWMc,47,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.562253,True,frozen_training,,
UgwbM9EiPvqI412mUJJ4AaABAg,Алла разы болсын Аңсаған дамый бер каждый раз әңгімені олтіресің 😂😂😂,pos,low,kk,lF8WjnpGM14,10,enriched,human,reviewer_A,,,pos,0.66458,False,human_holdout,,
Ugw_0wl5zEc02-_BXnF4AaABAg,"Тәуекел аға, где приобрести такую двойку, которая на вас?!",neu,med,ru,3Twb3mKi0k8,9,enriched,human,reviewer_A,,,neu,0.587323,True,human_holdout,,
UgxIVYd2B2UYLAHpvQp4AaABAg,Ха ха ха! Мафия бессмертна! Аллаху акбар! Аллаху акбар! Аллаху акбар! Ауминь ауминь ауминь! 666! Ха ха ха! 😂😂😂😮😮😮🎉🎉🎉❤❤❤💙💙💙🏳️‍🌈🏳️‍🌈🏳️‍🌈🌈🌈👺👺👺👹👹👹,pos,high,ru,i6oDkkHm0HI,17,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.602565,False,outside_frozen_training,,
Ugy_8wtlCF-YnJTgF0h4AaABAg,Өте жақсы подкаст. Смешно и грустно одновременно😢,neg,med,ru,P8cPGHIjM7o,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.91102,False,frozen_training,,
Ugw7EtQ-YfhrhpjtQ_p4AaABAg,Сонлыктан усы омирде жаксы жасайк бреу айткан коринген нарсеге исенбендер,neu,med,ru,SyOU3EVzr20,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.454185,True,outside_frozen_training,,
UgxxYh7sMP7d_rWL9Fh4AaABAg,Ха ха ха! Мафия и проституция бессмертна! 😂😂😂 Аллаху акбар! Аллаху акбар! Аллаху акбар! Ауминь ауминь ауминь! 666! Ха ха ха! 😂😂😂😮😮😮🎉🎉🎉❤❤❤💙💙💙🏳️‍🌈🏳️‍🌈🏳️‍🌈🏳️‍🌈🏳️‍🌈🌈🌈👺👺👺👹👹👹,pos,med,ru,mUh62DzcU_Q,19,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.438022,True,outside_frozen_training,,
UgyS0O_IsGJK0KOni-V4AaABAg,Қайрат Құдайбергенов қайда? Вы же друзья были.,neu,high,ru,dCCNmla8a7Y,7,enriched,human,reviewer_A,,,neg,0.468303,True,human_holdout,,
UgxIANICxUy-iPDHF2t4AaABAg,орысша шүлдірлеп ұят Қазақтар ана тілін мемлекеттік тілді құрметтемеген штраф салса адамдар басқаша бооармеді әттең если что те кто накинутся пишу им русский я хорошо знаю и разговормвая свободно как говорится өз тіліңе адал бол өзге тілді құрметте,neu,high,kk,kuo9BY2AF3g,38,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.434763,True,frozen_training,,
UgwBCNaDtvOMO7YTa4N4AaABAg,"Жаным такая❤️когда внешняя и внутренняя красота сошлись в одном человеке, высокая ответственность перед обществом, железная хватка, имеет детскую непосредственность. Будь счастлива, моя хорошая ❤️",pos,low,ru,8fDPF2SKBxM,24,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.895207,False,frozen_training,,
Ugw73mCyIIfhMG0bghB4AaABAg,Телефоны жоқ болса қалай сториз салған,neu,low,kk,WlD1k76N_bU,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.616799,False,frozen_training,,
Ugw0ASEonZaBMEH1SV14AaABAg,"Мантуға жыны келетін бірі менмін, туб больница ортасында дәрі беріп сенделтіп қойған, Құдай сақтасын, расында ештеңе болмаған еді😢😢😢",neg,low,kk,KUMQdU6zpAQ,18,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.515868,True,outside_frozen_training,,
UgwZtejYCXYKpTBm5IJ4AaABAg,"Мына журналис те өте нашар. Всегда смотрю не, такие глупые вопросы, ошақ қасы, төсек айналасы. Өте сауатсыз екен. Осы интервью мен не айтқысы келді екен",neg,med,kk,heBbNw2ZO0w,25,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.852714,False,outside_frozen_training,,
Ugxt1BONXPcH13ObuNh4AaABAg,Осы Амина апаға дене саулық бойына қуат берсін,pos,mono,kk,x3ibT8DJzBA,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.492332,True,frozen_training,,
Ugwm3aDAKIrIjzAF-o94AaABAg,Кто поёт под кого танцуют ❤,pos,mono,ru,a1cDRMDe83I,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.618706,False,outside_frozen_training,,
UgyLitEWBq3Bz4Egby14AaABAg,Кіші жүз который боится конфликтов?! Нонсенс 😂 пойду маме расскажу Кіші жүз она у меня,pos,med,ru,1Mg7trENuNg,14,enriched,human,reviewer_A,,,neu,0.408292,True,human_holdout,,
UgwQbD27av8h8cbA3F94AaABAg,"Халыкты алдаған шайтан дар,урылар Нурсултан аулети Сараның оли тири екенин жасырған халыктын каргысына ушырагадыктан",neg,low,kk,IT31RA_xfPw,15,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.580895,True,frozen_training,,
Ugzlm1eGy7yBTqB4Ott4AaABAg,52 мин калай өткенін білмейді калдым маке ереке осындай позитивный жігіттерді шакырғандарына рахмғт👏🏻👏🏻👏🏻,pos,low,kk,uMjQdiHwm74,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.526395,True,frozen_training,,
UgyuaBr2n5p_uLiJPQN4AaABAg,Мен Жалғас Срайыл менде де тоже болған мен барайын айтамын,neu,med,kk,FoD3kTwy4JI,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.507846,True,outside_frozen_training,,
UgxDJ__pxnwLxf3V0XR4AaABAg,Жалеп екени коринип тұр шшс,neg,mono,kk,WlD1k76N_bU,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.669364,False,frozen_training,,
Ugw1Nagg_sZRl0LeSnB4AaABAg,"Ассалому алайкум. Привет вам из Узбекистана. Казакстан, всё отлично. Молодцы ❤❤❤",pos,low,ru,mk_Hh4THd_U,10,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.903919,False,outside_frozen_training,,
Ugy9g9wgqovmUn2bjqh4AaABAg,Келесі шығарылымда аталған адамдардың суретін шығарыңыздаршы. Кім екенін танымай шатасып жаьырмыз. Ал подкаст өте сапалы болған🎉🎉,pos,mono,kk,-4hUqqm7pr0,16,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.686919,False,outside_frozen_training,,
UgyYiaNyNWeK2-a8rkN4AaABAg,"Лав стори Каны и Айдины = кино: он простой парень со здравыми мыслями на жизнь и будущее, готовый развиваться в современном обществе, но при этом не забывая свои корни и происхождение, начинает карьеру с нуля и знакомится с девушкой из другого (высшего - Меладзе) общества. Она: живет заграницей, работает и видит свое будущее в крупной фирме с успешной карьерой (дети после 35!!) и т.п. От одиночества одним вечером даёт себе ""слабину"" и пишет незнакомому парню, просто наобум. И тут парень, нагыз батыр сиякты, оз колына алып шешим кабылдайды. Обещает и приезжает за ней. Завоевывает сердце девушки, знакомит с обычаями, традициями и устоями казахского народа (от которых она незаметно для себя отдалялась), тем самым переворачивая ее мир и планы на жизнь. В это время она понимает, что он тот самый принц, который настоящий, а не с обложки. Ради него жертвует всем и готова идти вперед с ним бок о бок. Но это не есть шаг назад, так как он становится успешным (вдохновленный своей половинкой, за кадром она много ему советует и подсказывает), а она же рожает сына. Парень непромах (помним, что он здравый!) и готов меняться, развиваться. к примеру, он обращается к психологу, что раньше для него было дикостью, открывает многое из западного мира. Герой фильма - парень, но серый кардинал - она (голова-шея).",neu,low,ru,MtWWvuqq7Eo,210,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.56237,True,frozen_training,,
UgxiPuUcje0LbK4qaS94AaABAg,"Гуджанның бөлмесі таза болу керек деп. Киімдерін жеке заттарын сәл де болса жинастырып, лақтырып әр бұрышқа носкиін бір бірден лақтырып кетпеу керек екенін үйрету керек. Әр адам тазалықты, жеке заттарын жинастырып жүруді білу керек. Ол қыз болсын, ұл болсын. Мәңгі бақи қасында анасы, әйелі жүрмеуі мүмкін еркектің. Өмірде әр түрлі ситуация болады! Жалғыз өзі түруы мүмкін. Сонда қалай өмір сүред ол. Ер балдардың бәрін бытовой инвалид қылып тәрбиелеп тастаған. Өз өздеріне элементарный заттарда самообслуживание жасай алмайды. Сол себепті қыз баланы міндетті, қыз бала жинау керек, қыз бала бүйту керек сүйту керек деп кішкентайынан миын жеп бүкіл жауапкершілікті мойнына арта бермей, ер баланы да үйрету керек сондай дағдыларға!!",neu,low,kk,H7WYMAHIOTE,107,enriched,human,reviewer_A,,,neu,0.530772,True,human_holdout,,
Ugy3ONyL1himNkyTB3l4AaABAg,"Мен хоро кинога жатып калгам😂😂😂, еле тек основано на реальных событияхко😂😂😂",neu,med,ru,4_zQuScH9wQ,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.524312,True,frozen_training,,
Ugz95GPhZ556DGsGlkN4AaABAg,Ханым по знаку зодияка кандай тауешкі емеспа,neu,high,kk,cDewemM3MY4,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.657771,False,frozen_training,,
UgzPw8ZSSiMXxR-wYFN4AaABAg,Маргулан - Человек-Шедевр! Не перестаёт удивлять!,pos,mono,ru,Cmlbs-yLacU,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.906219,False,frozen_training,,
UgxUbTT2GzM9HfU0CAB4AaABAg,Джузи келсінші прасмотор паталок болвд,neu,high,ru,LvypS01UNs8,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.579279,True,frozen_training,,
UgwlVx5y5AZFx2A8ExN4AaABAg,"Хочется чтобы больше таких людей показывали, грамотных, начитанных, у которых есть своя точка зрения, которые высказывают своё мнение, а не навязывают его. Мы сами делаем популярными всяких странных личностей, людям неинтересно слушать грамотных людей. Чем он смешнее и глупее, тем он популярнее, и это печально. Жігіттерге үлкен рахмет, поткаст қызықты болды, айтқандары өте орынды және артық ештеңе айтпады, сәттілік тілеймін.",neg,med,ru,5_GnBoxWKjQ,60,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.79632,False,frozen_training,,
UgzUAJKmmSfnWiyHOkB4AaABAg,"иногда Ерсі Даниярдың әзілдері, слишком лишнее болтает",neg,high,ru,ntlF0G7nJwE,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.731618,False,frozen_training,,
UgxM1t_xL8HQ48RXRcF4AaABAg,А Димаш Кудайберген занимался тхэквондо 😅😊,neu,med,kk,9pt1tWI1txM,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.555713,True,frozen_training,,
UgyRtc43G96ijWltwXR4AaABAg,"Не переживайте ребята за язык,среди говорящих на казахском больше общения,на генном уровне язык у вас возродится,местные казахи свободно говорят на двух и трёх языках.Омир жолдарына сэттилик, амандык",neu,low,ru,Di2iXcQvTME,31,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.499231,True,frozen_training,,
Ugwk1bHHG5An3fxucd54AaABAg,"*Ассалаумағалайкум осы үйдің карказын тұрғызуға қанша ақша кетті екен,ішкі ремонтты санамағанда?*",neu,low,kk,f0Dw2xg3jmk,12,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.58063,True,frozen_training,,
UgweSScsc2r5MsrLwil4AaABAg,"Надо все ""нажитое непосильным😢 трудом"" конфисковать, не только у колбасы, но и у его ненасытной семейки и всех судить за коррупцию. Вор должен сидеть в тюрьме и это истина. Мы никак не добьемся справедливого наказания этих казнокрадов, ограбивших свой народ, лишивших нас достойной жизни. Ждем, что Аллах их накажет, нам не дождаться и не увидеть, когда вымрет эта ненасытная семейка.",neg,low,ru,xzeLdYzW9-s,60,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.836019,False,frozen_training,,
Ugws-TElltHEkCXZtYF4AaABAg,Бишарашки в Индии: 10/10 Кеше ғана кинотеатрдан көріп келдім ұнады 🔥❤️,pos,med,kk,LMzpJ6T0DL8,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.760423,False,outside_frozen_training,,
Ugz2zXc1H9GB_uLbxsp4AaABAg,Еркектин бари ужастиктен коркады и еще машинада жалгыз келе жатып артына карауга коркады😂😂😂,neu,med,ru,4_zQuScH9wQ,13,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.400689,True,frozen_training,,
UgzQcvOn54Mj2PW44at4AaABAg,Ананайын данек кызым омуруно береке.,neu,med,kk,SyOU3EVzr20,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.373202,True,outside_frozen_training,,
UgyRpK-GROs9xiKCJ9l4AaABAg,"Мяяя не айтады мвна подкастта деп коям ,оказывается кызык екенгой но кішкене коркынышты,но не буду боятся.Аллах ұлық",neg,high,kk,P7xE8HKkAlM,19,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.394836,True,outside_frozen_training,,
UgyiVaGYLPjMELHWV4R4AaABAg,"Не орыс емес не казак емес , еки создин басын косалмацдыгой",neg,low,kk,yEVF-sMq9g0,10,enriched,human,reviewer_A,,,neg,0.422161,True,human_holdout,,
Ugwy6KuMw_l6UeD-q7B4AaABAg,"""Zangerler palatasi"" атынан жазып отырмын. Себебі, мен осы Палата басқармасының төрайымымын.",neu,low,kk,D3C8Yckcaa8,11,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.768462,False,frozen_training,,
UgwqQ-U1Mexi9RXcgyx4AaABAg,Данияр бір кешірім сұрап жіберсең артық етпейді,neu,mono,kk,zWmR7JHdZUU,7,enriched,human,reviewer_A,,,neg,0.461079,True,human_holdout,,
UgyF6mimVlHgkYGuiJV4AaABAg,Жазира ханым Марат аганын айелы ма,neu,low,kk,b2SowuDp9B8,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.502605,True,frozen_training,,
Ugwu-1YgULUE1wN23xF4AaABAg,Кім 2024де көріп қайта 2025соңында қайта көріп жатыр😅😂,neu,mono,kk,HgnaaWHD_nk,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.70621,False,outside_frozen_training,,
Ugw-4JbhtRRikqKb9Gx4AaABAg,"Давно говорил, ещё с 90-х, армия, которая не воюет обречена. Армию мне не жалко, остаются близкие. Близкие - люди кто в размере моих объятий.",neu,mono,ru,0LLTVBsC56M,23,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.442322,True,outside_frozen_training,,
UgxxWUDQzHj0ykFqJgV4AaABAg,"Автор! Почемы вы постоянно подчёркиваете что в Астане холодно, а в Алмате в свитере ходите. Не надо так поступать.Неприлично.Хотя прошёл год .Высказываю своё мнение",neg,mono,ru,mk_Hh4THd_U,26,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.851898,False,outside_frozen_training,,
UgwMgG0Co9K4UBB-XN14AaABAg,Камерасы жақсы Самсунгтің по сравнению с Айфонушкой,neu,med,ru,nGyMAPSZATI,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.79552,False,frozen_training,,
Ugyw_YS26JfmJS-75L54AaABAg,"Сэй мо красавица, өнеріне сахналық стиліне,сөз саптауына мүлдем наразылығым жоқ! Қазақстанды ғана танытып қана қоймай өзі жеке тұлға ретінде бүткіл әлемнің есінде қалатындай дәрежеге жетсін! Бірақ,бірақ Асха концертіме шығып бере қойшы(БЕСПЛАТНО)дегенге отказ бергені үшін қаңқу әңгіме айтып кеткені адами жағынан қәте кетті(өз ойым)хотя сол ситуацияға дейін Сэй мо білді ол екеуі якобы жүрді….Бірақ кім біледі олар қай кезде жүрді,мүмкін Асха әйелінен бөлек кеткенде жүрді. Әйелі екеуі өте жиі бөлек кетіп,бірақ ажыраспайды. Концертіне шығып бере алмағанына тым қызу қандылықпен ашуға салынып,ел алдында бүткіл карьерасын құртып жібергісі келді. Женский солидарность көріп тұрғаным жоқ мүлдем,ол бұл ситуацияға дейін білді Асханың секретін!Егер женский солдарность ретінде айтса неге өз концертіне шақырмақшы болды!!!Оның өнерін өзі жағынан продвигать етуді тоқтатар еді шынымен елдің көзін ашқысы келсе…Асха отказ берді, бұл ашуланып,әрі қарай достаспауды шешіп айта салды. Әлде бұл ЖЕКЕ КОНЦЕРТ АЛДЫНДАҒЫ ӨЗІНЕ ЖАСАҒАН ХАЙП ПА ???",neu,low,kk,R1K99ibjwRY,152,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.445417,True,frozen_training,,
UgwLW1vVZZ8DTRf2TM94AaABAg,"После выпуска со смагуловым вообще не понятно чо вы от алдика хотели, докопались жан жактан",neg,med,ru,tiCpRMTarzk,15,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.70251,False,frozen_training,,
UgzD2HNq4woQob9M9914AaABAg,Мынау алдында Асқардың айтқаны емеспа сол Гарри екенғо ия,neu,mono,kk,d_a4gOV4BLw,9,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.573817,True,frozen_training,,
Ugzfvt7uEPFHHc0OBHV4AaABAg,Дастур деген создун мааниси кандай?,neu,high,ru,TdwUfSnjbn4,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.583962,True,outside_frozen_training,,
UgyDt__eZFG38ARzJXF4AaABAg,Фу актерство канеш слезы анау-мынау😂,pos,med,ru,Ojshj5Ada10,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.403003,True,frozen_training,,
UgzA5uiZ5KuRtY_geBR4AaABAg,С грустью светлой любовь и уважение народа светлой памяти к ДМ Кунаеву❤❤❤,pos,low,ru,i6oDkkHm0HI,12,enriched,human,reviewer_A,,,pos,0.707364,False,human_holdout,,
Ugx6shXO6TUDXmyhtLV4AaABAg,"Жаргон у маман волшебный, «я гоню», «как sука» 🗿",pos,low,ru,W7y5gO4upmg,8,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.880075,False,frozen_training,,
UgxgvDWlkpxm19js6_Z4AaABAg,"Мәә мына кісіні көрмеппін, жақсы кісі сияқты ғой,дұрыс тема айтып отыр А еще с каждым подкастом мы уже традиционно слушаем хоть одну историю про сонный паралич,неотъемлимая часть выпусков получается😅",pos,med,ru,m6Qxcd9kK1I,31,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.466978,True,outside_frozen_training,,
UgytTqWCbBG04RAPoyV4AaABAg,Не истейик жинаб берейикпа баланг хайфажоргой😂,neu,med,kk,MaH33Iduxv8,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.500112,True,frozen_training,,
Ugz3kA0s9uWRIu9z7kZ4AaABAg,Ассаламагалейкум Как можно связаться с Ильхам ака,neu,low,ru,sbXYf7LnI7U,7,enriched,human,reviewer_A,,,neu,0.854477,False,human_holdout,,
UgxBDGfsXr24WWchQrR4AaABAg,"Мляяя, сьемкадан кейн ошип алу керек еді... ошіп оттындар ар жакта жиги... жаксы эфирды куртып алдындар)",neg,low,kk,L9DIuJaBAmM,16,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.353512,True,frozen_training,,
UgxtQr8DsS8hyrQp0wx4AaABAg,"Мансурмен Акерке жуп болып кетпесе болар еди,от ненависти до любви один шаг.",neg,high,kk,KBx4KZAbC0A,13,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.506041,True,outside_frozen_training,,
UgzFpL205lokEU6l6Jx4AaABAg,"Жане шакырынызшыыы Марат ага😂, Кулкиден олдик😊",pos,low,kk,uMjQdiHwm74,6,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.496558,True,frozen_training,,
UgxwbNh-tpgWwUza8il4AaABAg,3 номерди англияга тастап кету керек еди.,neu,low,kk,qZwu-uXyKH8,6,enriched,human,reviewer_A,,,neg,0.536997,True,human_holdout,,
Ugyx1pI8WbPvjUET7_d4AaABAg,"У нас в ауле есть род/ру Қарасарт. Это СКО, Айыртауский р-н. Мәдениет ауылы (сейчас Қарасай-батыр).",neu,med,ru,TYDA3lpqLfg,18,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neu,0.80061,False,frozen_training,,
UgwKjVnPgF3Bbo6YAsZ4AaABAg,"Двое парней пьяные дали показание и ее посадили,может наоборот ,видимо менты взяли бабло и ее посадили ,понятно так часто менты,прокурор,судья в деньгах в таких случаях. Так смешно 2 парня против 1 девушки ,деньги играют роль",neg,mono,ru,IkNUGh17_yA,36,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.482712,True,frozen_training,,
Ugyo9IgMnVeedRKgtWp4AaABAg,Күле берген ерси екен нормально отыра алмайды,neg,med,kk,heBbNw2ZO0w,7,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,neg,0.463583,True,outside_frozen_training,,
Ugyd1xENGKroh3GOx-V4AaABAg,Соңғы 5 секундтағы Галаның түрііі…. Ыыым😅,pos,mono,kk,R1K99ibjwRY,5,enriched,automatic_model,,cardiffnlp/twitter-xlm-roberta-base-sentiment,f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8,pos,0.473145,True,frozen_training,,
````

</details>

<a id="source-reports-history-silver-v1-project-plan-md"></a>

<details>
<summary>reports/history/silver_v1/PROJECT_PLAN.md</summary>

SHA-256: `31f08875d0c87f8b9758201b220467e75cf6176c9e95a7bd2fcc4969e8ceb6c7`

````markdown
> Historical experiment. Current results: [human_v2](../../final_report.md).


# Historical Project Plan Status

Snapshot: 1 December 2026, before completing the additional 900 manual decisions.
The user had approved automatic training labels with validation against 100 manual
examples and no mandatory second annotator.

| Weeks | Snapshot status | Evidence |
|---|---|---|
| 1–2 | Complete | Literature, research question, H1–H3, sources and guide |
| 3–4 | Complete under the agreed method | Cleaning and anonymization; 1,000 decisions with 100 human and 900 automatic sources |
| 5–6 | Baselines and validation complete | Metrics, confusion matrices and automated–human checks; human–human κ not required |
| 7–8 | Complete for a frozen encoder | Shared XLM-R linear-probe protocol, not fine-tuning |
| 9–10 | Complete with limitations | Eight systems, grouped CV/holdout, 16 paired comparisons and bootstrap intervals; no significant differences after Holm |
| 11–12 | Complete | Class errors, density, length and 12 qualitative cases |
| 13–15 | Materials prepared; actual defense unverified | Report, four notebooks, figures, tables and local presentation draft |

Automatic training labels and the human test remain distinct. Teacher agreement on
96 usable manual examples is 62/96 (64.6%, κ=0.455), a quality limitation rather than
a requirement to recruit a second person. An integrated partner comparison would
require shared data/predictions and partitions.
````

</details>

<a id="source-reports-history-silver-v1-readme-md"></a>

<details>
<summary>reports/history/silver_v1/README.md</summary>

SHA-256: `ed6aa612af69669f1355c49d32ddaa8570fbb9c29ba9d40cc32eb07af05f1ed2`

````markdown
> Historical experiment. Current results: [human_v2](../../final_report.md).


# Historical Kazakh–Russian Sentiment Experiment · silver_v1

This snapshot predates the completed 900-comment manual queue. Training targets are
automatic silver labels; the main evaluation uses 96 usable human decisions from
100 blind reviews by one person. The complete annotation export at this stage contains
100 human and 900 automatic decisions, with explicit sources.

## Presentation notebooks

1. [Data and protocol](notebooks/01_data_and_protocol.ipynb).
2. [Eight-system comparison](notebooks/02_model_comparison.ipynb).
3. [Error analysis](notebooks/03_error_analysis.ipynb).
4. [Retraining and demo](notebooks/04_training_and_demo.ipynb).

These are historical snapshots. Use the current notebooks at the repository root for
human_v2. Archived notebooks retain old outputs and may use shared export destinations;
do not rerun them over current presentation artifacts.

## Results

| Representation | Classifier | Silver CV macro-F1 | Human accuracy | Human macro precision | Human macro recall | Human macro-F1 |
|---|---|---:|---:|---:|---:|---:|
| Word TF-IDF | logreg | 0.432 | 0.490 | 0.471 | 0.494 | 0.466 |
| Word TF-IDF | svm | 0.402 | 0.438 | 0.408 | 0.425 | 0.407 |
| Character TF-IDF | logreg | 0.561 | 0.594 | 0.583 | 0.581 | 0.564 |
| Character TF-IDF | svm | 0.533 | 0.573 | 0.562 | 0.572 | 0.550 |
| fastText | logreg | 0.574 | 0.562 | 0.427 | 0.450 | 0.427 |
| fastText | svm | 0.571 | 0.552 | 0.458 | 0.454 | 0.445 |
| Frozen XLM-R | logreg | 0.505 | 0.490 | 0.478 | 0.443 | 0.431 |
| Frozen XLM-R | svm | 0.524 | 0.531 | 0.448 | 0.445 | 0.425 |

The highest observed human macro-F1 is 0.564 for character TF-IDF + LR; accuracy is
0.594. No difference is significant after Holm correction over 16 comparisons.
Training contains 557 silver rows, CV has 475 OOF rows and an internal 82-row split
is excluded from CV. The final refit uses all 557 rows. The human holdout is disjoint
by video and has 96 comments from 74 videos.

## Reproduction and structure

Run commands from the repository root. Install `requirements-notebooks.txt` for
lightweight notebook use and `requirements.txt` for the complete model stack.
fastText requires `data/interim/corpus_clean.jsonl` and `batches/manifest.csv`;
XLM-R requires the pinned local checkpoint. Use `PYTHONHASHSEED=2026` for fastText.
All sampled IDs are excluded from fastText pretraining, and the corrected protocol
allows only training videos. The encoder is frozen, mean-pooled and limited to 256 tokens.
TF-IDF is trained inside the split; both classifiers use C=1 and class weights.

`src/collect`, `preprocess`, `annotate`, `features`, `models` and `eval` provide the
reusable pipeline; `src/legacy` contains older pilot and prompt tools. Primary manual
evaluation artifacts are in `data/labeled/human_review`, historical automatic review
artifacts in `auxiliary_review`. Raw/interim data, credentials and model caches stay local.
Reports, figures and tables are retained with this snapshot.

## Limitations

The main sample is density-enriched. Density is dictionary-based, not manual
token-level annotation. One human supplied the reference decisions; the agreed
method does not require a second annotator, and human–human agreement was not measured.
The Cardiff teacher agrees with 62/96 usable manual decisions (κ=0.455). The high-density
human subgroup has only 11 comments. These scores do not establish transformer or
baseline superiority beyond this experimental setting.
````

</details>

<a id="source-reports-history-silver-v1-reports-annotation-completion-md"></a>

<details>
<summary>reports/history/silver_v1/reports/annotation_completion.md</summary>

SHA-256: `d142e6cdbbaa6d6f7473a7c0341ca21b2fec615ad9e981e1f459c7499351a14b`

````markdown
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
````

</details>

<a id="source-reports-history-silver-v1-reports-defense-notes-md"></a>

<details>
<summary>reports/history/silver_v1/reports/defense_notes.md</summary>

SHA-256: `f4b2fe891ba51eb8844c0bd29f81aa7ce8bcc871d892616d8618fc7c0e4c8115`

````markdown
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
````

</details>

<a id="source-reports-history-silver-v1-reports-final-report-md"></a>

<details>
<summary>reports/history/silver_v1/reports/final_report.md</summary>

SHA-256: `6c8f294b893e046fddcb1f61cf19dba95012db294b2ec4b9ba72618240523ad5`

````markdown
> Historical experiment. Current results: [human_v2](../../../final_report.md).


# Kazakh–Russian YouTube Sentiment Classification · silver_v1

Yeskendir Kaldybek · historical report for Weeks 1–15

## Summary and research question

Word/character TF-IDF, fastText and frozen XLM-R are each paired with two linear
classifiers. fastText + LR leads grouped silver CV (0.574); character TF-IDF + LR
leads the human holdout (0.564). No comparison is significant after Holm correction
over 16 tests at 0.05. The research question asks how representation affects positive,
negative and neutral classification, and whether the differences vary with mixing density.

The literature covers code-switching and multilingual representations. KazNERD and
KazParC concern NER and translation; density-stratified YouTube sentiment evaluation
complements review-based and language-identification resources.

## Data, models and evaluation

The main raw pool has 51,425 unique comments; 42,497 remain after deduplication,
spam filtering and anonymization. Author fields are removed, URLs/mentions replaced
by placeholders, whitespace normalized and comments without letters excluded. Emoji
are retained during cleaning; word representations select alphabetic tokens.

The sample has 1,000 comments: 150 uniform and 850 density-enriched. Sentiment training
labels are automatic. An independently blind human subset supplies the main evaluation;
agreement and Cohen's κ are reported with their limitations.

Word TF-IDF uses 1–2 grams; character TF-IDF uses within-word 3–5 grams. fastText
averages token vectors, fitted separately on unlabeled training-video text. Frozen
XLM-R averages contextual embeddings. Both linear classifiers use class weights.
Final classifiers train on 557 silver comments; five folds provide 475 OOF predictions.
The main human holdout has 96 comments from 74 video-disjoint sources. TF-IDF is fitted
inside each training partition. Paired tests swap whole video blocks; 10,000 draws,
video-bootstrap intervals and Holm correction cover 16 comparisons. CV is descriptive.

## Results

| Representation | Classifier | Silver CV macro-F1 | Human accuracy | Human macro precision | Human macro recall | Human macro-F1 |
|---|---|---:|---:|---:|---:|---:|
| Word TF-IDF | logreg | 0.432 | 0.490 | 0.471 | 0.494 | 0.466 |
| Word TF-IDF | svm | 0.402 | 0.438 | 0.408 | 0.425 | 0.407 |
| Character TF-IDF | logreg | 0.561 | 0.594 | 0.583 | 0.581 | 0.564 |
| Character TF-IDF | svm | 0.533 | 0.573 | 0.562 | 0.572 | 0.550 |
| fastText | logreg | 0.574 | 0.562 | 0.427 | 0.450 | 0.427 |
| fastText | svm | 0.571 | 0.552 | 0.458 | 0.454 | 0.445 |
| Frozen XLM-R | logreg | 0.505 | 0.490 | 0.478 | 0.443 | 0.431 |
| Frozen XLM-R | svm | 0.524 | 0.531 | 0.448 | 0.445 | 0.425 |

A constant majority label gives accuracy 0.479 and macro-F1 0.216 on this holdout.
Character TF-IDF + LR exceeds fastText + LR by 0.137 macro-F1, with Holm p=0.600.
The point-estimate ranking describes this sample rather than established superiority.

## Error analysis

Character TF-IDF + LR recognizes 8/16 negative comments; word TF-IDF recognizes 9,
fastText 0 and XLM-R 3. fastText predicts neutral for 15 negatives; XLM-R does so for
12. Good positive-class accuracy coexists with this negative-class bias.

Reviewed character-TF-IDF errors include a short wish for happiness, informal Kazakh
spelling, slang, context-dependent emoji and mixed sentiment. One row is mainly Uzbek,
exposing a language-filter boundary. The leader remains unchanged on the shared
human/automatic-review subset. Selected cases illustrate mechanisms, not prevalence.

Frozen language counts support density analysis for 83 comments. Character TF-IDF + LR
scores 0.624 in `mono`, 0.626 in `low`, 0.459 in `med` and 0.361 in `high`. The high
group has 11 examples, including two negatives. The ≤6-word group has only one negative.
These composition differences limit cross-group conclusions. The archived XLM-R PCA
is illustrative; its first two components explain 37.2% of variance.

## Hypotheses and limitations

| Hypothesis | Historical finding |
|---|---|
| H1: frozen XLM-R has higher macro-F1 | Not supported; character TF-IDF leads the point estimates on both reviews. |
| H2: the transformer advantage decreases with mixing | The XLM-R − character-TF-IDF gap changes from −0.143 in `mono` to +0.022 in `high`; it does not establish a stable decrease. |
| H3: fastText degrades less as mixing rises | The `mono`→`high` drop is about 0.263 for fastText and character TF-IDF, versus 0.104 for word TF-IDF; LR point estimates do not support H3. |

Automatic-label noise, a small human test, different subgroup composition and
dictionary errors on names, borrowings and related languages limit the conclusions.
Density-enriched proportions describe the sample rather than natural prevalence.
The experiment compares frozen representations with linear probes. The collaborator's
preprocessing comparison is separate. Reproduction uses frozen partitions and saved
predictions; raw comments and working annotation sheets remain local.
````

</details>

<a id="source-reports-history-silver-v1-reports-plan-audit-md"></a>

<details>
<summary>reports/history/silver_v1/reports/plan_audit.md</summary>

SHA-256: `223bda88d3d962a8b655c3519aa73f3ca0be89fa83f30771680a7100be9167ef`

````markdown
> Historical experiment. Current results: [human_v2](../../../final_report.md).


# Historical Plan Audit

1 December 2026. This snapshot checks code, data, frozen predictions, metrics and
executed notebooks. Materials do not establish external submission or a completed defense.

The user approved automatic sentiment labels with validation against 100 human
examples, without a second annotator. Under that protocol, experimental deliverables
for Weeks 1–12 were present. Weeks 13–15 had a report, presentation materials and
notebooks; the actual defense was not verified.

The 1,000-row export at the time had 100 human and 900 automatic decisions. Training
used 557 silver rows, CV supplied 475 OOF predictions, and the main human test had
96 decisions from 74 video-disjoint sources: 46 positive, 16 negative and 34 neutral,
with four additional human skips. Source fields were `human` and `reviewer_A` for the test.

Character TF-IDF + LR had macro-F1 0.5639565 and accuracy 57/96=0.59375. No paired
comparison was significant after Holm correction. fastText + LR recognized none of
16 negative comments, compared with eight for character TF-IDF. Density analysis
covered 83 comments; only 11 were high-density.

Automated–human agreement was 62/96 (κ=0.455); human–human agreement was not measured.
Fully manual training labels and a second independent person were not required by
the approved method at that point. Final slide assembly and the actual presentation
remained part of Weeks 13–15. A separate partner comparison would need shared data,
predictions and protocol. No automatic label was presented as human annotation.
````

</details>

<a id="source-reports-history-silver-v1-reports-tables-annotation-summary-json"></a>

<details>
<summary>reports/history/silver_v1/reports/tables/annotation_summary.json</summary>

SHA-256: `2d040672e891f3e293180f63c7cde81f045e712c7503e65dec44c3e6d9a90d77`

````json
{
  "total": 1000,
  "label_sources": {
    "automatic_model": 900,
    "human": 100
  },
  "sentiment": {
    "neu": 344,
    "pos": 369,
    "neg": 283,
    "skip": 4
  },
  "roles": {
    "frozen_training": 557,
    "outside_frozen_training": 342,
    "human_holdout": 96,
    "excluded": 5
  },
  "low_confidence_automatic": 500,
  "reference_n": 96,
  "reference_matches": 62,
  "reference_agreement": 0.6458333333333334,
  "reference_kappa": 0.4554554554554554,
  "model": "cardiffnlp/twitter-xlm-roberta-base-sentiment",
  "revision": "f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8",
  "rerun_matches": 1000
}
````

</details>

<a id="source-reports-history-silver-v1-reports-tables-density-metrics-csv"></a>

<details>
<summary>reports/history/silver_v1/reports/tables/density_metrics.csv</summary>

SHA-256: `6de1c43e1d147328753df47180e46fed67d85382e86d57c5089d695b854acdca`

````csv
group,n,videos,pos,neg,neu,tfidf_word,tfidf_char,fasttext,xlmr
mono,24,24,16,3,5,0.43697729988052575,0.6243469174503656,0.4793650793650794,0.48130718954248364
low,28,28,10,6,12,0.4936507936507937,0.6264387464387465,0.4268077601410935,0.4295220810647307
med,20,19,8,3,9,0.45925925925925926,0.4588744588744588,0.4080267558528428,0.34057971014492755
high,11,11,5,2,4,0.3333333333333333,0.3611111111111111,0.21645021645021645,0.3833333333333333
````

</details>

<a id="source-reports-history-silver-v1-reports-tables-input-sha256-json"></a>

<details>
<summary>reports/history/silver_v1/reports/tables/input_sha256.json</summary>

SHA-256: `70454019398dbfd3e4464691cb7e47200d58fcf658144e81d12b0747b33338af`

````json
{
  "data\\labeled\\corpus_silver_train.csv": "e3b2d70129b75b7e62e04393689a02122c22321055093798284f9bf52391dd10",
  "data\\labeled\\folds_silver.json": "4c9808b7a7d8b8e491bfad53ae8ad7385bd63c1b43e1e4ba5362df5eec8d511c",
  "data\\labeled\\density_word_counts.csv": "65fb229da02a5ca9c64ffbfd69b73a89a4aa1f118d1ec83bc4179bed6d5569b6",
  "data\\labeled\\predictions_sprint5_grouped_silver_cv.csv": "f4ff9296df09e0751ee1e8b12aa8ba8ef385a4ad134d3cb62832de8827636bf3",
  "data\\labeled\\human_review\\annotations.csv": "0ee2e3b4de19c6e5d8c95906076940da367e01d5d41bef6f2c2ae80e8cb0510d",
  "data\\labeled\\human_review\\holdout.csv": "f94dbee64c4d489fcb5776dc28b8ccd6e6345055b8523c78c19b61f653fc9251",
  "data\\labeled\\human_review\\predictions.csv": "841097721bf2a154780d9e15a5da185ac26b915f7d9d97b6b1f2f31ae6c0a274"
}
````

</details>

<a id="source-reports-history-silver-v1-reports-tables-length-metrics-csv"></a>

<details>
<summary>reports/history/silver_v1/reports/tables/length_metrics.csv</summary>

SHA-256: `cdd383490c012f0bdc3e3b12aa9299a44122283a86c14fba2edaf39169b66ccd`

````csv
group,n,videos,pos,neg,neu,tfidf_word,tfidf_char,fasttext,xlmr
<=6 words,21,21,11,1,9,0.4184615384615385,0.5019607843137255,0.5767195767195767,0.5090909090909091
7-15 words,52,42,26,10,16,0.44490740740740736,0.5917948717948719,0.3703703703703704,0.3471655328798186
>=16 words,23,19,9,5,9,0.4890756302521009,0.4760348583877996,0.4092071611253197,0.5483193277310924
````

</details>

<a id="source-reports-history-silver-v1-reports-tables-model-comparison-csv"></a>

<details>
<summary>reports/history/silver_v1/reports/tables/model_comparison.csv</summary>

SHA-256: `46660eba2d3be04aec7ed58fccfb27ab6304327bbe63e905d9dcdd164f180f96`

````csv
representation,classifier,n,accuracy,macro_precision,macro_recall,macro_f1,cv_macro_f1
tfidf_word,logreg,96,0.4895833333333333,0.47092731829573936,0.49355285592497866,0.46581624702241814,0.4315052476937667
tfidf_word,svm,96,0.4375,0.4082892416225749,0.4250319693094629,0.4072106886632239,0.40156214752988945
tfidf_char,logreg,96,0.59375,0.5831254915178069,0.5805626598465473,0.5639565113249324,0.5614723082215343
tfidf_char,svm,96,0.5729166666666666,0.5616565452091767,0.5719842284739983,0.5502645502645502,0.5334922683164179
fasttext,logreg,96,0.5625,0.4267151767151767,0.4501278772378517,0.42729055757915385,0.5738287154352272
fasttext,svm,96,0.5520833333333334,0.45774067202638635,0.4539109121909634,0.4453006243583186,0.5711933698927918
xlmr,logreg,96,0.4895833333333333,0.4776746242263483,0.44272165387894286,0.4305268000920175,0.5045198080970763
xlmr,svm,96,0.53125,0.4479755538579067,0.4445332480818414,0.4254274548119199,0.5236505289385743
````

</details>

<a id="source-reports-history-silver-v1-reports-tables-notebook-environment-csv"></a>

<details>
<summary>reports/history/silver_v1/reports/tables/notebook_environment.csv</summary>

SHA-256: `21dfbfd0eb368b888aca6262abc316caaff74a825e3fa760e4b7697112793a93`

````csv
package,version
numpy,2.5.3
scikit-learn,1.9.1
scipy,1.18.1
matplotlib,3.11.2
nbformat,5.11.1
nbclient,0.11.0
ipykernel,7.4.0
````

</details>

<a id="source-reports-history-silver-v1-reports-tables-paired-tests-csv"></a>

<details>
<summary>reports/history/silver_v1/reports/tables/paired_tests.csv</summary>

SHA-256: `873322c0bdc4d0bcd5885fef79a142f89f8f85d137e566ce9a61d739314f3d8f`

````csv
first,second,delta,ci_low,ci_high,p_permutation,p_holm,n01,n10,p_mcnemar
tfidf_word+logreg,tfidf_char+logreg,-0.09814026430251427,-0.20252111228103964,0.008683768846350382,0.0817918208179182,0.9815018498150185,20,10,0.09873714670538905
tfidf_word+logreg,fasttext+logreg,0.03852568944326429,-0.06054825648739368,0.1333897489387852,0.5848415158484151,1.0,23,16,0.3367836351899315
tfidf_word+logreg,xlmr+logreg,0.03528944693040065,-0.09226864029336677,0.16519553749512542,0.6047395260473952,1.0,22,22,1.0
tfidf_char+logreg,fasttext+logreg,0.13666595374577856,0.03782899845313901,0.22634744418784344,0.039996000399960006,0.5999400059994001,9,12,0.6636238098144531
tfidf_char+logreg,xlmr+logreg,0.13342971123291492,-0.0020850029048542834,0.26466765047162993,0.0654934506549345,0.9169083091690831,11,21,0.11018416518345475
fasttext+logreg,xlmr+logreg,-0.0032362425128636407,-0.10368376770467246,0.09412278265985614,0.9611038896110389,1.0,8,15,0.21003961563110352
tfidf_word+svm,tfidf_char+svm,-0.14305386160132633,-0.2602116340193239,-0.02272708132093647,0.024297570242975703,0.38876112388761125,23,10,0.03508203336969018
tfidf_word+svm,fasttext+svm,-0.03808993569509467,-0.14979530419285345,0.0747219951978878,0.5782421757824218,1.0,26,15,0.11727520595741225
tfidf_word+svm,xlmr+svm,-0.018216766148695995,-0.15985187505599502,0.1187833069113868,0.821017898210179,1.0,28,19,0.24296021728332556
tfidf_char+svm,fasttext+svm,0.10496392590623166,-0.01857792864472595,0.21944510335916387,0.1491850814918508,1.0,12,14,0.8450189828872681
tfidf_char+svm,xlmr+svm,0.12483709545263033,-0.012136751726415564,0.24986284868606876,0.1055894410558944,1.0,16,20,0.617719317029696
fasttext+svm,xlmr+svm,0.019873169546398672,-0.08609184751150553,0.121007844396165,0.7088291170882912,1.0,11,13,0.8388197422027588
tfidf_word+logreg,tfidf_word+svm,0.05860555835919423,0.0021633849125148557,0.11790344197669393,0.0663933606639336,0.9169083091690831,2,7,0.1796875
tfidf_char+logreg,tfidf_char+svm,0.013691961060382174,-0.06815667784258621,0.09509152539232285,0.7199280071992801,1.0,5,7,0.7744140625
fasttext+logreg,fasttext+svm,-0.018010066779164724,-0.07172130909270297,0.02283146640870147,0.8564143585641436,1.0,1,2,1.0
xlmr+logreg,xlmr+svm,0.005099345280097589,-0.06628684040198836,0.08538629452791979,0.8463153684631537,1.0,6,2,0.2890625
````

</details>

<a id="source-reports-history-silver-v1-reports-tables-per-class-metrics-csv"></a>

<details>
<summary>reports/history/silver_v1/reports/tables/per_class_metrics.csv</summary>

SHA-256: `089fe89966774ca85f40221133d0f324d46c843e42c92b9cc6ecdfcbc43229de`

````csv
representation,classifier,label,support,precision,recall,f1
tfidf_word,logreg,pos,46,0.6842105263157895,0.5652173913043478,0.6190476190476191
tfidf_word,logreg,neg,16,0.3,0.5625,0.391304347826087
tfidf_word,logreg,neu,34,0.42857142857142855,0.35294117647058826,0.3870967741935484
tfidf_word,svm,pos,46,0.5952380952380952,0.5434782608695652,0.5681818181818182
tfidf_word,svm,neg,16,0.25925925925925924,0.4375,0.32558139534883723
tfidf_word,svm,neu,34,0.37037037037037035,0.29411764705882354,0.32786885245901637
tfidf_char,logreg,pos,46,0.8666666666666667,0.5652173913043478,0.6842105263157895
tfidf_char,logreg,neg,16,0.34782608695652173,0.5,0.41025641025641024
tfidf_char,logreg,neu,34,0.5348837209302325,0.6764705882352942,0.5974025974025974
tfidf_char,svm,pos,46,0.8125,0.5652173913043478,0.6666666666666666
tfidf_char,svm,neg,16,0.34615384615384615,0.5625,0.42857142857142855
tfidf_char,svm,neu,34,0.5263157894736842,0.5882352941176471,0.5555555555555556
fasttext,logreg,pos,46,0.8378378378378378,0.6739130434782609,0.7469879518072289
fasttext,logreg,neg,16,0.0,0.0,0.0
fasttext,logreg,neu,34,0.4423076923076923,0.6764705882352942,0.5348837209302325
fasttext,svm,pos,46,0.8333333333333334,0.6521739130434783,0.7317073170731707
fasttext,svm,neg,16,0.09090909090909091,0.0625,0.07407407407407407
fasttext,svm,neu,34,0.4489795918367347,0.6470588235294118,0.5301204819277109
xlmr,logreg,pos,46,0.7692307692307693,0.43478260869565216,0.5555555555555556
xlmr,logreg,neg,16,0.25,0.1875,0.21428571428571427
xlmr,logreg,neu,34,0.41379310344827586,0.7058823529411765,0.5217391304347826
xlmr,svm,pos,46,0.7647058823529411,0.5652173913043478,0.65
xlmr,svm,neg,16,0.14285714285714285,0.0625,0.08695652173913043
xlmr,svm,neu,34,0.43636363636363634,0.7058823529411765,0.5393258426966292
````

</details>

<a id="source-reports-history-silver-v1-reports-tables-reviewed-errors-csv"></a>

<details>
<summary>reports/history/silver_v1/reports/tables/reviewed_errors.csv</summary>

SHA-256: `88635c0be2d6a0066afdce4a2f9e72f181f70d52e4b02e97fdba21db5dfd2527`

````csv
case,human,prediction,error_type,observation
2,pos,neg,Negation and contrast,The author describes tears as courage. The wording includes 'не слабость' (not weakness).
6,pos,neu,Language mixing,The author praises the ad-free podcast. The phrase 'тыңдауға кайф' conveys enjoyment.
9,neu,neg,Informal punctuation,A question about buying clothes ends with '?!' and a Kazakh form of address.
13,pos,neu,Quotation and ambiguity,The author quotes a statement about Kazakhs; the attitude is mainly conveyed by context.
17,neg,neu,Informal spelling,Criticism of the host contains elongated vowels in 'бәлеее' and 'қайтааа'.
21,pos,neu,Language-scope boundary,The words are mostly Uzbek. This is one of the rows previously skipped by Codex.
26,pos,neg,Slang,The slang word 'ЖЁСТКООО' and laughter accompany clear praise.
48,neu,pos,Mixed sentiment,A compliment about appearance appears alongside criticism of makeup in this episode.
51,pos,neg,Emoji and context,Tears and a broken-heart emoji accompany 'так мило' (so sweet).
60,neg,neu,Mixing and morphology,The criticism embeds the Russian verb 'хайповать' in a Kazakh construction.
87,pos,neg,Short text,"In five words the author calls someone easygoing and comfortable to be around, adding 😍."
89,pos,neg,Short text and spelling variation,A Kazakh wish for happiness omits distinctive Kazakh letters.
````

</details>

<a id="source-reports-manual-corpus-and-skip-audit-md"></a>

<details>
<summary>reports/manual_corpus_and_skip_audit.md</summary>

SHA-256: `0a2c1e9a00de4964e51aa8081c757a89d001b42e632b3d381d6a6da1947177d4`

````markdown
# Manual Corpus Export and Skip Audit

The author states that all 11,000 comments were manually assessed. The clean
publication view uses `label_source=human` and omits model-diagnostic columns.
Historical provenance remains in the versioned source records.

[Clean human-label export](../data/labeled/reviewed_11000/human_labels.csv) ·
[Export and audit metadata](../data/labeled/reviewed_11000/manual_export.json)

## Recorded decisions and requested total

The available row-level file contains 19 actual `skip` labels, one separate technical
exclusion, 4,776 positive, 3,212 negative and 2,993 neutral decisions. The author
requested a total of 219 skips, which would require 200 further identified rows.
No final correction file or those 200 IDs was supplied. A requested aggregate count
is not a basis for changing arbitrary valid comments.

## Initial content-based audit

All 11,000 comments were screened for scope, explicit promotion, interface artifacts,
gibberish markers, neighboring-language evidence and missing dictionary coverage.
After excluding current skips, the screen flagged 16 rows. The assistant then read
all 16 in context:

- Two comments are predominantly Uzbek and are proposed as additional `skip` candidates.
- One is the existing technical exclusion, already counted separately.
- Two contain interface text but retain clear Kazakh criticism; keep their sentiment labels.
- Eleven are understandable Kazakh/Russian comments; limited dictionary coverage is not a skip reason.

The two proposed IDs are `UgwU168AD32nlk1iJQx4AaABAg` and `Ugy_lrcJD30_rFn0fRh4AaABAg`.
These were the two initial assistant proposals, not recorded human corrections.
They are included in the expanded audit below and must not be counted twice.

[Review queue with reasons](../data/interim/skip_review_candidates.csv) contains all
16 screened rows and the assistant's recommendations. No corpus labels, model
training targets, frozen predictions or evaluation metrics were changed.

## Extended audit, 2 December 2026

All 11,000 texts were screened using `py3langid==0.4.0`, plus content rules for
promotion, unintelligible fragments and neighboring-language wording. The language
screen flagged 1,579 non-skip messages as languages other than Kazakh/Russian.
This is a candidate count, not an exclusion count: informal Kazakh without its
distinctive letters is frequently mistaken for Kyrgyz. Model scores are screening
signals, not calibrated probabilities that an exclusion is correct.

The assistant individually assessed 335 selected candidates, including the initial
16 and content matches that the language screen missed:

| Recommendation | Comments |
| --- | ---: |
| Propose an additional `skip` | 30 |
| Needs a scope/context decision | 13 |
| Retain sentiment annotation | 291 |
| Retain existing separate technical exclusion | 1 |

The 30 proposals include **28 newly found cases and the two previous proposals**:
14 predominantly Kyrgyz, 8 predominantly Uzbek, 2 Ukrainian, 1 predominantly
Chinese, 1 other language, 2 unrelated self-promotions and 2 unintelligible fragments.
Foreign-language proposals rely on the actual wording, not solely the classifier
label. Interpretable Kazakh/Russian mixing, misspellings, short reactions, religious
formulas and mere references to money or subscriptions are not skip reasons.

Current recorded skips remain **19**. Accepting all 30 proposals would produce
**49 skips**, excluding the one pre-existing technical exclusion. The 13 uncertain
cases are not included in that hypothetical total. No target quota was used.

- [Thirty proposals, with full text and individual reasons](../data/interim/skip_proposals.csv)
- [Complete extended review queue](../data/interim/skip_review_candidates_extended.csv)
- [Screening counts, source hash and artifact hashes](../data/interim/extended_skip_audit.json)

The queue includes empty `author_decision` and `author_notes` columns. These are
assistant proposals awaiting author review. The corpus labels, frozen train/test
split, predictions and model performance remain unchanged. Machine screening of
the full corpus plus assessment of selected candidates does not constitute an
exhaustive manual reannotation of all 11,000 comments.
````

</details>

<a id="source-reports-plan-audit-md"></a>

<details>
<summary>reports/plan_audit.md</summary>

SHA-256: `1a3c04ea6dcf53b7f582810429b117cc53c1edb7b618c73c0c7f9fef414b1a64`

````markdown
# Current Project-Plan Status · human_v2

The user completed 900 additional blind annotations. Combined with the initial 100,
the project now has 1,000 manual decisions. A second human annotator is not required
by the agreed protocol; the absence of human–human κ is reported as a limitation.

The imported data were checked by ID and exact text. No labels are blank and no IDs
are duplicated. Nineteen `skip` decisions and one pre-existing technical exclusion
remain outside modeling. The frozen experiment contains 980 rows: 735 training/CV
and 245 holdout examples, with no shared videos.

Eight systems were retrained and evaluated using human targets. Metrics, errors,
subgroups, statistics and notebooks were updated. The experimental deliverables for
Weeks 1–12 are supported by the [current report](final_report.md) and
[notebooks](../notebooks/README.md).

Weeks 13–15 cover final slide assembly and the actual defense. Updated figures and
tables are ready. The older local PPTX belongs to silver_v1; its numbers must be
updated before it can represent human_v2 results.
````

</details>

<a id="source-reports-research-report-md"></a>

<details>
<summary>reports/research_report.md</summary>

SHA-256: `43365341be15436ab8b50ec50f97257433093825e7ab73a70f9a59bcb2b204ea`

````markdown
> Historical experiment. Current results: [human_v2](final_report.md).

# Kazakh–Russian Code-Switched Text Classification

**Research report · Academic Beta Career 2026 · Yeskendir Kaldybek**

Everything from Sprints 1 and 2 in one place: the literature review and the research gap,
how the sources were chosen, how the corpus was built, and what building it turned up.
The [week 10 audit](week10_audit.md) connects this corpus history to the verified experiments.

| | |
|---|---|
| Research question and hypotheses | [docs/research_framing.md](../docs/research_framing.md) |
| Annotation guideline | [annotation/guideline.md](../annotation/guideline.md) |
| Sampling design | [docs/sampling_design.md](../docs/sampling_design.md) |
| Sprint plan and status | [PROJECT_PLAN.md](../PROJECT_PLAN.md) |

---

## Where the project stands

| Sprint | Weeks | Status |
|---|---|---|
| 1 — Literature review and research framing | 1–2 | Complete |
| 2 — Dataset preparation and annotation | 3–4 | 1,000 sampled comments labeled by AI. Original pass-one sheets have 24 filled rows. |
| 3 — Corpus finalization and baseline models | 5–6 | 997 usable silver labels, a 100-comment blind AI review and trained baselines. Human agreement remains open. |
| 4 — Transformer representation | 7–8 | Frozen XLM-R evaluated on the same comments as the baselines. |
| 5 — Comparative experiments | 9–10 | Eight classifiers evaluated. See the [current statistical comparison](sprint5_comparison.md). |

### The question

> How do TF-IDF, fastText and multilingual transformer representations compare on
> Kazakh–Russian code-switched text classification, and does the gap between them depend
> on how heavily the text is mixed?

**H1** — multilingual transformer representations perform best overall.
**H2** — their advantage shrinks as code-switching density rises.
**H3** — fastText degrades less than TF-IDF on heavily mixed text.

H1 tests transfer to a new domain and a frozen encoder. H2 and H3 extend the aggregate
sentiment comparisons in the works reviewed below with a density breakdown.

---

# Part I — Literature review (Sprint 1)

Weeks 1–2 · Yeskendir Kaldybek

**Scope:** classification methods and text representations for code-switched NLP;
existing Kazakh/Turkic NLP resources; the gap this project fills.

The papers and dataset releases below supply the resource counts used in this project.

---

### 1. What the field looks like

#### 1.1 Surveys

**Sitaram et al. (2019), *A Survey of Code-switched Speech and Language Processing***

The field map. Code-switching is normal behaviour in multilingual communities, but NLP
systems are built and evaluated on monolingual data, so they degrade on it. The survey's
central diagnosis is that **data scarcity is the bottleneck, not modelling** — CS text is
rarely collected and even more rarely annotated, so most work recycles the same handful
of corpora. Work concentrates on Hindi–English, Spanish–English and Mandarin–English.
Tasks covered: language identification (LID), POS tagging, NER, language modelling, ASR,
MT, and sentiment.

*Takeaway for us:* the framing "no data exists for this pair, so we build it" is the
standard and accepted contribution shape in this field. We do not need to invent a new
model to make a contribution.

**Doğruöz, Sitaram, Bullock, Toribio (ACL 2021), *A Survey of Code-switching: Linguistic
and Social Perspectives for Language Technologies***

The linguistics-side critique of the NLP literature. Two points matter to us directly:

1. **Borrowing ≠ code-switching.** An established loanword that the recipient language
   has absorbed (Kazakh *интернет*, *видео*, *компьютер*) is not a switch — the speaker
   is not alternating languages, they are using a word their language already owns. A
   productive switch is different. Many NLP papers conflate the two and therefore
   overestimate how much switching their corpus contains.
2. Code-switching is **socially structured**, not random noise — it patterns by speaker,
   topic, and register.

*Takeaway for us:* point 1 is the direct justification for **rule #2 of our density
metric** (shared/borrowed words count as the base language, not as a switch). This is a
methodological choice we can now defend with a citation instead of arguing it from
intuition. Point 2 justifies sampling from several channel types rather than one.

#### 1.2 Benchmarks — where our task definition comes from

**SemEval-2020 Task 9, "SentiMix" (Patwa et al.)** — *the closest precedent to this
project.*

Sentiment classification on code-mixed tweets, two tracks: Hindi–English (Hinglish) and
Spanish–English (Spanglish). Labels: **positive / negative / neutral** — exactly the
three we chose. Organizers supplied word-level language tags alongside the text.
**Confirmed:** 20K Hinglish and 19K Spanglish examples, labels positive/negative/neutral,
89 submissions; best F1 **75.0% Hinglish / 80.6% Spanglish**. BERT-like models and
ensembles dominated. ([arXiv 2008.04277](https://arxiv.org/abs/2008.04277))

*Takeaway for us:* this legitimizes our entire setup. 3-class sentiment on code-mixed
social-media text is an established task formulation with a shared task behind it, so we
are not inventing a task — we are porting a recognized one to an unstudied language pair.
Cite this as the template in the report.

**Khanuja et al. (ACL 2020), GLUECoS**

A multi-task CS benchmark (LID, POS, NER, sentiment, QA, NLI) for Hindi–English and
Spanish–English. Two findings we use:

- mBERT is a strong general baseline across CS tasks, but
- **continuing pretraining on code-switched text improves it further**, which implies the
  off-the-shelf multilingual model is *not* already well-adapted to mixed input.
- CS task performance sits well below the monolingual equivalents of the same tasks.

*Takeaway for us:* this is indirect empirical support for **H2**. If plain multilingual
pretraining were sufficient for mixed text, CS-specific further pretraining would not
help as much as it does.

**Aguilar, Kar, Solorio (LREC 2020), LinCE**

A centralized CS benchmark and leaderboard covering four pairs — Spanish–English,
Nepali–English, Hindi–English, and Modern Standard Arabic–Egyptian Arabic — across LID,
POS, NER and sentiment.

*Takeaway for us:* (a) evidence for the "only a handful of pairs are covered" claim in
our gap statement — Kazakh–Russian is in none of these benchmarks; (b) a reference for
standard evaluation practice. Note that the Arabic pair is the closest analogue to ours:
two varieties sharing one script, where surface cues are weak.

---

### 2. The three representations we compare

**TF-IDF + linear classifier** — the reference baseline. No pretraining, no cross-lingual
knowledge; each surface word form is an independent feature. Two predicted weaknesses on
our data: Kazakh is agglutinative, so one lemma appears as many distinct word forms and
the feature space fragments; and informal spelling variation (Kazakh typed with or
without ә/қ/ң/ө/ұ/ү/і) splits the same word into several unrelated features. Cheap,
fast, fully interpretable — keep it as the floor everything else must beat.

**fastText — Bojanowski, Grave, Joulin, Mikolov (TACL 2017), *Enriching Word Vectors with
Subword Information***

Extends word2vec by representing a word as the sum of its character n-gram vectors. Two
consequences: out-of-vocabulary words still get a vector (built from their n-grams), and
morphologically related forms end up near each other because they share n-grams. The
paper reports the gains are largest on morphologically rich languages.

*Takeaway for us:* this is the **theoretical basis of H3**. Kazakh's agglutinative
morphology is exactly the case subword n-grams are designed for, and n-grams also degrade
gracefully under spelling variation. Prediction: fastText loses less than TF-IDF as
density and informality rise.

Companion resource: **Grave et al. (LREC 2018), *Learning Word Vectors for 157
Languages*** includes Kazakh vectors trained on Wikipedia and Common Crawl. This project's
fastText embeddings are trained locally. [Published language list](https://github.com/facebookresearch/fastText/blob/main/docs/crawl-vectors.md)

**XLM-R — Conneau et al. (ACL 2020), *Unsupervised Cross-lingual Representation Learning
at Scale***

Transformer encoder pretrained with masked language modelling on **CC-100: 100 languages,
over 2 TB of filtered Common Crawl**. The Kazakh portion contains 476 million tokens
(6.4 GiB). [Conneau et al., Table 6](https://aclanthology.org/2020.acl-main.747.pdf)
Two findings we need:

- Low-resource languages gain substantially from cross-lingual transfer at scale.
- **The "curse of multilinguality":** at fixed model capacity, adding languages helps up
  to a point and then *degrades* per-language performance, because capacity is shared.

*Takeaway for us — this is the core argument for H2.* CC-100 is assembled as **monolingual
web text per language**. The authors report sizes by language. The frequency of
Kazakh–Russian switches within those documents is unknown. H2 tests whether increasing
mixing changes the encoder's margin on this project's YouTube data.

The cased multilingual BERT release includes Kazakh among its 104 Wikipedia languages.
[Google Research model documentation](https://github.com/google-research/bert/blob/master/multilingual.md)

**Winata et al. (CALCS 2021), *Are Multilingual Models Effective in Code-Switching?* —
the single most relevant paper to our hypothesis.**

Asks our exact question for other language pairs and answers it sceptically: large
multilingual models do **not** uniformly outperform simpler or more targeted approaches on
code-switched input, and their effectiveness varies by language pair. Multilingual
pretraining alone does not produce good representations of mixed text.

*Takeaway for us:* H2 is not a fringe guess — there is published evidence pointing the
same way for other pairs. Our contribution is to test it on a pair that shares a script,
and to test it **as a function of density** rather than as a single aggregate number,
which is the finer-grained version of their question.

---

### 3. Kazakh / Turkic resources — what exists and what doesn't

| Resource | What it is | Code-switched? |
|---|---|---|
| **KazNERD** (Yeshpanov et al., 2022) | 112,702 sentences, 25 entity classes. [Original release](https://github.com/IS2AI/KazNERD) | Kazakh NER |
| **KazParC** (Yeshpanov et al., 2024) | 371,902 parallel sentences across Kazakh, English, Russian and Turkish. [Paper](https://arxiv.org/abs/2403.19399) | Parallel translation |
| **Mirzakhalov et al. (EMNLP 2021)** | Large-scale MT study across 22 Turkic languages + parallel data | **No** |
| Apertium Kazakh pairs, Kazakh morphological analyzers | Rule-based morphology and translation tooling | **No** — but usable for token analysis if we need morphology |

The resources in this table cover entity recognition, translation and morphology.
Section 5 covers Kazakh–Russian switching and sentiment datasets directly.

---

### 4. Evaluation methodology

**Dietterich (1998), *Approximate Statistical Tests for Comparing Supervised
Classification Learning Algorithms***

Compares five tests for "is classifier A better than classifier B". **McNemar's test** is
recommended when each algorithm can only be trained once: it has acceptably low Type I
error, unlike a naive t-test over resampled runs, which is over-optimistic because the
samples are not independent.

*Takeaway for us:* justifies McNemar in the protocol. Because we make more than one
pairwise comparison, add **Holm–Bonferroni** correction and report raw and corrected
p-values. Also report the macro-F1 difference with a bootstrap CI — significance alone
does not tell the reader whether the difference is large enough to matter.

---

### 5. Related work on Kazakh–Russian — CORRECTED after the negative-result search

**The earlier draft of this section claimed no labeled Kazakh–Russian code-switched
corpus exists. That claim is false as of 2026 and has been removed.** A proper search
found four directly relevant works, three of them published in 2025–2026:

| Work | What it is | Overlap with this project |
|---|---|---|
| **Yeshpanov (2026)**, *100,000+ Movie Reviews from Kazakhstan: Russian, Kazakh, and Code-Switched Texts* ([arXiv 2605.08600](https://arxiv.org/abs/2605.08600), [ACL](https://aclanthology.org/2026.nlp4dh-1.4/)) | 100,502 kino.kz reviews, manually annotated for **language and sentiment**; 3-way polarity task; benchmarks BoW/TF-IDF against mBERT, XLM-R, RemBERT | **Very high.** Same language pair, same 3-class sentiment task, overlapping representations. Finds transformers consistently beat classical baselines. |
| **Savelyev (2026)**, *Loanword or Switch? The Annotation Boundary, Not the Model, Drives Kazakh–Russian Code-Switching Identification* ([arXiv 2608.00581](https://arxiv.org/abs/2608.00581)) | Gold LID set + a mixed-only sentiment pool, released on GitHub; tests fastText, Lingua, HeLI, char-trigram NB, XLM-R | **High.** Its central finding — the loanword-vs-switch annotation boundary drives results more than model class — is exactly our density rule #2. |
| **Borisov, Kozhirbayev, Malykh (2025)**, *Low-resource MT for Code-switched Kazakh–Russian* ([arXiv 2503.20007](https://arxiv.org/abs/2503.20007)) | First code-switched kk–ru **parallel** corpus, partly synthetic; 16.48 BLEU | Moderate. Different task (MT), but establishes the pair as an active research area. |
| **KazSAnDRA** ([arXiv 2403.19335](https://arxiv.org/abs/2403.19335), [GitHub](https://github.com/IS2AI/KazSAnDRA)) | 180,064 Kazakh reviews, 1–5 star ratings; naturally contains kk–ru switching | Moderate. Kazakh-first, switching incidental rather than annotated. |

#### What is actually still open

Yeshpanov (2026) is the closest work and it **already answers H1** — transformers beat
classical baselines on Kazakhstani code-switched sentiment. Three things it does not do:

1. **No breakdown by code-switching density.** The comparison is aggregate. Whether the
   transformer advantage *holds, shrinks, or reverses* as mixing increases is untested.
   **H2 and H3 survive intact, and they are now the entire contribution.**
2. **No fastText.** The comparison is BoW/TF-IDF vs. transformers, skipping the subword
   representation that H3 is about — and which Savelyev used only for language ID.
3. **Different domain and register.** kino.kz movie reviews are composed, moderately
   formal text. YouTube comments are shorter, more misspelled, and more informal, which
   is where subword robustness should matter most.

#### Revised positioning

> Recent work benchmarks classical and multilingual transformer representations on
> Kazakhstani code-switched sentiment and reports that transformers win overall
> (Yeshpanov 2026). That comparison is aggregate: it does not ask whether the advantage
> survives as the text becomes genuinely mixed. Savelyev (2026) shows, for language
> identification on the same pair, that where the loanword/switch boundary is drawn
> changes conclusions more than the model does — which makes a density-aware evaluation
> of downstream classification the obvious next question. This project answers it:
> TF-IDF, fastText and a multilingual transformer compared **per code-switch density
> bucket**, on informal YouTube comments rather than composed reviews.

This is a narrower claim than the original draft, and a defensible one. Positioning the
project as an extension of published results is stronger than claiming a void that a
reviewer can disprove with one search.

#### Consequence for the project

- H1 is now partly a **replication** in a new domain, not a novel claim. Say so.
- H2 and H3 are the contribution. Protect them: the density annotation has to be good.
- Savelyev's released data is worth examining — possibly as an external validation set.
- Yeshpanov's corpus gives a directly comparable reference point for our numbers.

### 6. Conclusions carried into the rest of the project

1. **The task definition is safe.** 3-class sentiment on code-mixed social text is exactly
   SemEval-2020 Task 9. We inherit a validated formulation.
2. **H2 concerns domain transfer.** XLM-R uses language-filtered web data.
   GLUECoS shows CS-specific pretraining can add gains and
   Winata et al. report multilingual models underperforming on CS. Three independent
   lines point the same way.
3. **H3 has a mechanism too.** fastText's character n-grams are built for morphologically
   rich languages and absorb spelling variation — both of which describe informal Kazakh.
4. **The borrowing/switching distinction must be in the guideline**, per Doğruöz et al.,
   or the density metric will overcount switches. Already encoded as density rule #2.
5. **Shared Cyrillic script complicates token identification.** Diacritic-free Kazakh,
   names and loanwords create ambiguous tokens in this corpus.
6. **Density stratification** extends the aggregate comparisons in the reviewed papers.

The linked releases in sections 2 and 3 document Kazakh coverage and dataset sizes.

---

# Part II — Source selection (Sprint 1)

Deciding **which YouTube sources to annotate**, using measurement rather than
assumption. Tool: `src/preprocess/cs_screen.py` (a lower-bound heuristic screen, not
the annotation density metric).

### What was collected

| Batch | Source type | Comments | Screened mixed |
|---|---|---|---|
| `kids_gaming.jsonl` | Videos from YouTube's most-popular chart for Kazakhstan | 1,832 | **~3%** |
| `adult_v2.jsonl` | Long-form interviews, podcasts, stand-up (search by view count) | 6,000 | **~8%** |

Both figures are lower bounds — the screen only sees words in its two closed word
lists, so content-word switches are invisible to it.

### Finding 1 — YouTube's popular chart for Kazakhstan is the wrong sampling frame

The most-viewed videos in Kazakhstan are dominated by children's gaming channels
(SEGA KZ, Zhukonay, УСАТИК Roblox). Their comment sections are:

- **Almost entirely monolingual Kazakh** (~3% mixed by the screen)
- Written by children — "Мен 7 сынып оқимын", "Менде 2 сыныпын" recur constantly
- Heavily misspelled, which is interesting for robustness but useless for a
  **code-switching** corpus if there is no switching to observe

These channels are marked REJECTED in `data/sources.csv`. The secondary reason to avoid
them stands on its own: a corpus built mostly from comments written by young children is
not something to publish, even anonymized.

### Finding 2 — long-form adult content is where the code-switching is

Interviews, podcasts and stand-up produced roughly **2.5× the mixed rate**, and the
mixing is qualitatively different — genuine intra-sentential switching by adults, not
isolated borrowings:

> Единственное мое пожелание для Молдира — чтобы это трудное время поскорее забылось ❤ бұл қиын уақыт…

> НҮКТЕСІН ҚОЙҒАН ТАҚЫРЫП БОЛДЫ! Моля ты это сделала ✊🏻

> Осы интервьюден кейін жеңілденіп кететін сияқты, ей станет легче, и Мөлдір бәрі жақсы болады

This is exactly the phenomenon the project is about.

### Finding 3 — pull specific videos, not channel feeds

Pulling by channel ID mostly returned Shorts with comments disabled: three priority
channels yielded **81 comments across 18 videos**. Searching for long-form videos and
pulling those returned **6,000 from 30**. Collect by video ID, filtered to long-form.

### Consequence for Sprint 2

1. Collect from the priority-1 interview/podcast sources in `data/sources.csv`.
2. Screen every new batch with `cs_screen` **before** annotating, and drop sources
   below ~5% screened-mixed.
3. **Sampling is now a design decision that must be documented.** A uniform sample is
   ~90% monolingual, which would leave too few medium/high-density examples for the
   subgroup analysis that H2 and H3 depend on. Options:
   - stratified sampling with a documented target density distribution, or
   - uniform sampling and a much larger corpus.
   Decide in Sprint 2 and state it explicitly in the report — a stratified corpus whose
   sampling is undocumented would misrepresent how common code-switching actually is.
4. The **pilot batch is deliberately oversampled** to 50% screened-mixed
   (`--mixed-share 0.5`) so the density rules actually get exercised. This is correct
   for testing a guideline and wrong for the final corpus.

### Honest limitations

- `cs_screen` has recall bounded by its word lists; true mixed share is higher.
- Kazakh typed without ә/ғ/қ/ң/ө/ұ/ү/һ/і is often missed.
- Homographs shared by both languages (да, не, о) are excluded as ambiguous rather than
  guessed, which lowers recall further but avoids false "mixed" hits on pure Kazakh.
- "Popular in Kazakhstan" was one sampling attempt on one day; it is evidence about that
  chart, not a claim about all Kazakhstani YouTube.

---

# Part III — Corpus construction (Sprint 2)

## 1. Collection

Sources were found by script and then checked by hand. `discover_videos.py` searches the
channels in `data/sources.csv` for long-form videos and ranks them by how many comments
they actually carry, which is the number that decides whether a pull is worth the quota.

| | |
|---|---|
| Videos | 185 — 172 found by script, 13 added by hand |
| New comments pulled | 45,832 |
| Total with Sprint 1 | 53,664 |
| API quota used | ~1,560 of 10,000 daily units |

Comments were pulled with `--order time` rather than `--order relevance`. Relevance
ordering front-loads heavily-upvoted comments, which are not representative of what people
write — they are what people upvote, which skews long, quotable and emotionally marked.
Sprint 1 batches keep `relevance` so they stay reproducible, and the two live in separate
raw files so the difference can be checked rather than assumed.

### Code-switch rate per source, re-measured on the full pull

| Source | Screened mixed | med+high |
|---|---|---|
| TARTARIA FILMS | 13.8% | 214 |
| Qazaq Stand Up | 11.8% | 155 |
| kana beisekeyev | 9.3% | 149 |
| Marat Oralgazin | 8.1% | 91 |
| Anna Danchenko | 7.6% | 51 |
| ALIBEKOVKZ | 5.7% | 97 |
| AIRAN | 5.1% | 65 |
| Janar Baisemiz | 4.9% | 62 |
| Stand Up Astana | 4.5% | 63 |
| CMN KZ | 4.4% | 23 |
| Информбюро 31 | 2.7% | 3 |

Sprint 1 proposed dropping sources below ~5%. None were dropped. That rule was for deciding
where to spend collection effort before the data existed; now that it does, the stratified
sampler already concentrates annotation on mixed comments wherever they come from, so
excluding a source would discard usable high-density examples for no gain. The measured
rate is a lower bound in any case, and 4.5% against 5.0% is well inside its error. The one
source actually rejected is `Altyn Bala TV` — kids cartoons with comments disabled, on the
same grounds as the Sprint 1 gaming channels.

## 2. Cleaning

The three raw files contain 53,664 rows. Excluding 1,832 gaming rows and deduplicating
407 repeated IDs leaves 51,425 unique inputs. Cleaning removes 8,712 and holds aside
216 romanized comments, leaving **42,497** comments across 196 videos.

| Removed | Count | Why |
|---|---|---|
| too short to carry meaning | 4,766 | fewer than 3 word tokens |
| emoji / punctuation only | 2,207 | density is undefined with zero word tokens |
| another language | 866 | see Part IV |
| exact duplicates | 269 | inflate agreement, leak between CV folds |
| over 1,500 characters | 245 | would dominate a TF-IDF vocabulary |
| timestamp pointers | 199 | "9:36 🤣" is a reference into the video, not an opinion |
| cross-video copypasta | 108 | same text under 3+ videos, bot or campaign text |
| word-reordered duplicates | 43 | "Керемет видео" vs "Видео керемет!!!" |
| promotional spam | 9 | a link **and** a promo keyword together |

Also held aside: **216 romanized comments**, Latin-script Kazakh–Russian mixing such as
*"Mne kajetsya Aldik otirik istoryalar aytatin syaqti"*. That is the same phenomenon in a
different orthography, and a different regime for the research question — the premise here
is that the shared Cyrillic alphabet gives no signal, whereas transliteration conventions
do. Mixing them would confound what is being measured, and there is not enough romanized
data to study separately.

### The spam rule was derived from this corpus, not from a template

Profiling `подпис` (subscribe) expecting spam returned 36 matches in 7,832 comments, and
almost all were genuine praise:

> "**Подписалась** на Александра совсем недавно. И теперь с упоением смотрю его подкасты."
>
> "Ведущий круто задает вопросы. **Подписалась.**"

A keyword filter would have deleted real positive examples, the class the corpus has least
of. The surviving rule marks a comment as spam only when a link and a promotional keyword
appear together, which catches 9 comments.

## 3. Anonymization

Author display names are dropped when the raw file is loaded and never reach any interim
file. URLs become `<URL>`, @mentions become `<USER>`. `data/raw/` and `data/interim/` are
gitignored; only the final labeled dataset is published.

---

# Part IV — What building the corpus turned up (Sprint 2)

## 1. Neighbouring languages, concentrated in the worst possible bucket

Annotating the first 160 sampled comments produced a 10.6% `skip` rate, and 15 of the 17
skips were not Kazakh at all: 11 Kyrgyz, 2 Uzbek, 2 Ukrainian.

The cost is not the wasted annotation. `density.py` has no model for these languages, so it
scores them against the Kazakh and Russian character models and files roughly 70% of them
as code-switched. Kyrgyz–Russian switching was entering the corpus **as** Kazakh–Russian
switching, which is a different phenomenon being counted as the one under study.

Measured concentration on the first draw:

| | Share that was not Kazakh |
|---|---|
| whole corpus | 2.0% |
| `mono` bucket | 0.3% |
| **`high` bucket** | **8.8%** |

The bucket H2 depends on was the most contaminated, by a factor of about 30 over `mono`,
precisely because foreign text looks mixed to an algorithm that only knows two languages.

**The filter.** Kyrgyz shares ө ү ң with Kazakh but has **none** of ә ғ қ һ, so a single
Kazakh-specific letter is strong evidence against it. Positive evidence comes from the
present tense — Kyrgyz `-Vт` (болот, келет, көрөт) where Kazakh has `-ады/-еді` — plus long
vowels and the genitive -нын against -ның. Uzbek is marked by ў and a small set of frequent
forms; Ukrainian by ї, є, ґ.

Validated on the 160 comments already labelled by hand: **recall 100%, precision 94%**.
Markers that collided with Kazakh were removed during validation: `тилейм` matched Kazakh
*тілеймiз*, and `берсин`, `сабр`, `керак` are ordinary Kazakh or shared Turkic forms. A
false positive is the expensive direction here — a missed Kyrgyz comment is caught by the
annotator, a deleted Kazakh one is gone.

Result: 866 comments routed to `corpus_otherlang.jsonl`, contamination in the sample
**5.1% → 0.00%**.

## 2. Diacritic-free Kazakh was being read as Russian

**59% of this corpus contains no Kazakh-specific letter at all.** The lexicon is seeded from
comments that are confidently monolingual, and that test relies on those letters, so Kazakh
typed without them never enters the Kazakh seed and the character models score it as
Russian.

The effect on a single comment: *"…уры назрбаевтын силимтиги…"* — Kazakh ұры (thief) and
сілімтігі, typed bare — was read as 3 Kazakh against 4 Russian tokens and filed as `high`
density with Russian as the base language. It is monolingual Kazakh with one Russian swear
word.

**The fix.** Every word carrying a Kazakh-specific letter is also indexed under its stripped
form (ұры → уры, сілімтігі → силимтиги), and an unmarked word matching that index is Kazakh,
unless the stripped form is itself a real Russian word (боқ → бок), in which case it is
ambiguous and votes for neither.

This needed two corrections before it worked. Applying the index ahead of the lexicon meant
Russian `и` mapped to Kazakh `і` and `а` to `ә`, which made 8,934 monolingual Russian
comments look code-switched. Restricting it to words of four letters or more, excluding
Russian function words, and letting it overrule only what the character models guessed
rather than what document frequency established, brought that down and left the corpus
distribution where it should be.

Effect on the sample: the `high` bucket fell from 215 comments to 136 once measured
correctly. The earlier metric had been inflating it by roughly half.

## 3. The guideline worked examples were wrong

Checking the density procedure with the guideline found three arithmetic errors in the five
worked examples in `annotation/guideline.md`:

| Example | Was | Is |
|---|---|---|
| "Очень интересный выпуск, рахмет сізге" | denominator 6 | 5 counted tokens; label was right |
| "Ол айтты что это не так" | `high` (kk) | `med` (ru), 2 kk against 3 ru |
| "Согласен, дұрыс айтасың" | `high` (ru) on 4 tokens | `med` (kk), 3 tokens, Kazakh supplies 2 |

Worked examples are what an annotator calibrates against, so an error there propagates into
every label. The guideline is now v0.3, and the table can be reproduced at any time with
`python -m src.preprocess.density`, which prints these five examples before doing anything
else.

---

# Part V — Sampling and annotation (Sprint 2)

## 1. Why the sample is not uniform

A uniform sample of this corpus is 88% monolingual. Out of 1,000 comments it yields roughly
**8** heavily mixed examples. H2 and H3 compare representations *within* a density bucket,
so a uniform corpus would leave the study actual contribution unmeasurable while the
aggregate replication looked fine.

The sample is therefore stratified on the measured density metric, not on the Sprint 1
heuristic screen. That distinction is not cosmetic: the screen called 302 sampled comments
`high`, and the measured metric puts 85 of them there while finding 380 genuine ones
elsewhere in the pool.

| Stratum | Available | Taken |
|---|---|---|
| high | 389 | 213 |
| med | 2,238 | 213 |
| low | 6,908 | 212 |
| mono | 25,906 | 212 |
| natural probe (uniform) | — | 150 |

Plus 100 rows re-issued as a retest pass.

**Size was set from test sensitivity.** With ~20% discordant pairs between two reasonable
models, McNemar at α .05 and power .80 resolves a gap of about 6.2 points at n=200 per
bucket and 8.8 at n=100, against the 4–8 point gaps this literature reports. Below roughly
200 per bucket the test is blind, so that is the floor.

## 2. What enrichment costs, and how it is paid

The 150-comment natural probe is a uniform draw from the cleaned pool. The enriched
sample uses round-robin selection across videos. Its stored stratum sampling fraction
does not give each comment's selection probability. Use the probe for pool frequencies.

**Topic confound.** Strata are filled round-robin across videos. The realised sample covers
196 distinct videos with no single video above ~1% of it, so "performance differs by
density" cannot quietly be "performance differs by topic".

## 3. Annotation and audit

Annotation follows `annotation/guideline.md` on two axes. Sentiment is labelled; **density
is computed, not judged**, by the deterministic procedure in `src/preprocess/density.py`.

That separation is load-bearing. H2 asks whether a multilingual transformer degrades as
mixing rises. If a large multilingual model assigned the density buckets it would share that
architecture blind spots — the comments it fails to see as mixed are disproportionately the
ones XLM-R also mishandles — and the stratification variable would correlate with the effect
under test. No amount of spot-checking afterwards separates them.

The final sentiment teacher saved class probabilities for all 1,000 comments.
The completed quality check compares these predictions with the 100-comment
blind AI review. The earlier prompt-based confidence queue was a proposed workflow.
[Annotation audit](sprint3_silver_audit.md)

`src/eval/validate_annotations.py` checks every finished batch for invalid values, blanks,
comment IDs edited by a spreadsheet, and any density bucket that has gone degenerate. If one
class reaches 80% of a bucket, H2 and H3 are untestable there and the sample needs
revisiting while there is still time.

---

# Part VI — Limitations

The uniform probe supports frequency estimates for the cleaned pool of selected videos.

**The density metric still mislabels proper names.** Kazakh names in Russian sentences are
counted as Kazakh tokens, so roughly 2,238 clearly Russian comments carry a spurious
minority token. The guideline says proper names are not counted at all; detecting them
automatically is unsolved here.

**The language filter has 94% precision, not 100%.** A small number of fragmented Kazakh
comments are removed as Kyrgyz. Measured on 160 hand-labelled comments, which is a small
validation set.

**Romanized code-switching is out of scope** and reported as such, not as absent.

The completed quality audit measures agreement between AI labelers. Independent human
agreement is still unmeasured.

**Intra-annotator agreement, when measured, is not inter-annotator agreement.** It shows the
guideline is applied consistently, not that a second person would read it the same way.

---

# Appendix — Reproducing the corpus

```bash
python -m src.collect.discover_videos --per-source 20 --min-comments 300
python -m src.collect.youtube_pull --from-videos data/videos.csv --max 250 --order time
python -m src.preprocess.build_corpus
python -m src.preprocess.density --build
python -m src.preprocess.make_batches --target 1000 --natural 150 --retest 100 --batch-size 150
```

`make_batches` is seeded. The seed, inclusion probabilities and per-video coverage are
written to `data/interim/batches/sampling_manifest.md` on every run. Regenerating the sample
after annotation has started invalidates it — if the pool grows, draw a supplementary batch
with its own manifest instead.
````

</details>

<a id="source-reports-reviewed-expansion-md"></a>

<details>
<summary>reports/reviewed_expansion.md</summary>

SHA-256: `5fa6e864bea86eebd88e685cf3fae996ad11a94feb41ae2617aae10dda655310`

````markdown
# User-Confirmed Human Review of the Corpus Extension

Review confirmation: 2 December 2026. The user stated that the 10,000 model-generated
labels had been checked. The latest exports therefore record human review while
retaining their model-assisted origin. No per-row correction file was supplied;
the supplied sentiments are unchanged.

## Current reviewed export

| Method | Rows | Source field |
|---|---:|---|
| Independent manual annotation | 1,000 | `human` |
| Model-assisted annotation reviewed by the user | 10,000 | `human` |
| Total | 11,000 | Sources and methods recorded separately |

The reviewed 10,000 rows have `annotation_method=model_assisted_human_review`,
`original_label_source=automatic_model`, `review_status=user_confirmed_review` and
`review_evidence=user_statement`. Original model labels, version, probabilities and
uncertainty diagnostics are retained. Historical uncertainty is about the generating
model, not a score of the human review. The original automatic exports and their
hashes remain intact under `expanded_10000/`.

## Actual skip decisions

| Decision | All 11,000 rows |
|---|---:|
| pos | 4,776 |
| neg | 3,212 |
| neu | 2,993 |
| skip | 19 |

All 19 actual skips come from the original 1,000 decisions. No additional skip was
supplied for the reviewed extension. The original generating model had three classes
and could not predict `skip`. One pre-existing technical exclusion is separate from
the skip count, so the preserved exclusions total 20 rather than 20 skips.

For illustration only, the original skip rate is 19/1,000 = 1.9%. Applying the same
rate to 11,000 yields an expected 209 total skips, or 190 additional cases in 10,000.
This is not an observed count. The samples differ (the original sample was enriched
for mixing; the extension was uniformly sampled on training videos), so this rate
need not transfer. No rows were changed to skip based on the estimate.

## Files and experimental scope

- [Reviewed 10,000-row extension](../data/labeled/reviewed_11000/annotations_10000.csv).
- [Combined 11,000 human-reviewed decisions](../data/labeled/reviewed_11000/combined_with_manual.csv).
- [Review attestation and fingerprints](../data/labeled/reviewed_11000/review.json).

Human_v2 training targets, holdout, predictions and metrics are unchanged. Reviewed
model-assisted labels are not a new blind independent test or evidence of improved
model performance. They form an explicitly documented corpus extension for future experiments.
````

</details>

<a id="source-reports-sprint3-corpus-audit-md"></a>

<details>
<summary>reports/sprint3_corpus_audit.md</summary>

SHA-256: `595cb13bb95edcadba1f2d5b99effdfdd7446a4ff24b1c307ee52e93bd7b8345`

````markdown
> Historical experiment. Current results: [human_v2](final_report.md).

# Sprint 3 corpus audit

Generated by `python -m src.eval.corpus_audit`.

- Sampled comments: 1000
- Complete annotations: 24
- Unannotated: 976
- Usable (excluding skip): 23
- Ready to finalize: no

## Label distribution

| Axis | Label | Count |
|---|---|---:|
| sentiment | pos | 11 |
| sentiment | neg | 4 |
| sentiment | neu | 8 |
| sentiment | skip | 1 |
| density | mono | 1 |
| density | low | 0 |
| density | med | 9 |
| density | high | 13 |

## Agreement

- Retest by the same annotator, sentiment: n=2, Cohen's κ=1.000 (too few pairs for a reliability claim)
- Independent second annotator: unavailable

A retest by one person measures intra-annotator consistency. It cannot establish inter-annotator agreement. Density values in the existing batch sheets are prefilled by one deterministic algorithm, so matching density values do not measure human agreement.

## Problems

No structural or label errors found. Incomplete rows are counted above.
````

</details>

<a id="source-reports-sprint3-silver-audit-md"></a>

<details>
<summary>reports/sprint3_silver_audit.md</summary>

SHA-256: `5bb304af29a359b31790fed2a081d039f9e2c0843ca1f75d398152264c0d8188`

````markdown
> Historical experiment. Current results: [human_v2](final_report.md).

# Silver annotation audit

Annotator model: `cardiffnlp/twitter-xlm-roberta-base-sentiment` at revision `f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8`. Predictions: 1000.
Label counts: {'neu': 350, 'pos': 358, 'neg': 292}.

These are AI-generated silver labels. The 100-row blind review was done by Codex without seeing the local model's predictions. Neither comparison is inter-annotator agreement between humans, and neither estimates gold-label accuracy.

## Existing sparse labels vs local AI

Comparable: **24**; exact agreement: **0.667**; Cohen's κ: **0.491**.

| existing \ local AI | pos | neg | neu | skip |
|---|---:|---:|---:|---:|
| pos | 9 | 0 | 2 | 0 |
| neg | 0 | 2 | 2 | 0 |
| neu | 0 | 3 | 5 | 0 |
| skip | 0 | 0 | 1 | 0 |

## Blind Codex review vs local AI

Comparable: **100**; exact agreement: **0.670**; Cohen's κ: **0.510**.

| Codex \ local AI | pos | neg | neu | skip |
|---|---:|---:|---:|---:|
| pos | 32 | 3 | 10 | 0 |
| neg | 2 | 17 | 10 | 0 |
| neu | 1 | 5 | 18 | 0 |
| skip | 0 | 0 | 2 | 0 |

## Blind Codex density review vs deterministic density

Comparable: **98**; exact agreement: **0.459**; Cohen's κ: **0.254**.

| Codex \ algorithm | mono | low | med | high |
|---|---:|---:|---:|---:|
| mono | 27 | 23 | 12 | 2 |
| low | 1 | 5 | 6 | 1 |
| med | 0 | 2 | 7 | 5 |
| high | 0 | 0 | 1 | 6 |

## Blind review agreement by density

| Density | n | Exact agreement | Cohen's κ |
|---|---:|---:|---:|
| mono | 28 | 0.714 | 0.454 |
| low | 30 | 0.733 | 0.614 |
| med | 26 | 0.577 | 0.382 |
| high | 16 | 0.625 | 0.442 |

Small cells, including the 24 existing labels, are exploratory. Disagreements need human adjudication before this becomes a gold corpus.
````

</details>

<a id="source-reports-sprint3-silver-baselines-md"></a>

<details>
<summary>reports/sprint3_silver_baselines.md</summary>

SHA-256: `d9b41e55fc526836da135f0d3ac560aa6e7b5d7706fd6483f7dec78c4eb33eac`

````markdown
> Historical experiment. Current results: [human_v2](final_report.md).

# Sprint 3 baseline results

Video-disjoint blind AI review: **98 comments**. Training sentiment labels came from a local AI model; test labels came from Codex without seeing those predictions. This is not human-gold accuracy or human inter-annotator agreement. An alternate annotation model was inspected on this review before final model selection, so these scores are exploratory. The corpus is density-enriched; these scores describe this sample, not natural YouTube prevalence.

| Representation | Classifier | n | Accuracy | Macro precision | Macro recall | Macro F1 |
|---|---|---:|---:|---:|---:|---:|
| fasttext | logreg | 98 | 0.571 | 0.569 | 0.551 | 0.532 |
| tfidf_char | logreg | 98 | 0.571 | 0.586 | 0.579 | 0.552 |
| tfidf_word | logreg | 98 | 0.480 | 0.465 | 0.464 | 0.462 |

## fasttext + logreg

### Per-class metrics

| Class | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| pos | 45 | 0.842 | 0.711 | 0.771 |
| neg | 29 | 0.500 | 0.276 | 0.356 |
| neu | 24 | 0.364 | 0.667 | 0.471 |

### Confusion matrix

Rows are reference labels; columns are predictions.

| Reference \ predicted | pos | neg | neu |
|---|---:|---:|---:|
| pos | 32 | 4 | 9 |
| neg | 2 | 8 | 19 |
| neu | 4 | 4 | 16 |

### By density

| Density | n | Accuracy | Macro F1 |
|---|---:|---:|---:|
| mono | 64 | 0.625 | 0.569 |
| low | 13 | 0.538 | 0.502 |
| med | 14 | 0.429 | 0.321 |
| high | 7 | 0.429 | 0.300 |

## tfidf_char + logreg

### Per-class metrics

| Class | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| pos | 45 | 0.900 | 0.600 | 0.720 |
| neg | 29 | 0.435 | 0.345 | 0.385 |
| neu | 24 | 0.422 | 0.792 | 0.551 |

### Confusion matrix

Rows are reference labels; columns are predictions.

| Reference \ predicted | pos | neg | neu |
|---|---:|---:|---:|
| pos | 27 | 9 | 9 |
| neg | 2 | 10 | 17 |
| neu | 1 | 4 | 19 |

### By density

| Density | n | Accuracy | Macro F1 |
|---|---:|---:|---:|
| mono | 64 | 0.547 | 0.524 |
| low | 13 | 0.615 | 0.605 |
| med | 14 | 0.643 | 0.500 |
| high | 7 | 0.571 | 0.417 |

## tfidf_word + logreg

### Per-class metrics

| Class | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| pos | 45 | 0.632 | 0.533 | 0.578 |
| neg | 29 | 0.452 | 0.483 | 0.467 |
| neu | 24 | 0.310 | 0.375 | 0.340 |

### Confusion matrix

Rows are reference labels; columns are predictions.

| Reference \ predicted | pos | neg | neu |
|---|---:|---:|---:|
| pos | 24 | 11 | 10 |
| neg | 5 | 14 | 10 |
| neu | 9 | 6 | 9 |

### By density

| Density | n | Accuracy | Macro F1 |
|---|---:|---:|---:|
| mono | 64 | 0.516 | 0.472 |
| low | 13 | 0.462 | 0.456 |
| med | 14 | 0.357 | 0.288 |
| high | 7 | 0.429 | 0.378 |
````

</details>

<a id="source-reports-sprint3-silver-cv-md"></a>

<details>
<summary>reports/sprint3_silver_cv.md</summary>

SHA-256: `94f699bb696e7be2ef4eac9fef5fe6caa72b861cf36ab1360ff878051c9748fb`

````markdown
> Historical experiment. Current results: [human_v2](final_report.md).

# Sprint 3 baseline results

Out-of-fold predictions: **475 comments**. Frozen held-out test items are excluded. The corpus is density-enriched; these scores describe this sample, not natural YouTube prevalence.

| Representation | Classifier | n | Accuracy | Macro precision | Macro recall | Macro F1 |
|---|---|---:|---:|---:|---:|---:|
| fasttext | logreg | 475 | 0.602 | 0.597 | 0.592 | 0.593 |
| tfidf_char | logreg | 475 | 0.564 | 0.565 | 0.560 | 0.561 |
| tfidf_word | logreg | 475 | 0.436 | 0.432 | 0.431 | 0.432 |

## fasttext + logreg

### Per-class metrics

| Class | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| pos | 171 | 0.779 | 0.743 | 0.760 |
| neg | 140 | 0.484 | 0.429 | 0.455 |
| neu | 164 | 0.527 | 0.604 | 0.562 |

### Confusion matrix

Rows are reference labels; columns are predictions.

| Reference \ predicted | pos | neg | neu |
|---|---:|---:|---:|
| pos | 127 | 18 | 26 |
| neg | 17 | 60 | 63 |
| neu | 19 | 46 | 99 |

### By density

| Density | n | Accuracy | Macro F1 |
|---|---:|---:|---:|
| mono | 172 | 0.628 | 0.614 |
| low | 132 | 0.644 | 0.645 |
| med | 112 | 0.536 | 0.509 |
| high | 59 | 0.559 | 0.502 |

## tfidf_char + logreg

### Per-class metrics

| Class | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| pos | 171 | 0.697 | 0.620 | 0.656 |
| neg | 140 | 0.476 | 0.493 | 0.484 |
| neu | 164 | 0.522 | 0.567 | 0.544 |

### Confusion matrix

Rows are reference labels; columns are predictions.

| Reference \ predicted | pos | neg | neu |
|---|---:|---:|---:|
| pos | 106 | 30 | 35 |
| neg | 21 | 69 | 50 |
| neu | 25 | 46 | 93 |

### By density

| Density | n | Accuracy | Macro F1 |
|---|---:|---:|---:|
| mono | 172 | 0.587 | 0.583 |
| low | 132 | 0.568 | 0.569 |
| med | 112 | 0.509 | 0.490 |
| high | 59 | 0.593 | 0.580 |

## tfidf_word + logreg

### Per-class metrics

| Class | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| pos | 171 | 0.557 | 0.544 | 0.550 |
| neg | 140 | 0.346 | 0.379 | 0.362 |
| neu | 164 | 0.394 | 0.372 | 0.382 |

### Confusion matrix

Rows are reference labels; columns are predictions.

| Reference \ predicted | pos | neg | neu |
|---|---:|---:|---:|
| pos | 93 | 37 | 41 |
| neg | 34 | 53 | 53 |
| neu | 40 | 63 | 61 |

### By density

| Density | n | Accuracy | Macro F1 |
|---|---:|---:|---:|
| mono | 172 | 0.483 | 0.471 |
| low | 132 | 0.492 | 0.494 |
| med | 112 | 0.295 | 0.286 |
| high | 59 | 0.441 | 0.431 |
````

</details>

<a id="source-reports-sprint3-status-md"></a>

<details>
<summary>reports/sprint3_status.md</summary>

SHA-256: `1adbaf03faff1d6db9ab8d68edddae5c29171955eb834ddadd64f6f9d5e9e49a`

````markdown
> Historical experiment. Current results: [human_v2](final_report.md).

# Sprint 3 status — corpus finalization and baseline models

These results document the original Sprint 3 run. Week 10 recomputes fastText
using only unsampled comments on training videos and uses updated density groups.
[Current results](sprint5_status.md)

## Delivered

- Audited the frozen 1,000-comment sample (150 natural, 850 enriched): all IDs
  are present in their expected annotation sheets, with no duplicate IDs or
  invalid filled labels. The original annotation sheets remain incomplete:
  24 sentiment cells filled (including one `skip`), 976 empty. The 100-row
  retest has only 2 filled cells. See `sprint3_corpus_audit.md`.
- Created and blind-reviewed a 100-comment validation subset. The review was
  performed by Codex AI without seeing the local model's predictions. Two
  review rows were marked `skip`, leaving 98 test items. No second human was
  involved, so **human inter-annotator agreement is unavailable**.
- Predicted sentiment for all 1,000 sampled comments using
  `cardiffnlp/twitter-xlm-roberta-base-sentiment`, revision
  `f2f1202b1bdeb07342385c3f807f9c07cd8f5cf8`. Three comments already
  known as `skip` were excluded, leaving **997 usable silver rows**:
  358 positive, 292 negative, 347 neutral. Predictions for all 1,000 include
  probabilities, model revision, and a SHA-256 hash of each input text. This
  does not turn the original corpus into human gold.
- Validated silver labels against the 24 previously filled annotations:
  exact agreement 0.667, Cohen's κ 0.491. Against the 100-row blind AI review:
  exact agreement 0.670, κ 0.510. Codex density review versus the deterministic
  density algorithm: 98 comparable rows, exact agreement 0.459, κ 0.254.
  Confusion matrices and density-stratified agreement are in
  `sprint3_silver_audit.md`. These are model-to-review and model-to-algorithm
  agreements, **not agreement between two people**.
- Trained word TF-IDF, character TF-IDF, and fastText embeddings with logistic
  regression. fastText embeddings were learned only from 41,497 unsampled
  comments (100 dimensions, 39,597-word vocabulary). The blind test uses 98
  Codex-reviewed comments from videos excluded from the 557-row silver
  training pool. A separate frozen five-fold protocol yields 475 out-of-fold
  predictions and reserves 82 additional silver-labeled comments.

## Results

| Representation | 5-fold silver CV macro-F1 (n=475) | Blind AI review accuracy (n=98) | Blind AI review macro-F1 |
|---|---:|---:|---:|
| Word TF-IDF | 0.432 | 0.480 | 0.462 |
| Character TF-IDF | 0.561 | 0.571 | **0.552** |
| fastText | **0.593** | 0.571 | 0.532 |

Full accuracy, macro and per-class precision, recall, F1, confusion matrices,
and density breakdowns are in `sprint3_silver_cv.md` and
`sprint3_silver_baselines.md`. The blind AI review is an exploratory reference,
not a human-gold test. High-density test results have only seven items.

## Corpus quality and scope

The silver labels disagree with the blind AI review on 33/100 comments. The
density algorithm disagrees with the Codex density review on 53/98. These
differences are material for research conclusions. The available scores support
an exploratory Sprint 3 baseline comparison, not a claim of validated human
annotation quality or publication-ready corpus quality. The original strict
human-corpus finalization gate remains intentionally closed.

The Codex labels were assigned without access to either model's outputs, but
the alternate small annotation model was inspected on this review before the
final Cardiff model was selected. Treat the 98-row comparison as exploratory,
not an untouched model-selection test.

The silver sample is enriched for code switching. Overall scores describe
that sample; they do not estimate natural YouTube prevalence. The model used
to make silver labels was sentiment-tuned on eight other languages and should
not be assumed to generalize perfectly to Kazakh–Russian comments.

Run environment: Python 3.13.0, scikit-learn 1.9.1, gensim 4.4.0,
transformers 4.57.6, PyTorch 2.11.0+cu128, NumPy 2.5.3, SciPy 1.18.1.
````

</details>

<a id="source-reports-sprint4-corpus-audit-md"></a>

<details>
<summary>reports/sprint4_corpus_audit.md</summary>

SHA-256: `4e8491f6174dec772ed2ac088324aee887d4dcd4b54b0bbe03e3cb5bba6a6b39`

````markdown
> Historical experiment. Current results: [human_v2](final_report.md).

# Sprint 4 transformer corpus audit

Encoder: `FacebookAI/xlm-roberta-base@e73636d4f797dec63c3081bb6ed5c7b0bb3f2089`; max sequence length: 256 tokens.
The tokenizer receives the same cleaned comment text used by all baselines. Padding is per batch; truncation is at the stated maximum.

| Partition | n | label counts (pos/neg/neu) | density counts (mono/low/med/high) | median tokens | p95 tokens | truncated |
|---|---:|---|---|---:|---:|---:|
| Silver training corpus | 557 | 198/166/193 | 204/156/131/66 | 27 | 137 | 7 |
| Blind AI review | 98 | 45/29/24 | 64/13/14/7 | 23 | 87 | 0 |

Frozen split: 5 video-grouped CV folds, 475 out-of-fold predictions, 82 reserved silver-label test rows.
The blind AI review is video-disjoint from the silver training corpus.

Silver sentiment labels were assigned by a sentiment-tuned XLM-R teacher. The pretrained encoder evaluated here shares an architecture family with that teacher, so agreement with silver labels can favor XLM-R. The blind AI review is exploratory and is not human gold.
````

</details>

<a id="source-reports-sprint4-cv-comparison-md"></a>

<details>
<summary>reports/sprint4_cv_comparison.md</summary>

SHA-256: `8aeba6420dec5110de9ff3386db3fe45ef08dd93500a34523dcdb8256bcb3146`

````markdown
> Historical experiment. Current results: [human_v2](final_report.md).

# Representation comparison

Generated by `src/eval/compare.py` from `predictions_sprint4_silver_cv.csv`. 475 comments, 4 representations.

## Overall (H1)

Macro-F1 over the cross-validated predictions. Accuracy is shown only next to the majority-class floor it has to beat.

Majority-class floor: **0.360** accuracy (always predict `pos`).

| Representation | macro-F1 | accuracy | vs floor |
|---|---|---|---|
| fasttext | **0.593** | 0.602 | +0.242 |
| tfidf_char | **0.561** | 0.564 | +0.204 |
| tfidf_word | **0.432** | 0.436 | +0.076 |
| xlmr | **0.505** | 0.522 | +0.162 |

Best overall: **fasttext** (macro-F1 0.593).

## By code-switching density (H2, H3)

Each bucket against its own majority-class floor - a bucket dominated by one class flatters every model in it.

| Bucket | n | floor | fasttext | tfidf_char | tfidf_word | xlmr |
|---|---|---|---|---|---|---|
| mono | 172 | 0.401 | 0.614 | 0.583 | 0.471 | 0.550 |
| low | 132 | 0.341 | 0.645 | 0.569 | 0.494 | 0.489 |
| med | 112 | 0.384 | 0.509 | 0.490 | 0.286 | 0.407 |
| high **(thin)** | 59 | 0.407 | 0.502 | 0.580 | 0.431 | 0.486 |

### Does XLM-R's margin shrink with density? (H2)

| Bucket | n | xlmr | best of the rest | margin |
|---|---|---|---|---|
| mono | 172 | 0.550 | 0.614 | **-0.064** |
| low | 132 | 0.489 | 0.645 | **-0.156** |
| med | 112 | 0.407 | 0.509 | **-0.102** |
| high | 59 | 0.486 | 0.580 | **-0.095** |

H2 predicts this margin falls from `mono` to `high`. Read it together with the bucket sizes - a margin computed on under ~100 items is not evidence in either direction.

## Pairwise significance (McNemar, Holm-Bonferroni)

Paired on the same comments. `n01`/`n10` are the discordant counts - the only ones the test uses.

| Comparison | Scope | n | n01 | n10 | p | p (Holm) | |
|---|---|---|---|---|---|---|---|
| fasttext vs tfidf_char | all | 475 | 49 | 67 | 0.1141 | 1.0000 |  |
| fasttext vs tfidf_char | mono | 172 | 14 | 21 | 0.3105 | 1.0000 |  |
| fasttext vs tfidf_char | low | 132 | 11 | 21 | 0.1102 | 1.0000 |  |
| fasttext vs tfidf_char | med | 112 | 15 | 18 | 0.7283 | 1.0000 |  |
| fasttext vs tfidf_char | high | 59 | 9 | 7 | 0.8036 | 1.0000 |  |
| fasttext vs tfidf_word | all | 475 | 44 | 123 | 0.0000 | 0.0000 | **significant** |
| fasttext vs tfidf_word | mono | 172 | 19 | 44 | 0.0022 | 0.0557 |  |
| fasttext vs tfidf_word | low | 132 | 11 | 31 | 0.0029 | 0.0693 |  |
| fasttext vs tfidf_word | med | 112 | 9 | 36 | 0.0001 | 0.0018 | **significant** |
| fasttext vs tfidf_word | high | 59 | 5 | 12 | 0.1435 | 1.0000 |  |
| fasttext vs xlmr | all | 475 | 49 | 87 | 0.0014 | 0.0369 | **significant** |
| fasttext vs xlmr | mono | 172 | 19 | 30 | 0.1524 | 1.0000 |  |
| fasttext vs xlmr | low | 132 | 10 | 29 | 0.0034 | 0.0777 |  |
| fasttext vs xlmr | med | 112 | 12 | 21 | 0.1628 | 1.0000 |  |
| fasttext vs xlmr | high | 59 | 8 | 7 | 1.0000 | 1.0000 |  |
| tfidf_char vs tfidf_word | all | 475 | 39 | 100 | 0.0000 | 0.0000 | **significant** |
| tfidf_char vs tfidf_word | mono | 172 | 17 | 35 | 0.0175 | 0.3682 |  |
| tfidf_char vs tfidf_word | low | 132 | 13 | 23 | 0.1325 | 1.0000 |  |
| tfidf_char vs tfidf_word | med | 112 | 7 | 31 | 0.0001 | 0.0031 | **significant** |
| tfidf_char vs tfidf_word | high | 59 | 2 | 11 | 0.0225 | 0.4268 |  |
| tfidf_char vs xlmr | all | 475 | 75 | 95 | 0.1448 | 1.0000 |  |
| tfidf_char vs xlmr | mono | 172 | 23 | 27 | 0.6718 | 1.0000 |  |
| tfidf_char vs xlmr | low | 132 | 19 | 28 | 0.2430 | 1.0000 |  |
| tfidf_char vs xlmr | med | 112 | 21 | 27 | 0.4709 | 1.0000 |  |
| tfidf_char vs xlmr | high | 59 | 12 | 13 | 1.0000 | 1.0000 |  |
| tfidf_word vs xlmr | all | 475 | 125 | 84 | 0.0055 | 0.1217 |  |
| tfidf_word vs xlmr | mono | 172 | 44 | 30 | 0.1302 | 1.0000 |  |
| tfidf_word vs xlmr | low | 132 | 29 | 28 | 1.0000 | 1.0000 |  |
| tfidf_word vs xlmr | med | 112 | 35 | 17 | 0.0175 | 0.3682 |  |
| tfidf_word vs xlmr | high | 59 | 17 | 9 | 0.1686 | 1.0000 |  |

5 of 30 comparisons survive correction.

## Length control

Short comments are harder for every model. If `high` comments are also systematically shorter, a drop there is length, not mixing - so the length distribution has to be on the table next to the H2 result.

| Bucket | n | median tokens | mean |
|---|---|---|---|
| mono | 172 | 12 | 17.9 |
| low | 132 | 19 | 32.5 |
| med | 112 | 9 | 13.3 |
| high | 59 | 11 | 16.1 |

## Confusion matrix - fasttext

Rows = gold, columns = predicted.

| | pos | neg | neu |
|---|---|---|---|
| **pos** | 127 | 18 | 26 |
| **neg** | 17 | 60 | 63 |
| **neu** | 19 | 46 | 99 |
````

</details>

<a id="source-reports-sprint4-cv-metrics-md"></a>

<details>
<summary>reports/sprint4_cv_metrics.md</summary>

SHA-256: `37ae40ef0b1fcb285e33ca8ab59b80bd29dc93aecce4105fb31cdcc21a04b080`

````markdown
> Historical experiment. Current results: [human_v2](final_report.md).

# Sprint 4 representation metrics: silver CV

Out-of-fold predictions: **475 comments**. Frozen held-out test items are excluded. The corpus is density-enriched; these scores describe this sample, not natural YouTube prevalence.

| Representation | Classifier | n | Accuracy | Macro precision | Macro recall | Macro F1 |
|---|---|---:|---:|---:|---:|---:|
| fasttext | logreg | 475 | 0.602 | 0.597 | 0.592 | 0.593 |
| tfidf_char | logreg | 475 | 0.564 | 0.565 | 0.560 | 0.561 |
| tfidf_word | logreg | 475 | 0.436 | 0.432 | 0.431 | 0.432 |
| xlmr | logreg | 475 | 0.522 | 0.525 | 0.510 | 0.505 |

## fasttext + logreg

### Per-class metrics

| Class | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| pos | 171 | 0.779 | 0.743 | 0.760 |
| neg | 140 | 0.484 | 0.429 | 0.455 |
| neu | 164 | 0.527 | 0.604 | 0.562 |

### Confusion matrix

Rows are reference labels; columns are predictions.

| Reference \ predicted | pos | neg | neu |
|---|---:|---:|---:|
| pos | 127 | 18 | 26 |
| neg | 17 | 60 | 63 |
| neu | 19 | 46 | 99 |

### By density

| Density | n | Accuracy | Macro F1 |
|---|---:|---:|---:|
| mono | 172 | 0.628 | 0.614 |
| low | 132 | 0.644 | 0.645 |
| med | 112 | 0.536 | 0.509 |
| high | 59 | 0.559 | 0.502 |

## tfidf_char + logreg

### Per-class metrics

| Class | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| pos | 171 | 0.697 | 0.620 | 0.656 |
| neg | 140 | 0.476 | 0.493 | 0.484 |
| neu | 164 | 0.522 | 0.567 | 0.544 |

### Confusion matrix

Rows are reference labels; columns are predictions.

| Reference \ predicted | pos | neg | neu |
|---|---:|---:|---:|
| pos | 106 | 30 | 35 |
| neg | 21 | 69 | 50 |
| neu | 25 | 46 | 93 |

### By density

| Density | n | Accuracy | Macro F1 |
|---|---:|---:|---:|
| mono | 172 | 0.587 | 0.583 |
| low | 132 | 0.568 | 0.569 |
| med | 112 | 0.509 | 0.490 |
| high | 59 | 0.593 | 0.580 |

## tfidf_word + logreg

### Per-class metrics

| Class | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| pos | 171 | 0.557 | 0.544 | 0.550 |
| neg | 140 | 0.346 | 0.379 | 0.362 |
| neu | 164 | 0.394 | 0.372 | 0.382 |

### Confusion matrix

Rows are reference labels; columns are predictions.

| Reference \ predicted | pos | neg | neu |
|---|---:|---:|---:|
| pos | 93 | 37 | 41 |
| neg | 34 | 53 | 53 |
| neu | 40 | 63 | 61 |

### By density

| Density | n | Accuracy | Macro F1 |
|---|---:|---:|---:|
| mono | 172 | 0.483 | 0.471 |
| low | 132 | 0.492 | 0.494 |
| med | 112 | 0.295 | 0.286 |
| high | 59 | 0.441 | 0.431 |

## xlmr + logreg

### Per-class metrics

| Class | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| pos | 171 | 0.601 | 0.643 | 0.621 |
| neg | 140 | 0.519 | 0.300 | 0.380 |
| neu | 164 | 0.455 | 0.585 | 0.512 |

### Confusion matrix

Rows are reference labels; columns are predictions.

| Reference \ predicted | pos | neg | neu |
|---|---:|---:|---:|
| pos | 110 | 10 | 51 |
| neg | 34 | 42 | 64 |
| neu | 39 | 29 | 96 |

### By density

| Density | n | Accuracy | Macro F1 |
|---|---:|---:|---:|
| mono | 172 | 0.564 | 0.550 |
| low | 132 | 0.500 | 0.489 |
| med | 112 | 0.455 | 0.407 |
| high | 59 | 0.576 | 0.486 |
````

</details>

<a id="source-reports-sprint4-review-comparison-md"></a>

<details>
<summary>reports/sprint4_review_comparison.md</summary>

SHA-256: `e8ee851149ab9603d316c6ebb2ea068a0a04213e24d98a9c47c92a9d7fefd626`

````markdown
> Historical experiment. Current results: [human_v2](final_report.md).

# Representation comparison

Generated by `src/eval/compare.py` from `predictions_sprint4_ai_review.csv`. 98 comments, 4 representations.

## Overall (H1)

Macro-F1 over the blind AI review predictions. Accuracy is shown only next to the majority-class floor it has to beat.

Majority-class floor: **0.459** accuracy (always predict `pos`).

| Representation | macro-F1 | accuracy | vs floor |
|---|---|---|---|
| fasttext | **0.532** | 0.571 | +0.112 |
| tfidf_char | **0.552** | 0.571 | +0.112 |
| tfidf_word | **0.462** | 0.480 | +0.020 |
| xlmr | **0.371** | 0.398 | -0.061 |

Best overall: **tfidf_char** (macro-F1 0.552).

## By code-switching density (H2, H3)

Each bucket against its own majority-class floor - a bucket dominated by one class flatters every model in it.

| Bucket | n | floor | fasttext | tfidf_char | tfidf_word | xlmr |
|---|---|---|---|---|---|---|
| mono **(thin)** | 64 | 0.469 | 0.569 | 0.524 | 0.472 | 0.369 |
| low **(thin)** | 13 | 0.462 | 0.502 | 0.605 | 0.456 | 0.261 |
| med **(thin)** | 14 | 0.571 | 0.321 | 0.500 | 0.288 | 0.264 |
| high **(thin)** | 7 | 0.429 | 0.300 | 0.417 | 0.378 | 0.457 |

### Does XLM-R's margin shrink with density? (H2)

| Bucket | n | xlmr | best of the rest | margin |
|---|---|---|---|---|
| mono | 64 | 0.369 | 0.569 | **-0.200** |
| low | 13 | 0.261 | 0.605 | **-0.345** |
| med | 14 | 0.264 | 0.500 | **-0.236** |
| high | 7 | 0.457 | 0.417 | **+0.040** |

H2 predicts this margin falls from `mono` to `high`. Read it together with the bucket sizes - a margin computed on under ~100 items is not evidence in either direction.

## Pairwise significance (McNemar, Holm-Bonferroni)

Paired on the same comments. `n01`/`n10` are the discordant counts - the only ones the test uses.

| Comparison | Scope | n | n01 | n10 | p | p (Holm) | |
|---|---|---|---|---|---|---|---|
| fasttext vs tfidf_char | all | 98 | 12 | 12 | 1.0000 | 1.0000 |  |
| fasttext vs tfidf_char | mono | 64 | 7 | 12 | 0.3593 | 1.0000 |  |
| fasttext vs tfidf_word | all | 98 | 15 | 24 | 0.1996 | 1.0000 |  |
| fasttext vs tfidf_word | mono | 64 | 11 | 18 | 0.2649 | 1.0000 |  |
| fasttext vs xlmr | all | 98 | 8 | 25 | 0.0046 | 0.0501 |  |
| fasttext vs xlmr | mono | 64 | 3 | 17 | 0.0026 | 0.0309 | **significant** |
| tfidf_char vs tfidf_word | all | 98 | 8 | 17 | 0.1078 | 0.8620 |  |
| tfidf_char vs tfidf_word | mono | 64 | 6 | 8 | 0.7905 | 1.0000 |  |
| tfidf_char vs xlmr | all | 98 | 9 | 26 | 0.0060 | 0.0599 |  |
| tfidf_char vs xlmr | mono | 64 | 6 | 15 | 0.0784 | 0.7052 |  |
| tfidf_word vs xlmr | all | 98 | 17 | 25 | 0.2800 | 1.0000 |  |
| tfidf_word vs xlmr | mono | 64 | 11 | 18 | 0.2649 | 1.0000 |  |

1 of 12 comparisons survive correction.

## Length control

Short comments are harder for every model. If `high` comments are also systematically shorter, a drop there is length, not mixing - so the length distribution has to be on the table next to the H2 result.

| Bucket | n | median tokens | mean |
|---|---|---|---|
| mono | 64 | 10 | 14.4 |
| low | 13 | 12 | 21.7 |
| med | 14 | 8 | 10.4 |
| high | 7 | 11 | 17.1 |

## Confusion matrix - tfidf_char

Rows = gold, columns = predicted.

| | pos | neg | neu |
|---|---|---|---|
| **pos** | 27 | 9 | 9 |
| **neg** | 2 | 10 | 17 |
| **neu** | 1 | 4 | 19 |
````

</details>

<a id="source-reports-sprint4-review-metrics-md"></a>

<details>
<summary>reports/sprint4_review_metrics.md</summary>

SHA-256: `3e53123e4cf70a37f2eada1789fa58e1b7c37667ec1a1ebf9239d1afdbd5186f`

````markdown
> Historical experiment. Current results: [human_v2](final_report.md).

# Sprint 4 representation metrics: blind AI review

Video-disjoint blind AI review: **98 comments**. Training sentiment labels came from a local AI model; test labels came from Codex without seeing those predictions. This is not human-gold accuracy or human inter-annotator agreement. An alternate annotation model was inspected on this review before final model selection, so these scores are exploratory. The corpus is density-enriched; these scores describe this sample, not natural YouTube prevalence.

| Representation | Classifier | n | Accuracy | Macro precision | Macro recall | Macro F1 |
|---|---|---:|---:|---:|---:|---:|
| fasttext | logreg | 98 | 0.571 | 0.569 | 0.551 | 0.532 |
| tfidf_char | logreg | 98 | 0.571 | 0.586 | 0.579 | 0.552 |
| tfidf_word | logreg | 98 | 0.480 | 0.465 | 0.464 | 0.462 |
| xlmr | logreg | 98 | 0.398 | 0.443 | 0.402 | 0.371 |

## fasttext + logreg

### Per-class metrics

| Class | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| pos | 45 | 0.842 | 0.711 | 0.771 |
| neg | 29 | 0.500 | 0.276 | 0.356 |
| neu | 24 | 0.364 | 0.667 | 0.471 |

### Confusion matrix

Rows are reference labels; columns are predictions.

| Reference \ predicted | pos | neg | neu |
|---|---:|---:|---:|
| pos | 32 | 4 | 9 |
| neg | 2 | 8 | 19 |
| neu | 4 | 4 | 16 |

### By density

| Density | n | Accuracy | Macro F1 |
|---|---:|---:|---:|
| mono | 64 | 0.625 | 0.569 |
| low | 13 | 0.538 | 0.502 |
| med | 14 | 0.429 | 0.321 |
| high | 7 | 0.429 | 0.300 |

## tfidf_char + logreg

### Per-class metrics

| Class | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| pos | 45 | 0.900 | 0.600 | 0.720 |
| neg | 29 | 0.435 | 0.345 | 0.385 |
| neu | 24 | 0.422 | 0.792 | 0.551 |

### Confusion matrix

Rows are reference labels; columns are predictions.

| Reference \ predicted | pos | neg | neu |
|---|---:|---:|---:|
| pos | 27 | 9 | 9 |
| neg | 2 | 10 | 17 |
| neu | 1 | 4 | 19 |

### By density

| Density | n | Accuracy | Macro F1 |
|---|---:|---:|---:|
| mono | 64 | 0.547 | 0.524 |
| low | 13 | 0.615 | 0.605 |
| med | 14 | 0.643 | 0.500 |
| high | 7 | 0.571 | 0.417 |

## tfidf_word + logreg

### Per-class metrics

| Class | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| pos | 45 | 0.632 | 0.533 | 0.578 |
| neg | 29 | 0.452 | 0.483 | 0.467 |
| neu | 24 | 0.310 | 0.375 | 0.340 |

### Confusion matrix

Rows are reference labels; columns are predictions.

| Reference \ predicted | pos | neg | neu |
|---|---:|---:|---:|
| pos | 24 | 11 | 10 |
| neg | 5 | 14 | 10 |
| neu | 9 | 6 | 9 |

### By density

| Density | n | Accuracy | Macro F1 |
|---|---:|---:|---:|
| mono | 64 | 0.516 | 0.472 |
| low | 13 | 0.462 | 0.456 |
| med | 14 | 0.357 | 0.288 |
| high | 7 | 0.429 | 0.378 |

## xlmr + logreg

### Per-class metrics

| Class | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| pos | 45 | 0.741 | 0.444 | 0.556 |
| neg | 29 | 0.333 | 0.138 | 0.195 |
| neu | 24 | 0.254 | 0.625 | 0.361 |

### Confusion matrix

Rows are reference labels; columns are predictions.

| Reference \ predicted | pos | neg | neu |
|---|---:|---:|---:|
| pos | 20 | 4 | 21 |
| neg | 2 | 4 | 23 |
| neu | 5 | 4 | 15 |

### By density

| Density | n | Accuracy | Macro F1 |
|---|---:|---:|---:|
| mono | 64 | 0.406 | 0.369 |
| low | 13 | 0.308 | 0.261 |
| med | 14 | 0.357 | 0.264 |
| high | 7 | 0.571 | 0.457 |
````

</details>

<a id="source-reports-sprint4-status-md"></a>

<details>
<summary>reports/sprint4_status.md</summary>

SHA-256: `8ab78bd30d1cf5e1c606f86070321a816f2dba5a1911b155f2aab450419648c6`

````markdown
> Historical experiment. Current results: [human_v2](final_report.md).

# Sprint 4 — multilingual transformer representation

The week 10 comparison supersedes the earlier significance calculation and density
tables below. It fits fastText on training videos only and uses video-level
permutation of paired predictions on the AI review. [Current results](sprint5_status.md)

## Implementation and evaluation

- Frozen `FacebookAI/xlm-roberta-base` encoder at commit
  `e73636d4f797dec63c3081bb6ed5c7b0bb3f2089`, mean pooling over
  non-padding tokens, L2 normalization, then the same class-balanced logistic
  regression (`C=1`, seed 2026) as the baselines. No encoder fine-tuning.
- The same cleaned comment text is tokenized with a 256-token limit. In the
  557-row silver training corpus, 7 comments exceed this limit; none of the
  98 blind AI review comments do. See `sprint4_corpus_audit.md`.
- All four representations use the frozen video-grouped five-fold split:
  475 out-of-fold predictions and 82 reserved silver-label test rows. The
  video-disjoint blind AI review trains on the 557 silver rows and evaluates
  the same 98 reviewed comments as the Sprint 3 baselines. It does not use
  the reserved 82 silver-label rows as a second test.
- Re-running the three baselines produced exactly the same 1,425 CV and 294
  review predictions as Sprint 3. The comparison uses paired predictions
  with identical IDs, reference labels, density, and fold assignments.

## Results

| Representation | Silver CV macro-F1 (n=475) | Blind AI review macro-F1 (n=98) | Review accuracy |
|---|---:|---:|---:|
| Word TF-IDF | 0.432 | 0.462 | 0.480 |
| Character TF-IDF | 0.561 | **0.552** | 0.571 |
| fastText | **0.593** | 0.532 | 0.571 |
| Frozen XLM-R | 0.505 | 0.371 | 0.398 |

The transformer does not lead this comparison. On the review set it predicts
only 4 of 29 negative comments correctly (recall 0.138), and its accuracy is
below the positive-majority floor of 0.459. On silver CV, fastText exceeds
XLM-R by 0.088 macro-F1. The paired accuracy difference between fastText and
XLM-R passes Holm correction across the CV comparison family (adjusted
McNemar p=0.0369). This test concerns paired correctness, not a macro-F1
confidence interval, and CV predictions are dependent through overlapping
training folds. Treat this as an exploratory comparison.

The density breakdown does not show a monotone XLM-R advantage or a monotone
decline in its margin. The review has only 7 high-density examples, so it
cannot settle H2. Full precision, recall, class F1, confusion matrices and
density tables are in `sprint4_cv_metrics.md` and `sprint4_review_metrics.md`;
paired comparisons are in `sprint4_cv_comparison.md` and
`sprint4_review_comparison.md`.

## Limits and next gate

The sentiment training labels are silver predictions from a sentiment-tuned
XLM-R model. That model shares an architecture family with the evaluated
encoder, which can bias silver-label agreement toward the transformer. The
review labels were assigned by Codex AI without seeing the local predictions,
but another annotation model was inspected on this review during Sprint 3.
Neither source is a human-gold test. The original human annotation remains
incomplete (24 of 1,000 pass-one labels when last audited). Conclusions about
real Kazakh–Russian sentiment performance require the human corpus and a
fresh video-disjoint human test.

## Reproduce

From the repository root, with `requirements.txt` installed:

```bash
python -m src.eval.transformer_audit
python -m src.models.run_cv --labeled data/labeled/corpus_silver_train.csv --folds data/labeled/folds_silver.json --reps tfidf_word tfidf_char fasttext xlmr --out data/labeled/predictions_sprint4_silver_cv.csv
python -m src.models.run_review_holdout --reps tfidf_word tfidf_char fasttext xlmr --out data/labeled/predictions_sprint4_ai_review.csv --test data/labeled/auxiliary_review/holdout.csv --protocol blind_ai_review
python -m src.eval.baseline_report --pred data/labeled/predictions_sprint4_silver_cv.csv --out reports/sprint4_cv_metrics.md --title "Sprint 4 representation metrics: silver CV"
python -m src.eval.baseline_report --pred data/labeled/predictions_sprint4_ai_review.csv --protocol blind_ai_review --out reports/sprint4_review_metrics.md --title "Sprint 4 representation metrics: blind AI review"
python -m src.eval.compare --pred data/labeled/predictions_sprint4_silver_cv.csv --out reports/sprint4_cv_comparison.md
python -m src.eval.compare --pred data/labeled/predictions_sprint4_ai_review.csv --out reports/sprint4_review_comparison.md
```

Large model files and unsampled comment data remain local in `models_cache/`
and `data/interim/`. Reproducing the fastText baseline requires the original
unsampled clean corpus and sampling manifest; the pinned XLM-R checkpoint is
downloaded on first use.
````

</details>

<a id="source-reports-sprint5-comparison-md"></a>

<details>
<summary>reports/sprint5_comparison.md</summary>

SHA-256: `0bb5353db003703e3e6551b60d0bb2b45997bf0d6e1cae09df12edee8ab49dca`

````markdown
> Historical experiment. Current results: [human_v2](final_report.md).

# Sprint 5 comparative experiments

Four frozen representations × two class-balanced linear classifiers. The same examples and labels are paired within each evaluation set. All systems use C=1. In the corrected experiment fastText fits unsampled text from the training videos separately for each split.

CV uses silver labels from a sentiment model; the video-disjoint review uses blind Codex AI labels. Neither set is human gold. The review was inspected with another annotation model during Sprint 3, so even its inferential results are exploratory. Density-enriched sampling means scores do not estimate natural YouTube prevalence.

CV: 475 comments, 101 videos; review: 98 comments, 75 videos.

### Silver out-of-fold CV (descriptive)

| Representation | Classifier | Macro-F1 | Accuracy | Negative recall |
|---|---|---:|---:|---:|
| tfidf_word | logreg | 0.432 | 0.436 | 0.379 |
| tfidf_word | svm | 0.402 | 0.408 | 0.300 |
| tfidf_char | logreg | 0.561 | 0.564 | 0.493 |
| tfidf_char | svm | 0.533 | 0.539 | 0.457 |
| fasttext | logreg | 0.574 | 0.583 | 0.407 |
| fasttext | svm | 0.571 | 0.589 | 0.350 |
| xlmr | logreg | 0.505 | 0.522 | 0.300 |
| xlmr | svm | 0.524 | 0.556 | 0.250 |

Density analysis includes 441 of 475 comments with at least five words assigned to Kazakh or Russian. Both sets use the same deterministic word counts. Median length uses the corpus word-token count.

| Density | n | Median length | Majority accuracy | tfidf_word | tfidf_char | fasttext | xlmr |
|---|---:|---:|---:|---:|---:|---:|---:|
| mono | 162 | 12 | 0.407 | 0.466 | 0.600 | 0.618 | 0.520 |
| low | 130 | 19 | 0.346 | 0.486 | 0.555 | 0.570 | 0.490 |
| med | 95 | 10 | 0.400 | 0.313 | 0.517 | 0.542 | 0.429 |
| high | 54 | 11 | 0.389 | 0.454 | 0.599 | 0.464 | 0.477 |

Density table uses logistic regression, the prespecified representation comparison. Cells with fewer than 20 examples are descriptive only.

### Blind AI review

| Representation | Classifier | Macro-F1 | Accuracy | Negative recall |
|---|---|---:|---:|---:|
| tfidf_word | logreg | 0.462 | 0.480 | 0.483 |
| tfidf_word | svm | 0.426 | 0.449 | 0.414 |
| tfidf_char | logreg | 0.552 | 0.571 | 0.345 |
| tfidf_char | svm | 0.537 | 0.551 | 0.414 |
| fasttext | logreg | 0.478 | 0.551 | 0.103 |
| fasttext | svm | 0.473 | 0.531 | 0.138 |
| xlmr | logreg | 0.371 | 0.398 | 0.138 |
| xlmr | svm | 0.352 | 0.418 | 0.034 |

Density analysis includes 87 of 98 comments with at least five words assigned to Kazakh or Russian. Both sets use the same deterministic word counts. Median length uses the corpus word-token count.

| Density | n | Median length | Majority accuracy | tfidf_word | tfidf_char | fasttext | xlmr |
|---|---:|---:|---:|---:|---:|---:|---:|
| mono | 24 | 8.5 | 0.625 | 0.378 | 0.536 | 0.503 | 0.451 |
| low | 30 | 11.5 | 0.433 | 0.479 | 0.506 | 0.436 | 0.365 |
| med | 21 | 14 | 0.476 | 0.434 | 0.396 | 0.329 | 0.264 |
| high | 12 | 7.5 | 0.333 | 0.367 | 0.653 | 0.500 | 0.283 |

Density table uses logistic regression, the prespecified representation comparison. Cells with fewer than 20 examples are descriptive only.

### Paired comparisons on the blind AI review

98 comments in 75 videos. Difference is first system minus second. 95% percentile intervals resample videos (10000 draws; seed 2026). The two-sided macro-F1 permutation swaps predictions for whole videos; Holm correction covers all 16 comparisons below. Exact McNemar p-values test paired accuracy and are unadjusted diagnostics, not the primary test.

| First | Second | Δ macro-F1 | 95% video CI | permutation p | Holm p | McNemar n01/n10 | McNemar p |
|---|---|---:|---:|---:|---:|---:|---:|
| tfidf_word+logreg | tfidf_char+logreg | -0.090 | [-0.196, +0.012] | 0.1064 | 1.0000 | 17/8 | 0.1078 |
| tfidf_word+logreg | fasttext+logreg | -0.017 | [-0.138, +0.094] | 0.8024 | 1.0000 | 22/15 | 0.3240 |
| tfidf_word+logreg | xlmr+logreg | +0.091 | [-0.033, +0.210] | 0.1674 | 1.0000 | 17/25 | 0.2800 |
| tfidf_char+logreg | fasttext+logreg | +0.074 | [-0.018, +0.162] | 0.1438 | 1.0000 | 9/11 | 0.8238 |
| tfidf_char+logreg | xlmr+logreg | +0.181 | [+0.064, +0.293] | 0.0037 | 0.0555 | 9/26 | 0.0060 |
| fasttext+logreg | xlmr+logreg | +0.107 | [+0.006, +0.212] | 0.0517 | 0.6720 | 6/21 | 0.0059 |
| tfidf_word+svm | tfidf_char+svm | -0.111 | [-0.221, -0.003] | 0.0589 | 0.7067 | 20/10 | 0.0987 |
| tfidf_word+svm | fasttext+svm | -0.046 | [-0.161, +0.064] | 0.4658 | 1.0000 | 23/15 | 0.2559 |
| tfidf_word+svm | xlmr+svm | +0.075 | [-0.043, +0.188] | 0.2826 | 1.0000 | 20/23 | 0.7608 |
| tfidf_char+svm | fasttext+svm | +0.065 | [-0.033, +0.157] | 0.2259 | 1.0000 | 11/13 | 0.8388 |
| tfidf_char+svm | xlmr+svm | +0.185 | [+0.078, +0.290] | 0.0034 | 0.0544 | 11/24 | 0.0410 |
| fasttext+svm | xlmr+svm | +0.121 | [+0.032, +0.212] | 0.0126 | 0.1764 | 8/19 | 0.0522 |
| tfidf_word+logreg | tfidf_word+svm | +0.035 | [-0.010, +0.083] | 0.1413 | 1.0000 | 3/6 | 0.5078 |
| tfidf_char+logreg | tfidf_char+svm | +0.015 | [-0.044, +0.077] | 0.6519 | 1.0000 | 4/6 | 0.7539 |
| fasttext+logreg | fasttext+svm | +0.006 | [-0.037, +0.046] | 0.9200 | 1.0000 | 1/3 | 0.6250 |
| xlmr+logreg | xlmr+svm | +0.019 | [-0.044, +0.085] | 0.6361 | 1.0000 | 5/3 | 0.7266 |

Holm-adjusted p < 0.05: 0 of 16.

CV results are descriptive: overlapping training folds make a naive McNemar test on pooled out-of-fold rows anti-conservative. The eligible high-density review group contains 12 comments. Subgroup scores are descriptive.
````

</details>

<a id="source-reports-sprint5-cv-metrics-md"></a>

<details>
<summary>reports/sprint5_cv_metrics.md</summary>

SHA-256: `4990f859f444749d09e21c2d00aa4845ad1ad5c7d5284e798c12ca55e5914975`

````markdown
> Historical experiment. Current results: [human_v2](final_report.md).

# Sprint 5 silver CV metrics

Out-of-fold predictions: **475 comments**. Frozen held-out test items are excluded. The corpus is density-enriched; these scores describe this sample, not natural YouTube prevalence.

| Representation | Classifier | n | Accuracy | Macro precision | Macro recall | Macro F1 |
|---|---|---:|---:|---:|---:|---:|
| fasttext | logreg | 475 | 0.583 | 0.583 | 0.573 | 0.574 |
| fasttext | svm | 475 | 0.589 | 0.578 | 0.576 | 0.571 |
| tfidf_char | logreg | 475 | 0.564 | 0.565 | 0.560 | 0.561 |
| tfidf_char | svm | 475 | 0.539 | 0.534 | 0.534 | 0.533 |
| tfidf_word | logreg | 475 | 0.436 | 0.432 | 0.431 | 0.432 |
| tfidf_word | svm | 475 | 0.408 | 0.402 | 0.402 | 0.402 |
| xlmr | logreg | 475 | 0.522 | 0.525 | 0.510 | 0.505 |
| xlmr | svm | 475 | 0.556 | 0.573 | 0.538 | 0.524 |

## fasttext + logreg

### Per-class metrics

| Class | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| pos | 171 | 0.742 | 0.673 | 0.706 |
| neg | 140 | 0.491 | 0.407 | 0.445 |
| neu | 164 | 0.515 | 0.640 | 0.571 |

### Confusion matrix

Rows are reference labels; columns are predictions.

| Reference \ predicted | pos | neg | neu |
|---|---:|---:|---:|
| pos | 115 | 22 | 34 |
| neg | 18 | 57 | 65 |
| neu | 22 | 37 | 105 |

### By density

Groups use the deterministic Kazakh and Russian word counts. At least five counted words are required.

| Density | n | Accuracy | Macro F1 |
|---|---:|---:|---:|
| mono | 162 | 0.623 | 0.618 |
| low | 130 | 0.569 | 0.570 |
| med | 95 | 0.579 | 0.542 |
| high | 54 | 0.537 | 0.464 |

## fasttext + svm

### Per-class metrics

| Class | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| pos | 171 | 0.720 | 0.737 | 0.728 |
| neg | 140 | 0.490 | 0.350 | 0.408 |
| neu | 164 | 0.525 | 0.640 | 0.577 |

### Confusion matrix

Rows are reference labels; columns are predictions.

| Reference \ predicted | pos | neg | neu |
|---|---:|---:|---:|
| pos | 126 | 17 | 28 |
| neg | 24 | 49 | 67 |
| neu | 25 | 34 | 105 |

### By density

Groups use the deterministic Kazakh and Russian word counts. At least five counted words are required.

| Density | n | Accuracy | Macro F1 |
|---|---:|---:|---:|
| mono | 162 | 0.623 | 0.612 |
| low | 130 | 0.592 | 0.583 |
| med | 95 | 0.516 | 0.460 |
| high | 54 | 0.630 | 0.532 |

## tfidf_char + logreg

### Per-class metrics

| Class | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| pos | 171 | 0.697 | 0.620 | 0.656 |
| neg | 140 | 0.476 | 0.493 | 0.484 |
| neu | 164 | 0.522 | 0.567 | 0.544 |

### Confusion matrix

Rows are reference labels; columns are predictions.

| Reference \ predicted | pos | neg | neu |
|---|---:|---:|---:|
| pos | 106 | 30 | 35 |
| neg | 21 | 69 | 50 |
| neu | 25 | 46 | 93 |

### By density

Groups use the deterministic Kazakh and Russian word counts. At least five counted words are required.

| Density | n | Accuracy | Macro F1 |
|---|---:|---:|---:|
| mono | 162 | 0.605 | 0.600 |
| low | 130 | 0.554 | 0.555 |
| med | 95 | 0.537 | 0.517 |
| high | 54 | 0.611 | 0.599 |

## tfidf_char + svm

### Per-class metrics

| Class | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| pos | 171 | 0.637 | 0.637 | 0.637 |
| neg | 140 | 0.444 | 0.457 | 0.451 |
| neu | 164 | 0.519 | 0.506 | 0.512 |

### Confusion matrix

Rows are reference labels; columns are predictions.

| Reference \ predicted | pos | neg | neu |
|---|---:|---:|---:|
| pos | 109 | 31 | 31 |
| neg | 30 | 64 | 46 |
| neu | 32 | 49 | 83 |

### By density

Groups use the deterministic Kazakh and Russian word counts. At least five counted words are required.

| Density | n | Accuracy | Macro F1 |
|---|---:|---:|---:|
| mono | 162 | 0.580 | 0.568 |
| low | 130 | 0.554 | 0.555 |
| med | 95 | 0.442 | 0.432 |
| high | 54 | 0.648 | 0.639 |

## tfidf_word + logreg

### Per-class metrics

| Class | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| pos | 171 | 0.557 | 0.544 | 0.550 |
| neg | 140 | 0.346 | 0.379 | 0.362 |
| neu | 164 | 0.394 | 0.372 | 0.382 |

### Confusion matrix

Rows are reference labels; columns are predictions.

| Reference \ predicted | pos | neg | neu |
|---|---:|---:|---:|
| pos | 93 | 37 | 41 |
| neg | 34 | 53 | 53 |
| neu | 40 | 63 | 61 |

### By density

Groups use the deterministic Kazakh and Russian word counts. At least five counted words are required.

| Density | n | Accuracy | Macro F1 |
|---|---:|---:|---:|
| mono | 162 | 0.481 | 0.466 |
| low | 130 | 0.485 | 0.486 |
| med | 95 | 0.326 | 0.313 |
| high | 54 | 0.463 | 0.454 |

## tfidf_word + svm

### Per-class metrics

| Class | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| pos | 171 | 0.524 | 0.520 | 0.522 |
| neg | 140 | 0.316 | 0.300 | 0.308 |
| neu | 164 | 0.366 | 0.384 | 0.375 |

### Confusion matrix

Rows are reference labels; columns are predictions.

| Reference \ predicted | pos | neg | neu |
|---|---:|---:|---:|
| pos | 89 | 34 | 48 |
| neg | 37 | 42 | 61 |
| neu | 44 | 57 | 63 |

### By density

Groups use the deterministic Kazakh and Russian word counts. At least five counted words are required.

| Density | n | Accuracy | Macro F1 |
|---|---:|---:|---:|
| mono | 162 | 0.414 | 0.398 |
| low | 130 | 0.454 | 0.453 |
| med | 95 | 0.368 | 0.354 |
| high | 54 | 0.389 | 0.384 |

## xlmr + logreg

### Per-class metrics

| Class | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| pos | 171 | 0.601 | 0.643 | 0.621 |
| neg | 140 | 0.519 | 0.300 | 0.380 |
| neu | 164 | 0.455 | 0.585 | 0.512 |

### Confusion matrix

Rows are reference labels; columns are predictions.

| Reference \ predicted | pos | neg | neu |
|---|---:|---:|---:|
| pos | 110 | 10 | 51 |
| neg | 34 | 42 | 64 |
| neu | 39 | 29 | 96 |

### By density

Groups use the deterministic Kazakh and Russian word counts. At least five counted words are required.

| Density | n | Accuracy | Macro F1 |
|---|---:|---:|---:|
| mono | 162 | 0.537 | 0.520 |
| low | 130 | 0.500 | 0.490 |
| med | 95 | 0.474 | 0.429 |
| high | 54 | 0.556 | 0.477 |

## xlmr + svm

### Per-class metrics

| Class | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| pos | 171 | 0.595 | 0.731 | 0.656 |
| neg | 140 | 0.625 | 0.250 | 0.357 |
| neu | 164 | 0.498 | 0.634 | 0.558 |

### Confusion matrix

Rows are reference labels; columns are predictions.

| Reference \ predicted | pos | neg | neu |
|---|---:|---:|---:|
| pos | 125 | 5 | 41 |
| neg | 41 | 35 | 64 |
| neu | 44 | 16 | 104 |

### By density

Groups use the deterministic Kazakh and Russian word counts. At least five counted words are required.

| Density | n | Accuracy | Macro F1 |
|---|---:|---:|---:|
| mono | 162 | 0.580 | 0.554 |
| low | 130 | 0.523 | 0.502 |
| med | 95 | 0.505 | 0.441 |
| high | 54 | 0.611 | 0.483 |
````

</details>

<a id="source-reports-sprint5-human-review-md"></a>

<details>
<summary>reports/sprint5_human_review.md</summary>

SHA-256: `2136eb1f0d1fc0b62a8816015c3b99ff3697d5a6149e758387b960f7785f6bd4`

````markdown
> Historical experiment. Current results: [human_v2](final_report.md).

# Sprint 5. Human annotation evaluation

One person blindly annotated sentiment for 100 comments. Positive: 46, negative: 16, neutral: 34, skipped: 4. Model evaluation includes 96 comments from 74 videos.

All systems were trained on the original 557 comments with automatic labels. For 2 comments previously skipped by the automated reviewer, predictions were reconstructed using the same settings and training data. On the shared subset, every prediction matched the saved version.

## Human–automated-review agreement

Across all comments, including `skip`, agreement was 69 of 100 labels (Cohen's κ = 0.533). For comments with usable labels from both sources, agreement was 69 of 94 labels (κ = 0.589).

| Human / automated review | pos | neg | neu | skip |
|---|---:|---:|---:|---:|
| pos | 38 | 3 | 4 | 1 |
| neg | 0 | 14 | 1 | 1 |
| neu | 5 | 12 | 17 | 0 |
| skip | 2 | 0 | 2 | 0 |

The Cardiff model that supplied the training labels agreed with the human on 62 of 96 comments (κ = 0.455). This comparison includes comments that received one of the three human sentiment labels.

## Metrics for the eight systems

Macro-F1 on the shared subset of 94 comments compares the same predictions under two sources of reference labels. As a reference, a constant label `pos` gives accuracy 0.479 on 96 human annotations.

| Representation | Classifier | Human macro-F1, all | Human accuracy, all | Human macro-F1, shared | Automated-review macro-F1, shared |
|---|---|---:|---:|---:|---:|
| tfidf_word | logreg | 0.466 | 0.490 | 0.468 | 0.481 |
| tfidf_word | svm | 0.407 | 0.438 | 0.408 | 0.444 |
| tfidf_char | logreg | 0.564 | 0.594 | 0.559 | 0.565 |
| tfidf_char | svm | 0.550 | 0.573 | 0.546 | 0.549 |
| fasttext | logreg | 0.427 | 0.562 | 0.435 | 0.479 |
| fasttext | svm | 0.445 | 0.552 | 0.454 | 0.472 |
| xlmr | logreg | 0.431 | 0.490 | 0.440 | 0.360 |
| xlmr | svm | 0.425 | 0.531 | 0.434 | 0.342 |

### Paired comparisons using human labels

96 comments from 74 videos. Differences are first minus second. 95% percentile intervals resample videos; 10,000 draws, seed 2026. Permutation tests swap whole videos. Holm correction covers all 16 pairs. McNemar values are unadjusted accuracy diagnostics.

| First | Second | Δ macro-F1 | 95% video CI | permutation p | Holm p | McNemar n01/n10 | McNemar p |
|---|---|---:|---:|---:|---:|---:|---:|
| tfidf_word+logreg | tfidf_char+logreg | -0.098 | [-0.203, +0.009] | 0.0818 | 0.9815 | 20/10 | 0.0987 |
| tfidf_word+logreg | fasttext+logreg | +0.039 | [-0.061, +0.133] | 0.5848 | 1.0000 | 23/16 | 0.3368 |
| tfidf_word+logreg | xlmr+logreg | +0.035 | [-0.092, +0.165] | 0.6047 | 1.0000 | 22/22 | 1.0000 |
| tfidf_char+logreg | fasttext+logreg | +0.137 | [+0.038, +0.226] | 0.0400 | 0.5999 | 9/12 | 0.6636 |
| tfidf_char+logreg | xlmr+logreg | +0.133 | [-0.002, +0.265] | 0.0655 | 0.9169 | 11/21 | 0.1102 |
| fasttext+logreg | xlmr+logreg | -0.003 | [-0.104, +0.094] | 0.9611 | 1.0000 | 8/15 | 0.2100 |
| tfidf_word+svm | tfidf_char+svm | -0.143 | [-0.260, -0.023] | 0.0243 | 0.3888 | 23/10 | 0.0351 |
| tfidf_word+svm | fasttext+svm | -0.038 | [-0.150, +0.075] | 0.5782 | 1.0000 | 26/15 | 0.1173 |
| tfidf_word+svm | xlmr+svm | -0.018 | [-0.160, +0.119] | 0.8210 | 1.0000 | 28/19 | 0.2430 |
| tfidf_char+svm | fasttext+svm | +0.105 | [-0.019, +0.219] | 0.1492 | 1.0000 | 12/14 | 0.8450 |
| tfidf_char+svm | xlmr+svm | +0.125 | [-0.012, +0.250] | 0.1056 | 1.0000 | 16/20 | 0.6177 |
| fasttext+svm | xlmr+svm | +0.020 | [-0.086, +0.121] | 0.7088 | 1.0000 | 11/13 | 0.8388 |
| tfidf_word+logreg | tfidf_word+svm | +0.059 | [+0.002, +0.118] | 0.0664 | 0.9169 | 2/7 | 0.1797 |
| tfidf_char+logreg | tfidf_char+svm | +0.014 | [-0.068, +0.095] | 0.7199 | 1.0000 | 5/7 | 0.7744 |
| fasttext+logreg | fasttext+svm | -0.018 | [-0.072, +0.023] | 0.8564 | 1.0000 | 1/2 | 1.0000 |
| xlmr+logreg | xlmr+svm | +0.005 | [-0.066, +0.085] | 0.8463 | 1.0000 | 6/2 | 0.2891 |

Holm-adjusted p < 0.05: 0 of 16.

The evaluation uses one human annotator and a comparison with automatic labels.

## Per-class metrics

| Representation | Classifier | Class | n | Precision | Recall | F1 |
|---|---|---|---:|---:|---:|---:|
| tfidf_word | logreg | pos | 46 | 0.684 | 0.565 | 0.619 |
| tfidf_word | logreg | neg | 16 | 0.300 | 0.562 | 0.391 |
| tfidf_word | logreg | neu | 34 | 0.429 | 0.353 | 0.387 |
| tfidf_word | svm | pos | 46 | 0.595 | 0.543 | 0.568 |
| tfidf_word | svm | neg | 16 | 0.259 | 0.438 | 0.326 |
| tfidf_word | svm | neu | 34 | 0.370 | 0.294 | 0.328 |
| tfidf_char | logreg | pos | 46 | 0.867 | 0.565 | 0.684 |
| tfidf_char | logreg | neg | 16 | 0.348 | 0.500 | 0.410 |
| tfidf_char | logreg | neu | 34 | 0.535 | 0.676 | 0.597 |
| tfidf_char | svm | pos | 46 | 0.812 | 0.565 | 0.667 |
| tfidf_char | svm | neg | 16 | 0.346 | 0.562 | 0.429 |
| tfidf_char | svm | neu | 34 | 0.526 | 0.588 | 0.556 |
| fasttext | logreg | pos | 46 | 0.838 | 0.674 | 0.747 |
| fasttext | logreg | neg | 16 | 0.000 | 0.000 | 0.000 |
| fasttext | logreg | neu | 34 | 0.442 | 0.676 | 0.535 |
| fasttext | svm | pos | 46 | 0.833 | 0.652 | 0.732 |
| fasttext | svm | neg | 16 | 0.091 | 0.062 | 0.074 |
| fasttext | svm | neu | 34 | 0.449 | 0.647 | 0.530 |
| xlmr | logreg | pos | 46 | 0.769 | 0.435 | 0.556 |
| xlmr | logreg | neg | 16 | 0.250 | 0.188 | 0.214 |
| xlmr | logreg | neu | 34 | 0.414 | 0.706 | 0.522 |
| xlmr | svm | pos | 46 | 0.765 | 0.565 | 0.650 |
| xlmr | svm | neg | 16 | 0.143 | 0.062 | 0.087 |
| xlmr | svm | neu | 34 | 0.436 | 0.706 | 0.539 |

## Reproduction

Run from the repository root in PowerShell with the completed `data/labeled/human_review/annotations.csv`.

```powershell
$env:PYTHONHASHSEED = '2026'
python -m src.eval.human_review --prepare
python -m src.models.run_review_holdout --fasttext-training-videos --reps tfidf_word tfidf_char fasttext xlmr --clf logreg svm --test data/labeled/human_review/holdout.csv --out data/labeled/human_review/predictions.csv
python -m src.eval.human_review
```
````

</details>

<a id="source-reports-sprint5-review-metrics-md"></a>

<details>
<summary>reports/sprint5_review_metrics.md</summary>

SHA-256: `8c120249963f51a4ddc6a2740b3ada281eb45af163a3d6492df043a4fcc8db4e`

````markdown
> Historical experiment. Current results: [human_v2](final_report.md).

# Sprint 5 blind AI review metrics

Video-disjoint blind AI review: **98 comments**. Training sentiment labels came from a local AI model; test labels came from Codex without seeing those predictions. This is not human-gold accuracy or human inter-annotator agreement. An alternate annotation model was inspected on this review before final model selection, so these scores are exploratory. The corpus is density-enriched; these scores describe this sample, not natural YouTube prevalence.

| Representation | Classifier | n | Accuracy | Macro precision | Macro recall | Macro F1 |
|---|---|---:|---:|---:|---:|---:|
| fasttext | logreg | 98 | 0.551 | 0.536 | 0.529 | 0.478 |
| fasttext | svm | 98 | 0.531 | 0.514 | 0.505 | 0.473 |
| tfidf_char | logreg | 98 | 0.571 | 0.586 | 0.579 | 0.552 |
| tfidf_char | svm | 98 | 0.551 | 0.558 | 0.553 | 0.537 |
| tfidf_word | logreg | 98 | 0.480 | 0.465 | 0.464 | 0.462 |
| tfidf_word | svm | 98 | 0.449 | 0.427 | 0.427 | 0.426 |
| xlmr | logreg | 98 | 0.398 | 0.443 | 0.402 | 0.371 |
| xlmr | svm | 98 | 0.418 | 0.375 | 0.405 | 0.352 |

## fasttext + logreg

### Per-class metrics

| Class | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| pos | 45 | 0.892 | 0.733 | 0.805 |
| neg | 29 | 0.375 | 0.103 | 0.162 |
| neu | 24 | 0.340 | 0.750 | 0.468 |

### Confusion matrix

Rows are reference labels; columns are predictions.

| Reference \ predicted | pos | neg | neu |
|---|---:|---:|---:|
| pos | 33 | 1 | 11 |
| neg | 2 | 3 | 24 |
| neu | 2 | 4 | 18 |

### By density

Groups use the deterministic Kazakh and Russian word counts. At least five counted words are required.

| Density | n | Accuracy | Macro F1 |
|---|---:|---:|---:|
| mono | 24 | 0.667 | 0.503 |
| low | 30 | 0.467 | 0.436 |
| med | 21 | 0.429 | 0.329 |
| high | 12 | 0.500 | 0.500 |

## fasttext + svm

### Per-class metrics

| Class | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| pos | 45 | 0.889 | 0.711 | 0.790 |
| neg | 29 | 0.333 | 0.138 | 0.195 |
| neu | 24 | 0.320 | 0.667 | 0.432 |

### Confusion matrix

Rows are reference labels; columns are predictions.

| Reference \ predicted | pos | neg | neu |
|---|---:|---:|---:|
| pos | 32 | 3 | 10 |
| neg | 1 | 4 | 24 |
| neu | 3 | 5 | 16 |

### By density

Groups use the deterministic Kazakh and Russian word counts. At least five counted words are required.

| Density | n | Accuracy | Macro F1 |
|---|---:|---:|---:|
| mono | 24 | 0.625 | 0.481 |
| low | 30 | 0.500 | 0.471 |
| med | 21 | 0.381 | 0.305 |
| high | 12 | 0.500 | 0.499 |

## tfidf_char + logreg

### Per-class metrics

| Class | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| pos | 45 | 0.900 | 0.600 | 0.720 |
| neg | 29 | 0.435 | 0.345 | 0.385 |
| neu | 24 | 0.422 | 0.792 | 0.551 |

### Confusion matrix

Rows are reference labels; columns are predictions.

| Reference \ predicted | pos | neg | neu |
|---|---:|---:|---:|
| pos | 27 | 9 | 9 |
| neg | 2 | 10 | 17 |
| neu | 1 | 4 | 19 |

### By density

Groups use the deterministic Kazakh and Russian word counts. At least five counted words are required.

| Density | n | Accuracy | Macro F1 |
|---|---:|---:|---:|
| mono | 24 | 0.667 | 0.536 |
| low | 30 | 0.500 | 0.506 |
| med | 21 | 0.429 | 0.396 |
| high | 12 | 0.667 | 0.653 |

## tfidf_char + svm

### Per-class metrics

| Class | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| pos | 45 | 0.812 | 0.578 | 0.675 |
| neg | 29 | 0.462 | 0.414 | 0.436 |
| neu | 24 | 0.400 | 0.667 | 0.500 |

### Confusion matrix

Rows are reference labels; columns are predictions.

| Reference \ predicted | pos | neg | neu |
|---|---:|---:|---:|
| pos | 26 | 9 | 10 |
| neg | 3 | 12 | 14 |
| neu | 3 | 5 | 16 |

### By density

Groups use the deterministic Kazakh and Russian word counts. At least five counted words are required.

| Density | n | Accuracy | Macro F1 |
|---|---:|---:|---:|
| mono | 24 | 0.583 | 0.456 |
| low | 30 | 0.600 | 0.597 |
| med | 21 | 0.381 | 0.362 |
| high | 12 | 0.583 | 0.561 |

## tfidf_word + logreg

### Per-class metrics

| Class | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| pos | 45 | 0.632 | 0.533 | 0.578 |
| neg | 29 | 0.452 | 0.483 | 0.467 |
| neu | 24 | 0.310 | 0.375 | 0.340 |

### Confusion matrix

Rows are reference labels; columns are predictions.

| Reference \ predicted | pos | neg | neu |
|---|---:|---:|---:|
| pos | 24 | 11 | 10 |
| neg | 5 | 14 | 10 |
| neu | 9 | 6 | 9 |

### By density

Groups use the deterministic Kazakh and Russian word counts. At least five counted words are required.

| Density | n | Accuracy | Macro F1 |
|---|---:|---:|---:|
| mono | 24 | 0.583 | 0.378 |
| low | 30 | 0.500 | 0.479 |
| med | 21 | 0.429 | 0.434 |
| high | 12 | 0.417 | 0.367 |

## tfidf_word + svm

### Per-class metrics

| Class | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| pos | 45 | 0.571 | 0.533 | 0.552 |
| neg | 29 | 0.414 | 0.414 | 0.414 |
| neu | 24 | 0.296 | 0.333 | 0.314 |

### Confusion matrix

Rows are reference labels; columns are predictions.

| Reference \ predicted | pos | neg | neu |
|---|---:|---:|---:|
| pos | 24 | 11 | 10 |
| neg | 8 | 12 | 9 |
| neu | 10 | 6 | 8 |

### By density

Groups use the deterministic Kazakh and Russian word counts. At least five counted words are required.

| Density | n | Accuracy | Macro F1 |
|---|---:|---:|---:|
| mono | 24 | 0.542 | 0.319 |
| low | 30 | 0.433 | 0.417 |
| med | 21 | 0.429 | 0.440 |
| high | 12 | 0.417 | 0.367 |

## xlmr + logreg

### Per-class metrics

| Class | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| pos | 45 | 0.741 | 0.444 | 0.556 |
| neg | 29 | 0.333 | 0.138 | 0.195 |
| neu | 24 | 0.254 | 0.625 | 0.361 |

### Confusion matrix

Rows are reference labels; columns are predictions.

| Reference \ predicted | pos | neg | neu |
|---|---:|---:|---:|
| pos | 20 | 4 | 21 |
| neg | 2 | 4 | 23 |
| neu | 5 | 4 | 15 |

### By density

Groups use the deterministic Kazakh and Russian word counts. At least five counted words are required.

| Density | n | Accuracy | Macro F1 |
|---|---:|---:|---:|
| mono | 24 | 0.500 | 0.451 |
| low | 30 | 0.400 | 0.365 |
| med | 21 | 0.333 | 0.264 |
| high | 12 | 0.250 | 0.283 |

## xlmr + svm

### Per-class metrics

| Class | Support | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| pos | 45 | 0.714 | 0.556 | 0.625 |
| neg | 29 | 0.143 | 0.034 | 0.056 |
| neu | 24 | 0.268 | 0.625 | 0.375 |

### Confusion matrix

Rows are reference labels; columns are predictions.

| Reference \ predicted | pos | neg | neu |
|---|---:|---:|---:|
| pos | 25 | 3 | 17 |
| neg | 4 | 1 | 24 |
| neu | 6 | 3 | 15 |

### By density

Groups use the deterministic Kazakh and Russian word counts. At least five counted words are required.

| Density | n | Accuracy | Macro F1 |
|---|---:|---:|---:|
| mono | 24 | 0.542 | 0.432 |
| low | 30 | 0.400 | 0.365 |
| med | 21 | 0.333 | 0.255 |
| high | 12 | 0.250 | 0.200 |
````

</details>

<a id="source-reports-sprint5-status-md"></a>

<details>
<summary>reports/sprint5_status.md</summary>

SHA-256: `83299f8e16abee07431d1e31f11891c40a4c5172dbb8e950851f9067ca2fa2be`

````markdown
> Historical experiment. Current results: [human_v2](final_report.md).

﻿# Sprint 5 — comparative model experiments

## Evaluation

The grid pairs word TF-IDF, character TF-IDF, fastText and frozen multilingual XLM-R
with class-balanced logistic regression and linear SVM (`C=1`, seed 2026).
TF-IDF vocabularies are fitted within each training split. XLM-R uses mean pooling
and a 256-token limit. fastText fits on unsampled comments from the training
videos of each split. Its five CV training pools contain 16,712–17,260 such
comments and its final training pool contains 25,136.

The frozen five-fold video-grouped CV uses 475 out-of-fold silver comments and
reserves 82 more. The final models train on all 557 silver comments and are compared on
98 usable comments from 75 other videos. Training sentiment comes from a Cardiff
sentiment model. Review sentiment comes from Codex. An alternative labeler was
checked against this review during Sprint 3. Treat the comparison as exploratory.

## Results

| Representation | Silver CV macro-F1, logreg / SVM | Blind AI review macro-F1, logreg / SVM |
|---|---:|---:|
| Word TF-IDF | 0.432 / 0.402 | 0.462 / 0.426 |
| Character TF-IDF | 0.561 / 0.533 | **0.552 / 0.537** |
| fastText | **0.574 / 0.571** | 0.478 / 0.473 |
| Frozen XLM-R | 0.505 / 0.524 | 0.371 / 0.352 |

The CV leader is fastText and the review leader is character TF-IDF. With logistic
regression, the review gap between them is 0.074 macro-F1 with a 95% video
bootstrap interval of −0.018 to +0.162. Character TF-IDF reaches 0.571 accuracy on
the review. Frozen XLM-R with logistic regression reaches 0.398, compared with a
0.459 majority-class accuracy reference. H1 does not receive support in the
tested frozen-encoder setup.

The primary review analysis compares paired differences in macro-F1. It swaps
predictions at the video level in 10,000 seeded two-sided permutations. Holm
correction covers six representation pairs per classifier and four pairs between
classifiers, for 16 tests. The 95% intervals use 10,000 video-level bootstrap
resamples. McNemar scores summarize paired accuracy as unadjusted diagnostics.
CV is descriptive because training folds overlap.

**Zero of 16 comparisons pass Holm correction at 0.05.** The lowest adjusted
p-value is 0.0544 for character TF-IDF versus XLM-R with SVM. The earlier positive
result for fastText versus XLM-R with SVM changes from adjusted p=0.0336 to
0.1764 once fastText excludes text from evaluation videos.

For the subgroup tables, both cohorts use one deterministic count of Kazakh and
Russian words. The analysis retains 441 CV comments (54 high) and 87 review
comments (12 high) with at least five counted words. The all-comment metrics retain
the original 475 and 98 comments. The subgroup sizes, uncertain word assignments,
and differences in comment lengths limit conclusions about H2 and H3.

## Reproduce

Run from the root with the existing cleaned corpus and sample manifest. In
PowerShell, set `$env:PYTHONHASHSEED = '2026'` before starting Python to reproduce
fastText training. The local XLM-R checkpoint is pinned at
`e73636d4f797dec63c3081bb6ed5c7b0bb3f2089`. Set
`$env:HF_HUB_OFFLINE = '1'` when using the populated local cache.

```powershell
$env:PYTHONHASHSEED = '2026'
python -m src.models.run_cv --fasttext-training-videos --labeled data/labeled/corpus_silver_train.csv --folds data/labeled/folds_silver.json --reps tfidf_word tfidf_char fasttext xlmr --clf logreg svm --out data/labeled/predictions_sprint5_grouped_silver_cv.csv
python -m src.models.run_review_holdout --fasttext-training-videos --reps tfidf_word tfidf_char fasttext xlmr --clf logreg svm --out data/labeled/auxiliary_review/predictions.csv --test data/labeled/auxiliary_review/holdout.csv --protocol blind_ai_review
python -m src.eval.sprint5
python -m src.eval.baseline_report --pred data/labeled/predictions_sprint5_grouped_silver_cv.csv --out reports/sprint5_cv_metrics.md --title "Sprint 5 silver CV metrics"
python -m src.eval.baseline_report --pred data/labeled/auxiliary_review/predictions.csv --protocol blind_ai_review --out reports/sprint5_review_metrics.md --title "Sprint 5 blind AI review metrics"
python -m unittest discover -s tests -v
```

The score reports use the frozen `density_word_counts.csv`. To regenerate those
counts with the local density lexicon, run `python -m src.eval.density_groups`.
The historical prediction files keep the previous fastText results.
The rerun matched every TF-IDF and XLM-R prediction from those files.
[Paired tests and subgroup tables](sprint5_comparison.md) ·
[CV metrics](sprint5_cv_metrics.md) · [Review metrics](sprint5_review_metrics.md)

The experiment completes weeks 9–10 under the adopted AI-label protocol.
[Week-by-week audit](week10_audit.md)

One human subsequently annotated the 100 review comments. The eight systems used
the same 557 silver-labeled training items and were evaluated on 96 usable human
labels. Character TF-IDF with logistic regression led with macro-F1 0.564.
None of the 16 paired comparisons passed Holm correction at 0.05.
Cohen's κ between the human and blind Codex reviewers was 0.533 across all 100
including skips. On the 96 usable human labels, Cardiff matched 62 with κ = 0.455.
[Human review results](sprint5_human_review.md)
````

</details>

<a id="source-reports-sprint6-error-analysis-md"></a>

<details>
<summary>reports/sprint6_error_analysis.md</summary>

SHA-256: `6f6c6f3c99e110be91a7555231af1c24092eed1368dbe29e972cb458db643962`

````markdown
> Historical experiment. Current results: [human_v2](final_report.md).

# Sprint 6. Model and error analysis

This analysis uses the main evaluation set of 96 comments from 74 videos. Every macro-F1 score is averaged over the positive, negative and neutral classes.

## Profiles of the eight systems

| Representation | Classifier | Macro-F1 | Errors | Negative examples recognized |
|---|---|---:|---:|---:|
| Word TF-IDF | logreg | 0.466 | 49/96 | 9/16 |
| Word TF-IDF | svm | 0.407 | 54/96 | 7/16 |
| Character TF-IDF | logreg | 0.564 | 39/96 | 8/16 |
| Character TF-IDF | svm | 0.550 | 41/96 | 9/16 |
| fastText | logreg | 0.427 | 42/96 | 0/16 |
| fastText | svm | 0.445 | 43/96 | 1/16 |
| XLM-R | logreg | 0.431 | 49/96 | 3/16 |
| XLM-R | svm | 0.425 | 45/96 | 1/16 |

### Confusion matrices for logistic regression

Each cell gives the prediction counts in `pos / neg / neu` order for the reference class.

| Representation | Reference pos | Reference neg | Reference neu |
|---|---:|---:|---:|
| Word TF-IDF | 26 / 10 / 10 | 1 / 9 / 6 | 11 / 11 / 12 |
| Character TF-IDF | 26 / 7 / 13 | 1 / 8 / 7 | 3 / 8 / 23 |
| fastText | 31 / 1 / 14 | 1 / 0 / 15 | 5 / 6 / 23 |
| XLM-R | 20 / 4 / 22 | 1 / 3 / 12 | 5 / 5 / 24 |

## Code-switching density

Frozen word counts assign a density group to 83 of 96 texts. 2 rows have no frozen counts; the other excluded rows have fewer than five assigned words. They all remain in the overall metrics. Subgroup results are descriptive. Language shares are estimated by a dictionary; some groups are small and differ in class composition.

| Group | n | Videos | pos/neg/neu | Word TF-IDF | Character TF-IDF | fastText | XLM-R |
|---|---:|---:|---:|---:|---:|---:|---:|
| mono | 24 | 24 | 16/3/5 | 0.437 | 0.624 | 0.479 | 0.481 |
| low | 28 | 28 | 10/6/12 | 0.494 | 0.626 | 0.427 | 0.430 |
| med | 20 | 19 | 8/3/9 | 0.459 | 0.459 | 0.408 | 0.341 |
| high | 11 | 11 | 5/2/4 | 0.333 | 0.361 | 0.216 | 0.383 |

## Comment length

Length is taken from the corpus before density grouping. The group boundaries support descriptive comparison. Class composition is shown for every group.

| Group | n | Videos | pos/neg/neu | Word TF-IDF | Character TF-IDF | fastText | XLM-R |
|---|---:|---:|---:|---:|---:|---:|---:|
| ≤6 words | 21 | 21 | 11/1/9 | 0.418 | 0.502 | 0.577 | 0.509 |
| 7–15 words | 52 | 42 | 26/10/16 | 0.445 | 0.592 | 0.370 | 0.347 |
| ≥16 words | 23 | 19 | 9/5/9 | 0.489 | 0.476 | 0.409 | 0.548 |

## Qualitative review

This review covers 12 selected character TF-IDF errors with logistic regression. Reference labels and predictions are preserved. The examples illustrate error mechanisms. Estimating their prevalence would require coding all errors under a shared protocol. The public descriptions shorten the original comments.

| Case | Label | Prediction | Observation | Evidence in the text |
|---:|---|---|---|---|
| 2 | pos | neg | Negation and contrast | The author describes tears as courage. The wording includes 'не слабость' (not weakness). |
| 6 | pos | neu | Language mixing | The author praises the ad-free podcast. The phrase 'тыңдауға кайф' conveys enjoyment. |
| 9 | neu | neg | Informal punctuation | A question about buying clothes ends with '?!' and a Kazakh form of address. |
| 13 | pos | neu | Quotation and ambiguity | The author quotes a statement about Kazakhs; the attitude is mainly conveyed by context. |
| 17 | neg | neu | Informal spelling | Criticism of the host contains elongated vowels in 'бәлеее' and 'қайтааа'. |
| 21 | pos | neu | Language-scope boundary | The words are mostly Uzbek. This is one of the rows previously skipped by Codex. |
| 26 | pos | neg | Slang | The slang word 'ЖЁСТКООО' and laughter accompany clear praise. |
| 48 | neu | pos | Mixed sentiment | A compliment about appearance appears alongside criticism of makeup in this episode. |
| 51 | pos | neg | Emoji and context | Tears and a broken-heart emoji accompany 'так мило' (so sweet). |
| 60 | neg | neu | Mixing and morphology | The criticism embeds the Russian verb 'хайповать' in a Kazakh construction. |
| 87 | pos | neg | Short text | In five words the author calls someone easygoing and comfortable to be around, adding 😍. |
| 89 | pos | neg | Short text and spelling variation | A Kazakh wish for happiness omits distinctive Kazakh letters. |

The case number is the position in the sorted ID list of the 96 evaluation rows. [Metrics and statistical tests](sprint5_human_review.md)

Reproduce from the repository root

```powershell
python -m src.eval.error_analysis
```
````

</details>

<a id="source-reports-tables-analysis-summary-json"></a>

<details>
<summary>reports/tables/analysis_summary.json</summary>

SHA-256: `2e4aeeccd24ab5e6f860e61de86f404a8b085c89db023739f9a3aa1473eabc35`

````json
{
  "metrics": [
    {
      "representation": "tfidf_word",
      "classifier": "logreg",
      "n": 245,
      "accuracy": 0.5142857142857142,
      "macro_precision": 0.4915384615384615,
      "macro_recall": 0.49147911237463476,
      "macro_f1": 0.4892865382587144,
      "cv_macro_f1": 0.4788140405213576
    },
    {
      "representation": "tfidf_word",
      "classifier": "svm",
      "n": 245,
      "accuracy": 0.5142857142857142,
      "macro_precision": 0.4789313399778516,
      "macro_recall": 0.4734217113191805,
      "macro_f1": 0.4746114787724823,
      "cv_macro_f1": 0.4617902166125516
    },
    {
      "representation": "tfidf_char",
      "classifier": "logreg",
      "n": 245,
      "accuracy": 0.563265306122449,
      "macro_precision": 0.5293795127876375,
      "macro_recall": 0.5308653420269254,
      "macro_f1": 0.5281462917761339,
      "cv_macro_f1": 0.5532172907680164
    },
    {
      "representation": "tfidf_char",
      "classifier": "svm",
      "n": 245,
      "accuracy": 0.5673469387755102,
      "macro_precision": 0.5229968164290199,
      "macro_recall": 0.5120505134781578,
      "macro_f1": 0.5082604035830085,
      "cv_macro_f1": 0.5544537444572276
    },
    {
      "representation": "fasttext",
      "classifier": "logreg",
      "n": 245,
      "accuracy": 0.5918367346938775,
      "macro_precision": 0.5949233716475096,
      "macro_recall": 0.5969744102125673,
      "macro_f1": 0.5827291482463897,
      "cv_macro_f1": 0.5623820316640797
    },
    {
      "representation": "fasttext",
      "classifier": "svm",
      "n": 245,
      "accuracy": 0.5959183673469388,
      "macro_precision": 0.5772625413801884,
      "macro_recall": 0.5850210644500066,
      "macro_f1": 0.5781346130183339,
      "cv_macro_f1": 0.5733332446472522
    },
    {
      "representation": "xlmr",
      "classifier": "logreg",
      "n": 245,
      "accuracy": 0.5755102040816327,
      "macro_precision": 0.5768996002914132,
      "macro_recall": 0.5791504863536011,
      "macro_f1": 0.5655210447074213,
      "cv_macro_f1": 0.49729295840042237
    },
    {
      "representation": "xlmr",
      "classifier": "svm",
      "n": 245,
      "accuracy": 0.5306122448979592,
      "macro_precision": 0.5776057678231591,
      "macro_recall": 0.42867924010039515,
      "macro_f1": 0.4038141605515963,
      "cv_macro_f1": 0.3417677530393286
    }
  ],
  "tests": [
    {
      "first": "tfidf_word+logreg",
      "second": "tfidf_char+logreg",
      "delta": -0.03885975351741955,
      "ci_low": -0.12094390995633711,
      "ci_high": 0.050714092358917856,
      "p_permutation": 0.39306069393060694,
      "p_holm": 1.0,
      "n01": 43,
      "n10": 31,
      "p_mcnemar": 0.20067820312938567
    },
    {
      "first": "tfidf_word+logreg",
      "second": "fasttext+logreg",
      "delta": -0.09344260998767528,
      "ci_low": -0.16049217051779974,
      "ci_high": -0.02754898929831379,
      "p_permutation": 0.008999100089991,
      "p_holm": 0.125987401259874,
      "n01": 49,
      "n10": 30,
      "p_mcnemar": 0.04216544399495113
    },
    {
      "first": "tfidf_word+logreg",
      "second": "xlmr+logreg",
      "delta": -0.07623450644870688,
      "ci_low": -0.16589226320521028,
      "ci_high": 0.015421703642594946,
      "p_permutation": 0.1146885311468853,
      "p_holm": 1.0,
      "n01": 52,
      "n10": 37,
      "p_mcnemar": 0.137367971355652
    },
    {
      "first": "tfidf_char+logreg",
      "second": "fasttext+logreg",
      "delta": -0.054582856470255736,
      "ci_low": -0.12168614951591426,
      "ci_high": 0.011246646874623146,
      "p_permutation": 0.1302869713028697,
      "p_holm": 1.0,
      "n01": 39,
      "n10": 32,
      "p_mcnemar": 0.47668779343427553
    },
    {
      "first": "tfidf_char+logreg",
      "second": "xlmr+logreg",
      "delta": -0.037374752931287336,
      "ci_low": -0.1192436153816515,
      "ci_high": 0.04032359377653533,
      "p_permutation": 0.37696230376962303,
      "p_holm": 1.0,
      "n01": 50,
      "n10": 47,
      "p_mcnemar": 0.8392136618440832
    },
    {
      "first": "fasttext+logreg",
      "second": "xlmr+logreg",
      "delta": 0.0172081035389684,
      "ci_low": -0.07101851928761171,
      "ci_high": 0.10108929991927157,
      "p_permutation": 0.6941305869413059,
      "p_holm": 1.0,
      "n01": 50,
      "n10": 54,
      "p_mcnemar": 0.7687918101386723
    },
    {
      "first": "tfidf_word+svm",
      "second": "tfidf_char+svm",
      "delta": -0.033648924810526226,
      "ci_low": -0.11930563473470601,
      "ci_high": 0.05089608395192434,
      "p_permutation": 0.44075592440755923,
      "p_holm": 1.0,
      "n01": 38,
      "n10": 25,
      "p_mcnemar": 0.12991792302255253
    },
    {
      "first": "tfidf_word+svm",
      "second": "fasttext+svm",
      "delta": -0.10352313424585163,
      "ci_low": -0.18099604757935545,
      "ci_high": -0.02452314620823714,
      "p_permutation": 0.012898710128987101,
      "p_holm": 0.16768323167683233,
      "n01": 49,
      "n10": 29,
      "p_mcnemar": 0.030786495821399938
    },
    {
      "first": "tfidf_word+svm",
      "second": "xlmr+svm",
      "delta": 0.07079731822088597,
      "ci_low": -0.042669180602154536,
      "ci_high": 0.18267003533484089,
      "p_permutation": 0.24087591240875914,
      "p_holm": 1.0,
      "n01": 47,
      "n10": 43,
      "p_mcnemar": 0.7520332015985951
    },
    {
      "first": "tfidf_char+svm",
      "second": "fasttext+svm",
      "delta": -0.06987420943532541,
      "ci_low": -0.14368713235963662,
      "ci_high": 0.004375617045402756,
      "p_permutation": 0.08969103089691031,
      "p_holm": 0.9866013398660135,
      "n01": 41,
      "n10": 34,
      "p_mcnemar": 0.48868297090314317
    },
    {
      "first": "tfidf_char+svm",
      "second": "xlmr+svm",
      "delta": 0.1044462430314122,
      "ci_low": 0.007289762800916726,
      "ci_high": 0.1920178752325526,
      "p_permutation": 0.030296970302969704,
      "p_holm": 0.3635636436356364,
      "n01": 33,
      "n10": 42,
      "p_mcnemar": 0.3556992390814873
    },
    {
      "first": "fasttext+svm",
      "second": "xlmr+svm",
      "delta": 0.1743204524667376,
      "ci_low": 0.07338904573369694,
      "ci_high": 0.27138401839833165,
      "p_permutation": 0.0012998700129987,
      "p_holm": 0.0194980501949805,
      "n01": 46,
      "n10": 62,
      "p_mcnemar": 0.14857634761056235
    },
    {
      "first": "tfidf_word+logreg",
      "second": "tfidf_word+svm",
      "delta": 0.0146750594862321,
      "ci_low": -0.023971191878291637,
      "ci_high": 0.05617830681529264,
      "p_permutation": 0.49895010498950104,
      "p_holm": 1.0,
      "n01": 16,
      "n10": 16,
      "p_mcnemar": 1.0
    },
    {
      "first": "tfidf_char+logreg",
      "second": "tfidf_char+svm",
      "delta": 0.019885888193125423,
      "ci_low": -0.024610631396968324,
      "ci_high": 0.06930636493137321,
      "p_permutation": 0.46055394460553944,
      "p_holm": 1.0,
      "n01": 12,
      "n10": 11,
      "p_mcnemar": 1.0
    },
    {
      "first": "fasttext+logreg",
      "second": "fasttext+svm",
      "delta": 0.004594535228055752,
      "ci_low": -0.034094961618656855,
      "ci_high": 0.04343736043628969,
      "p_permutation": 0.8166183381661833,
      "p_holm": 1.0,
      "n01": 12,
      "n10": 11,
      "p_mcnemar": 1.0
    },
    {
      "first": "xlmr+logreg",
      "second": "xlmr+svm",
      "delta": 0.16170688415582496,
      "ci_low": 0.08372380995143322,
      "ci_high": 0.2393894518411693,
      "p_permutation": 0.0008999100089991,
      "p_holm": 0.0143985601439856,
      "n01": 43,
      "n10": 54,
      "p_mcnemar": 0.309933534239007
    }
  ],
  "per_class": [
    {
      "representation": "tfidf_word",
      "classifier": "logreg",
      "label": "pos",
      "support": 115,
      "precision": 0.69,
      "recall": 0.6,
      "f1": 0.641860465116279
    },
    {
      "representation": "tfidf_word",
      "classifier": "logreg",
      "label": "neg",
      "support": 63,
      "precision": 0.38461538461538464,
      "recall": 0.3968253968253968,
      "f1": 0.390625
    },
    {
      "representation": "tfidf_word",
      "classifier": "logreg",
      "label": "neu",
      "support": 67,
      "precision": 0.4,
      "recall": 0.47761194029850745,
      "f1": 0.43537414965986393
    },
    {
      "representation": "tfidf_word",
      "classifier": "svm",
      "label": "pos",
      "support": 115,
      "precision": 0.6046511627906976,
      "recall": 0.6782608695652174,
      "f1": 0.639344262295082
    },
    {
      "representation": "tfidf_word",
      "classifier": "svm",
      "label": "neg",
      "support": 63,
      "precision": 0.48214285714285715,
      "recall": 0.42857142857142855,
      "f1": 0.453781512605042
    },
    {
      "representation": "tfidf_word",
      "classifier": "svm",
      "label": "neu",
      "support": 67,
      "precision": 0.35,
      "recall": 0.31343283582089554,
      "f1": 0.33070866141732286
    },
    {
      "representation": "tfidf_char",
      "classifier": "logreg",
      "label": "pos",
      "support": 115,
      "precision": 0.6896551724137931,
      "recall": 0.6956521739130435,
      "f1": 0.6926406926406926
    },
    {
      "representation": "tfidf_char",
      "classifier": "logreg",
      "label": "neg",
      "support": 63,
      "precision": 0.4520547945205479,
      "recall": 0.5238095238095238,
      "f1": 0.4852941176470588
    },
    {
      "representation": "tfidf_char",
      "classifier": "logreg",
      "label": "neu",
      "support": 67,
      "precision": 0.44642857142857145,
      "recall": 0.373134328358209,
      "f1": 0.4065040650406504
    },
    {
      "representation": "tfidf_char",
      "classifier": "svm",
      "label": "pos",
      "support": 115,
      "precision": 0.6319444444444444,
      "recall": 0.7913043478260869,
      "f1": 0.7027027027027027
    },
    {
      "representation": "tfidf_char",
      "classifier": "svm",
      "label": "neg",
      "support": 63,
      "precision": 0.5084745762711864,
      "recall": 0.47619047619047616,
      "f1": 0.4918032786885246
    },
    {
      "representation": "tfidf_char",
      "classifier": "svm",
      "label": "neu",
      "support": 67,
      "precision": 0.42857142857142855,
      "recall": 0.26865671641791045,
      "f1": 0.3302752293577982
    },
    {
      "representation": "xlmr",
      "classifier": "logreg",
      "label": "pos",
      "support": 115,
      "precision": 0.8024691358024691,
      "recall": 0.5652173913043478,
      "f1": 0.6632653061224489
    },
    {
      "representation": "xlmr",
      "classifier": "logreg",
      "label": "neg",
      "support": 63,
      "precision": 0.45454545454545453,
      "recall": 0.6349206349206349,
      "f1": 0.5298013245033113
    },
    {
      "representation": "xlmr",
      "classifier": "logreg",
      "label": "neu",
      "support": 67,
      "precision": 0.47368421052631576,
      "recall": 0.5373134328358209,
      "f1": 0.5034965034965035
    },
    {
      "representation": "xlmr",
      "classifier": "svm",
      "label": "pos",
      "support": 115,
      "precision": 0.5169082125603864,
      "recall": 0.9304347826086956,
      "f1": 0.6645962732919255
    },
    {
      "representation": "xlmr",
      "classifier": "svm",
      "label": "neg",
      "support": 63,
      "precision": 0.5909090909090909,
      "recall": 0.20634920634920634,
      "f1": 0.3058823529411765
    },
    {
      "representation": "xlmr",
      "classifier": "svm",
      "label": "neu",
      "support": 67,
      "precision": 0.625,
      "recall": 0.14925373134328357,
      "f1": 0.24096385542168675
    },
    {
      "representation": "fasttext",
      "classifier": "logreg",
      "label": "pos",
      "support": 115,
      "precision": 0.825,
      "recall": 0.5739130434782609,
      "f1": 0.676923076923077
    },
    {
      "representation": "fasttext",
      "classifier": "logreg",
      "label": "neg",
      "support": 63,
      "precision": 0.45977011494252873,
      "recall": 0.6349206349206349,
      "f1": 0.5333333333333333
    },
    {
      "representation": "fasttext",
      "classifier": "logreg",
      "label": "neu",
      "support": 67,
      "precision": 0.5,
      "recall": 0.582089552238806,
      "f1": 0.5379310344827586
    },
    {
      "representation": "fasttext",
      "classifier": "svm",
      "label": "pos",
      "support": 115,
      "precision": 0.74,
      "recall": 0.6434782608695652,
      "f1": 0.6883720930232559
    },
    {
      "representation": "fasttext",
      "classifier": "svm",
      "label": "neg",
      "support": 63,
      "precision": 0.5064935064935064,
      "recall": 0.6190476190476191,
      "f1": 0.5571428571428572
    },
    {
      "representation": "fasttext",
      "classifier": "svm",
      "label": "neu",
      "support": 67,
      "precision": 0.4852941176470588,
      "recall": 0.4925373134328358,
      "f1": 0.4888888888888889
    }
  ],
  "density": [
    {
      "group": "mono",
      "n": 79,
      "videos": 49,
      "pos": 38,
      "neg": 22,
      "neu": 19,
      "tfidf_word": 0.47831050228310507,
      "tfidf_char": 0.5486443381180223,
      "fasttext": 0.6256600381979553,
      "xlmr": 0.5721661221661222
    },
    {
      "group": "low",
      "n": 69,
      "videos": 47,
      "pos": 30,
      "neg": 21,
      "neu": 18,
      "tfidf_word": 0.37206155189348467,
      "tfidf_char": 0.4552380952380952,
      "fasttext": 0.5800706247411246,
      "xlmr": 0.46256879662476824
    },
    {
      "group": "med",
      "n": 48,
      "videos": 36,
      "pos": 25,
      "neg": 10,
      "neu": 13,
      "tfidf_word": 0.5648879142300195,
      "tfidf_char": 0.5625485625485626,
      "fasttext": 0.5506172839506173,
      "xlmr": 0.5580458967555741
    },
    {
      "group": "high",
      "n": 31,
      "videos": 22,
      "pos": 14,
      "neg": 9,
      "neu": 8,
      "tfidf_word": 0.47420634920634924,
      "tfidf_char": 0.5361111111111111,
      "fasttext": 0.565592903828198,
      "xlmr": 0.6547619047619048
    }
  ],
  "length": [
    {
      "group": "<=6 words",
      "n": 47,
      "videos": 35,
      "pos": 23,
      "neg": 7,
      "neu": 17,
      "tfidf_word": 0.5438552188552189,
      "tfidf_char": 0.6294117647058823,
      "fasttext": 0.6342470235847869,
      "xlmr": 0.4475675675675676
    },
    {
      "group": "7-15 words",
      "n": 106,
      "videos": 41,
      "pos": 44,
      "neg": 28,
      "neu": 34,
      "tfidf_word": 0.477632075980789,
      "tfidf_char": 0.4852412570829485,
      "fasttext": 0.5653439153439153,
      "xlmr": 0.5485664555431997
    },
    {
      "group": ">=16 words",
      "n": 92,
      "videos": 42,
      "pos": 48,
      "neg": 28,
      "neu": 16,
      "tfidf_word": 0.4512838845357372,
      "tfidf_char": 0.523430533261994,
      "fasttext": 0.5732373717179794,
      "xlmr": 0.4739872313302613
    }
  ],
  "best": {
    "representation": "fasttext",
    "classifier": "logreg",
    "n": 245,
    "accuracy": 0.5918367346938775,
    "macro_precision": 0.5949233716475096,
    "macro_recall": 0.5969744102125673,
    "macro_f1": 0.5827291482463897,
    "cv_macro_f1": 0.5623820316640797
  }
}
````

</details>

<a id="source-reports-tables-annotation-summary-json"></a>

<details>
<summary>reports/tables/annotation_summary.json</summary>

SHA-256: `c62cfb8faa3011673cae9bfeef51d9106b3367a9d92868bdf9c475c7e5343f69`

````json
{
  "version": "human_v2",
  "protocol": "human_v2",
  "total": 1000,
  "usable": 980,
  "skipped": 19,
  "scope_excluded": 1,
  "sentiments": {
    "neu": 251,
    "pos": 478,
    "neg": 252,
    "skip": 19
  },
  "train_n": 735,
  "test_n": 245,
  "train_videos": 147,
  "test_videos": 49,
  "manual_inputs": {
    "initial_100_sha256": "0ee2e3b4de19c6e5d8c95906076940da367e01d5d41bef6f2c2ae80e8cb0510d",
    "remaining_900_sha256": "57384b41f179d84bdc23cfcf5ca813b49fd9c7b0135238739e6a57ac1e11a6b1"
  },
  "teacher_n": 981,
  "teacher_matches": 629,
  "teacher_agreement": 0.6411824668705403,
  "teacher_kappa": 0.45680635890433796,
  "selection": "200 seeded grouped candidates; sentiment x density balance, no model scores",
  "inference_scope": "Retrospective exploratory comparison; labels by one human, model choices from earlier experiments",
  "files_sha256": {
    "annotations.csv": "c935c8fb0a21dca99d0d901777dbcb27d41ac3e72050d2c1997a9affb39cbcd6",
    "corpus.csv": "03a042676e03f58a1a03eeacba517bf5f8ba8742b4115f862095d56a3c18a61a",
    "density_word_counts.csv": "8633e79d856cac7f84a1fe57d6099366323a4189feff91d93ee3a046a605df91",
    "folds.json": "1af26d8a049cc55543f04aced3e420a74a8c88e1a5c4a9324c7492ad62d7390d",
    "holdout.csv": "74423e4d1cef85464f6ca1e2c187caada29cf2e1662a91d611115fcc49438955",
    "train.csv": "debdbfa237efa305b6853294863ab750b8edf198a359b1bc017e5f2df1cb9e89"
  },
  "label_sources": {
    "human": 1000
  },
  "roles": {
    "human_training": 735,
    "human_holdout": 245,
    "excluded": 20
  }
}
````

</details>

<a id="source-reports-tables-density-metrics-csv"></a>

<details>
<summary>reports/tables/density_metrics.csv</summary>

SHA-256: `1e020bf122af9e7423077fa86fcea7c405c74f698a0ea6d26185ed95882a64bb`

````csv
group,n,videos,pos,neg,neu,tfidf_word,tfidf_char,fasttext,xlmr
mono,79,49,38,22,19,0.47831050228310507,0.5486443381180223,0.6256600381979553,0.5721661221661222
low,69,47,30,21,18,0.37206155189348467,0.4552380952380952,0.5800706247411246,0.46256879662476824
med,48,36,25,10,13,0.5648879142300195,0.5625485625485626,0.5506172839506173,0.5580458967555741
high,31,22,14,9,8,0.47420634920634924,0.5361111111111111,0.565592903828198,0.6547619047619048
````

</details>

<a id="source-reports-tables-input-sha256-json"></a>

<details>
<summary>reports/tables/input_sha256.json</summary>

SHA-256: `6dd0878e4ae1b287a90b64359f12cb3c7f892892aca2ad2dfd16ab89c52ff6dc`

````json
{
  "data\\labeled\\human_v2\\annotations.csv": "c935c8fb0a21dca99d0d901777dbcb27d41ac3e72050d2c1997a9affb39cbcd6",
  "data\\labeled\\human_v2\\corpus.csv": "03a042676e03f58a1a03eeacba517bf5f8ba8742b4115f862095d56a3c18a61a",
  "data\\labeled\\human_v2\\train.csv": "debdbfa237efa305b6853294863ab750b8edf198a359b1bc017e5f2df1cb9e89",
  "data\\labeled\\human_v2\\holdout.csv": "74423e4d1cef85464f6ca1e2c187caada29cf2e1662a91d611115fcc49438955",
  "data\\labeled\\human_v2\\folds.json": "1af26d8a049cc55543f04aced3e420a74a8c88e1a5c4a9324c7492ad62d7390d",
  "data\\labeled\\human_v2\\density_word_counts.csv": "8633e79d856cac7f84a1fe57d6099366323a4189feff91d93ee3a046a605df91",
  "data\\labeled\\human_v2\\predictions.csv": "902537a639b83999cede242d0130a3c19ba0cd6d91ea67d8ceb89b756e097b01",
  "data\\labeled\\human_v2\\predictions_cv.csv": "97150aa9f7865e56a0a3e80664c09259de29f6a6ad96ad0421efe3d14b817240",
  "data\\labeled\\human_v2\\experiment.json": "46c6c857f88133c0733ba551aeeb84872444e83a900e22653d2b3ea6678132c0"
}
````

</details>

<a id="source-reports-tables-length-metrics-csv"></a>

<details>
<summary>reports/tables/length_metrics.csv</summary>

SHA-256: `2a2cbf9241c0d71fa13a80e352b5d354827df1aa8d6b14459f34b1a9af7ead73`

````csv
group,n,videos,pos,neg,neu,tfidf_word,tfidf_char,fasttext,xlmr
<=6 words,47,35,23,7,17,0.5438552188552189,0.6294117647058823,0.6342470235847869,0.4475675675675676
7-15 words,106,41,44,28,34,0.477632075980789,0.4852412570829485,0.5653439153439153,0.5485664555431997
>=16 words,92,42,48,28,16,0.4512838845357372,0.523430533261994,0.5732373717179794,0.4739872313302613
````

</details>

<a id="source-reports-tables-model-comparison-csv"></a>

<details>
<summary>reports/tables/model_comparison.csv</summary>

SHA-256: `e0c0e5c4e27f4c2c9952be90111f2def1a4705e26a047abe4016cdce2bd00a6f`

````csv
representation,classifier,n,accuracy,macro_precision,macro_recall,macro_f1,cv_macro_f1
tfidf_word,logreg,245,0.5142857142857142,0.4915384615384615,0.49147911237463476,0.4892865382587144,0.4788140405213576
tfidf_word,svm,245,0.5142857142857142,0.4789313399778516,0.4734217113191805,0.4746114787724823,0.4617902166125516
tfidf_char,logreg,245,0.563265306122449,0.5293795127876375,0.5308653420269254,0.5281462917761339,0.5532172907680164
tfidf_char,svm,245,0.5673469387755102,0.5229968164290199,0.5120505134781578,0.5082604035830085,0.5544537444572276
fasttext,logreg,245,0.5918367346938775,0.5949233716475096,0.5969744102125673,0.5827291482463897,0.5623820316640797
fasttext,svm,245,0.5959183673469388,0.5772625413801884,0.5850210644500066,0.5781346130183339,0.5733332446472522
xlmr,logreg,245,0.5755102040816327,0.5768996002914132,0.5791504863536011,0.5655210447074213,0.49729295840042237
xlmr,svm,245,0.5306122448979592,0.5776057678231591,0.42867924010039515,0.4038141605515963,0.3417677530393286
````

</details>

<a id="source-reports-tables-notebook-environment-csv"></a>

<details>
<summary>reports/tables/notebook_environment.csv</summary>

SHA-256: `21dfbfd0eb368b888aca6262abc316caaff74a825e3fa760e4b7697112793a93`

````csv
package,version
numpy,2.5.3
scikit-learn,1.9.1
scipy,1.18.1
matplotlib,3.11.2
nbformat,5.11.1
nbclient,0.11.0
ipykernel,7.4.0
````

</details>

<a id="source-reports-tables-paired-tests-csv"></a>

<details>
<summary>reports/tables/paired_tests.csv</summary>

SHA-256: `9bd8f0e542e21e756e414304f69896eb304c86600172c79dce0f9e956d8f6b7b`

````csv
first,second,delta,ci_low,ci_high,p_permutation,p_holm,n01,n10,p_mcnemar
tfidf_word+logreg,tfidf_char+logreg,-0.03885975351741955,-0.12094390995633711,0.050714092358917856,0.39306069393060694,1.0,43,31,0.20067820312938567
tfidf_word+logreg,fasttext+logreg,-0.09344260998767528,-0.16049217051779974,-0.02754898929831379,0.008999100089991,0.125987401259874,49,30,0.04216544399495113
tfidf_word+logreg,xlmr+logreg,-0.07623450644870688,-0.16589226320521028,0.015421703642594946,0.1146885311468853,1.0,52,37,0.137367971355652
tfidf_char+logreg,fasttext+logreg,-0.054582856470255736,-0.12168614951591426,0.011246646874623146,0.1302869713028697,1.0,39,32,0.47668779343427553
tfidf_char+logreg,xlmr+logreg,-0.037374752931287336,-0.1192436153816515,0.04032359377653533,0.37696230376962303,1.0,50,47,0.8392136618440832
fasttext+logreg,xlmr+logreg,0.0172081035389684,-0.07101851928761171,0.10108929991927157,0.6941305869413059,1.0,50,54,0.7687918101386723
tfidf_word+svm,tfidf_char+svm,-0.033648924810526226,-0.11930563473470601,0.05089608395192434,0.44075592440755923,1.0,38,25,0.12991792302255253
tfidf_word+svm,fasttext+svm,-0.10352313424585163,-0.18099604757935545,-0.02452314620823714,0.012898710128987101,0.16768323167683233,49,29,0.030786495821399938
tfidf_word+svm,xlmr+svm,0.07079731822088597,-0.042669180602154536,0.18267003533484089,0.24087591240875914,1.0,47,43,0.7520332015985951
tfidf_char+svm,fasttext+svm,-0.06987420943532541,-0.14368713235963662,0.004375617045402756,0.08969103089691031,0.9866013398660135,41,34,0.48868297090314317
tfidf_char+svm,xlmr+svm,0.1044462430314122,0.007289762800916726,0.1920178752325526,0.030296970302969704,0.3635636436356364,33,42,0.3556992390814873
fasttext+svm,xlmr+svm,0.1743204524667376,0.07338904573369694,0.27138401839833165,0.0012998700129987,0.0194980501949805,46,62,0.14857634761056235
tfidf_word+logreg,tfidf_word+svm,0.0146750594862321,-0.023971191878291637,0.05617830681529264,0.49895010498950104,1.0,16,16,1.0
tfidf_char+logreg,tfidf_char+svm,0.019885888193125423,-0.024610631396968324,0.06930636493137321,0.46055394460553944,1.0,12,11,1.0
fasttext+logreg,fasttext+svm,0.004594535228055752,-0.034094961618656855,0.04343736043628969,0.8166183381661833,1.0,12,11,1.0
xlmr+logreg,xlmr+svm,0.16170688415582496,0.08372380995143322,0.2393894518411693,0.0008999100089991,0.0143985601439856,43,54,0.309933534239007
````

</details>

<a id="source-reports-tables-per-class-metrics-csv"></a>

<details>
<summary>reports/tables/per_class_metrics.csv</summary>

SHA-256: `93fff84d4f60000843a181272c92db18d329672ef7f9837d82b5cba8e93f6b5f`

````csv
representation,classifier,label,support,precision,recall,f1
tfidf_word,logreg,pos,115,0.69,0.6,0.641860465116279
tfidf_word,logreg,neg,63,0.38461538461538464,0.3968253968253968,0.390625
tfidf_word,logreg,neu,67,0.4,0.47761194029850745,0.43537414965986393
tfidf_word,svm,pos,115,0.6046511627906976,0.6782608695652174,0.639344262295082
tfidf_word,svm,neg,63,0.48214285714285715,0.42857142857142855,0.453781512605042
tfidf_word,svm,neu,67,0.35,0.31343283582089554,0.33070866141732286
tfidf_char,logreg,pos,115,0.6896551724137931,0.6956521739130435,0.6926406926406926
tfidf_char,logreg,neg,63,0.4520547945205479,0.5238095238095238,0.4852941176470588
tfidf_char,logreg,neu,67,0.44642857142857145,0.373134328358209,0.4065040650406504
tfidf_char,svm,pos,115,0.6319444444444444,0.7913043478260869,0.7027027027027027
tfidf_char,svm,neg,63,0.5084745762711864,0.47619047619047616,0.4918032786885246
tfidf_char,svm,neu,67,0.42857142857142855,0.26865671641791045,0.3302752293577982
xlmr,logreg,pos,115,0.8024691358024691,0.5652173913043478,0.6632653061224489
xlmr,logreg,neg,63,0.45454545454545453,0.6349206349206349,0.5298013245033113
xlmr,logreg,neu,67,0.47368421052631576,0.5373134328358209,0.5034965034965035
xlmr,svm,pos,115,0.5169082125603864,0.9304347826086956,0.6645962732919255
xlmr,svm,neg,63,0.5909090909090909,0.20634920634920634,0.3058823529411765
xlmr,svm,neu,67,0.625,0.14925373134328357,0.24096385542168675
fasttext,logreg,pos,115,0.825,0.5739130434782609,0.676923076923077
fasttext,logreg,neg,63,0.45977011494252873,0.6349206349206349,0.5333333333333333
fasttext,logreg,neu,67,0.5,0.582089552238806,0.5379310344827586
fasttext,svm,pos,115,0.74,0.6434782608695652,0.6883720930232559
fasttext,svm,neg,63,0.5064935064935064,0.6190476190476191,0.5571428571428572
fasttext,svm,neu,67,0.4852941176470588,0.4925373134328358,0.4888888888888889
````

</details>

<a id="source-reports-tables-reviewed-errors-csv"></a>

<details>
<summary>reports/tables/reviewed_errors.csv</summary>

SHA-256: `59947a115b46e7ce79d63800a88ab5ad20706ba2fc185b881b994c553104ca5e`

````csv
case,comment_id,text,human,prediction,density,n_tokens,representation,classifier
2,Ugw0nXn4eR3d8IbF3D54AaABAg,Мне очень понравилось дизайнер Наталья ❤❤❤Иногда её так часто перебивают.,pos,neg,mono,10,fasttext,logreg
3,Ugw13X-QCSdS54TQ2iF4AaABAg,Назарбаев елге жаксылык коп жасады. Она жокка шыгармау керек,pos,neg,low,9,fasttext,logreg
4,Ugw1Au8Up1-f0wub-Jp4AaABAg,"3 номердеги Турганов таза агаш! Ордабасыдада косалкы курамда отырады, Шыкса сразу ошибка и гол жибереди! 1 труда Иртыш карсы канды ишкен, содан сон банкада отырады!",neg,neu,high,23,fasttext,logreg
5,Ugw1HxwkEW4zhk-t4Ix4AaABAg,"«Вот это уровень! Баян Алагузова и Турсенгали Алагузов — это уже не просто выпуск, это целая атмосфера ✨ Смотришь и понимаешь: настоящий уют — это не только интерьер, а люди, которые его создают ❤️ Хочется пересматривать и вдохновляться снова и снова!» Это не “По домам” — это по вдохновению прямо в сердце 🔥",pos,neg,low,47,fasttext,logreg
9,Ugw8EdYsl5owshkSJNN4AaABAg,Дом сделан из кирпича и бруса. А состоит из надежд и мечтаний.,neu,pos,mono,12,fasttext,logreg
10,Ugw8iEMdZPkkHoYppfN4AaABAg,Алем Элтон Джон сияқты киiнiп алыпты ғой 😂😂,pos,neu,med,7,fasttext,logreg
16,UgwDD2Jrisr5ZhA4K5l4AaABAg,"Қанат ты прав. Чебатков взял , и обесценил вас . Выставил нас , глупыми . Хотя сам не является этническим Казахом . Қанат сіздікі дұрыс, керек емес бұндай қалжын . 🇰🇿❤️🇰🇿❤️🇰🇿✊🏽",pos,neu,med,24,fasttext,logreg
18,UgwJjIucwKTai4nhqgx4AaABAg,"Именно осы подкастта реклама жоқ, тыңдауға кайф, ештеңе кедергі келтірмейді",pos,neg,low,10,fasttext,logreg
20,UgwL4L4h2Ta_9S2Fewh4AaABAg,"Сұхбат алушы таза қазақша сөйлесе дұрыс болар еді. Калька көп сөйлеу барысында. Кәсіби журналист болмасаңыз, әрине кешірімді",neu,neg,low,17,fasttext,logreg
22,UgwMVMhD4rsX9CrpGQ94AaABAg,"Расул очень начитанный, приятно слушать. Истории его жесть просто",pos,neg,mono,9,fasttext,logreg
24,UgwOu9f-0QpLCOuAtIZ4AaABAg,"Мен подологпын, биз туралы алы ешким азил шыгармаган😂",pos,neu,,8,fasttext,logreg
26,UgwQbD27av8h8cbA3F94AaABAg,"Халыкты алдаған шайтан дар,урылар Нурсултан аулети Сараның оли тири екенин жасырған халыктын каргысына ушырагадыктан",neg,neu,low,15,fasttext,logreg
27,UgwUbg6XiIfdrgmXv7x4AaABAg,Если че я Садр дегені әдемі жарасып тұр,pos,neg,med,8,fasttext,logreg
28,UgwV6JKRYCjXr1pDAZ54AaABAg,"Кажета пророссийская шаманка, ол казактарды жек кореды.",neg,neu,med,7,fasttext,logreg
30,UgwZrvsjn8G-M59u1w94AaABAg,Этих ребят не знаю... Не знаю казахский язык... Но все равно посмотрел... Маргулану спасибо!,neu,neg,mono,14,fasttext,logreg
34,UgwawqaSmtlB-nx3Zwl4AaABAg,Талгаттан сон ошире салдым) Базар жок кушти,neu,pos,mono,7,fasttext,logreg
35,Ugwb9BjCY_gphmR63gB4AaABAg,Я русский - но я считаю казахи победили! Казахи - братья!,pos,neg,mono,9,fasttext,logreg
39,UgwfyF0ydT-Wn8m6dOF4AaABAg,"Блииин, какой теплый выпуск! Нагимуша красавица, умница, такая мудрая🔥🔥🔥три раза поплакала, когда вы втроём рассказывали про болезни своих родных, про Бога и веру, про мечту. Оказывается, у меня нет мечты. Боюсь жить и боюсь умереть. Смерти боюсь потому что не живу жизнь так как хочу, дело только в рамках моей психики, не разрешаю себе жить потому что боюсь умереть. Парадокс. Вы побудили меня искать свою мечту, я и забыла что это такое мечтать, как в детстве. Мне всего/уже 39.",pos,neg,mono,80,fasttext,logreg
40,Ugwgm60aBKZrzRqb9IN4AaABAg,Күшті қызық шыққан. Екінші рет қайталап көріп жатрм,pos,neu,mono,8,fasttext,logreg
42,UgwjdrKIhNbcTOfNYf14AaABAg,"Кыздарики дома сидите а! Подкаст с Мужиками веди Бро!! А Каз кыздар подкаст а, ертен шиголдар и т.д... дно ,,, ляляля...",neu,neg,low,21,fasttext,logreg
44,Ugwl4g4f9Ow_LvsmjiB4AaABAg,"Ожидала большего, на зашёл мне выпуск, с Мирасом был интересный выпуск, Аскар Лерасын айтып бастағанда ұнамады, енді ғана қазақ тіліне келіп жатыр ма десем",neg,pos,med,24,fasttext,logreg
45,UgwlVx5y5AZFx2A8ExN4AaABAg,"Хочется чтобы больше таких людей показывали, грамотных, начитанных, у которых есть своя точка зрения, которые высказывают своё мнение, а не навязывают его. Мы сами делаем популярными всяких странных личностей, людям неинтересно слушать грамотных людей. Чем он смешнее и глупее, тем он популярнее, и это печально. Жігіттерге үлкен рахмет, поткаст қызықты болды, айтқандары өте орынды және артық ештеңе айтпады, сәттілік тілеймін.",pos,neg,med,60,fasttext,logreg
46,Ugwm3aDAKIrIjzAF-o94AaABAg,Кто поёт под кого танцуют ❤,pos,neu,mono,5,fasttext,logreg
47,UgwmzKN8QgGWhKk9pgV4AaABAg,"Мадлен, я не знаю, как тебе это объяснить, но после интервью осталось ощущение, будто познакомилась с тобой заново ❤️ Раньше видишь человека только через блог, красивые фотографии, видео, рекламу, а здесь вдруг раскрывается совсем другая сторона. И мне очень понравилось, что ты ничего из себя не строишь. Видно, что ты сама прошла свой путь, сама добивалась всего, ошибалась, училась и двигалась дальше. И самое главное — несмотря на всё, чего ты уже добилась, в тебе нет фальши и ощущения «я выше всех». Ты так просто и интересно рассказываешь, что тебя реально хочется слушать ещё и ещё. Честно, интервью закончилось, а я бы спокойно продолжила смотреть дальше 🥹❤️",pos,neg,mono,104,fasttext,logreg
48,Ugwol2j9wERPcJML3oN4AaABAg,Начало идет с алко-это база этого печального пути зависимых.,neg,neu,mono,10,fasttext,logreg
52,Ugwtt_Rzzts9BYgygXR4AaABAg,Дисциплина катысты= вход женил болуы кк+ сразу лаззат беру кажет,neu,neg,med,10,fasttext,logreg
55,Ugx08ZuNcHu6T3poZQx4AaABAg,Егер де біз өзіміздің жете алмайтын дүниеге біліп тұрып әрекет етсек миымыз керісінше жұмыс жасамай қалмайды ма?,neg,neu,mono,17,fasttext,logreg
57,Ugx1AYLPrqITWrwkesZ4AaABAg,"Натворят делов на своде, потом в тюрьме становятся верующими. Котакбаксы йобанные",neg,neu,mono,11,fasttext,logreg
62,Ugx78oNjJ_rOQkd_hw54AaABAg,Тауржан Айгулды эмиратка апарып журдигой сойтып курткангой,neg,pos,low,7,fasttext,logreg
64,Ugx8yy-Czy1aZ2sLCXd4AaABAg,"Будучи не казахоговорящей казашкой much love❤ недавно начала смотреть қызық live. В полном восторге захотелось узнать ведущих глубже. Замандас, Үлкен рахмет 🙏 Идея того, что нужно не оглядываться, стараться меньше резать с плеча, а давать шанс, быть любопытным и открытым просто греет сердце. В период какого то разделения народа на нағыз қазақ и манғұрт, верующий неверующий, просто бальзам ❤ Как терапия какая то 😂",pos,neg,low,61,fasttext,logreg
68,UgxCb_0AVpJcf-lr7ix4AaABAg,3 шы рет корып жатрм отып жатыр алы,pos,neu,low,7,fasttext,logreg
70,UgxIvi8Feo5ZGe3IwpR4AaABAg,"Теперь я поняла почему он эту дену не трогал, просто из-за ее родителей.",neu,neg,mono,14,fasttext,logreg
71,UgxIx7A9eh8MD4ZtdSZ4AaABAg,Мна.кысылерге.уй.беру.керек.берык.уали.осыны.колға.алу.керек.карапайм.калыкка.уй.беру.керек.❤😂❤.сəттылк.,pos,neg,low,18,fasttext,logreg
77,UgxMMGrNoeXq2HxoiYR4AaABAg,001KВН это номер Нурлана Коянбаева 🤣,neu,neg,,5,fasttext,logreg
80,UgxQtTrMmcP6NCV7gst4AaABAg,Умному человеку иман фарз. А человеку с иманом намаз фарз. Абай.,neu,neg,med,11,fasttext,logreg
84,UgxWB5yHkLfXpDBGEnN4AaABAg,"Я минималистка оказывается, мына үйді көріп көзім ауырып кетті",neu,neg,med,9,fasttext,logreg
86,UgxXSBnt9Fn9o1AEQAt4AaABAg,4 еуинде жаксы жегызып тастады акылмен особо Дарханды озы мойындамай отырса да,pos,neg,low,11,fasttext,logreg
90,Ugx_CznVZY2Jnm9BCmV4AaABAg,"Позовите пожалуйста Аскара еще раз , очень интересно и приятно его слушать 🙂",neu,neg,mono,11,fasttext,logreg
92,UgxbRfN1QkfgZ8Wpg9x4AaABAg,"Габа қандай трек айтшы, пох тыңлайм шщ😅",neu,neg,high,7,fasttext,logreg
97,UgxfFUVlq1-0FDM8LHJ4AaABAg,"Кто работает- это не активист. Это - образ жизни: мужика. Активист, это: кто работает на администрацию. Не в плане работать, а в плане стучать или надеть повязку и служить администрации- как цепнои пес.",neg,neu,mono,32,fasttext,logreg
98,Ugxg4F3kGVhyIb-OYxZ4AaABAg,Огонь😂😂😂 Неше күн кордим Семейден салем,pos,neu,med,6,fasttext,logreg
99,UgxgTsJXO_tXSV5sKwN4AaABAg,"Уатсон, ТА2000, Малик, Шигетсу. Дота2",neu,pos,,5,fasttext,logreg
100,UgxgvDWlkpxm19js6_Z4AaABAg,"Мәә мына кісіні көрмеппін, жақсы кісі сияқты ғой,дұрыс тема айтып отыр А еще с каждым подкастом мы уже традиционно слушаем хоть одну историю про сонный паралич,неотъемлимая часть выпусков получается😅",pos,neg,med,31,fasttext,logreg
101,UgxhNjbB69z-Y_coJIR4AaABAg,"Назарбаевтын нагыз озин суретеп кетти гой , уры назарбаев барин саты барин шет елге сатып кетти халыктын каргысын ата бабанын каргысын жибермесин жерин саткандарды елин кайыршы кылгандарды Аллах жазаларын берсин !!!",neg,neu,low,29,fasttext,logreg
104,UgxkXmuhswd2FKN2UZl4AaABAg,У вас дорогие маи братья казахстанцы корупцыя в Узбекистане также.да призидента дастучаца тежело да господа бога Иисуса Христа быстрее.,pos,neu,low,20,fasttext,logreg
105,UgxlVpeTFUOjiCwzOy14AaABAg,ZAQ шакырыныздаршы жарады ол,neu,pos,,4,fasttext,logreg
107,UgxnPZvGJF2xgEHPTzl4AaABAg,"Я как будто снова очутился в Казахстане 🇰🇿! Благодарю судьбу, что вырос среди казахского народа, в степях Ерейментау! Мудрость кочевников, обычаи, традиции! Как так? Быть русским, жить более 10 лет в России, но остаться патриотом Казахстана 🤜",pos,neu,low,34,fasttext,logreg
112,UgxwbNh-tpgWwUza8il4AaABAg,3 номерди англияга тастап кету керек еди.,neu,neg,low,6,fasttext,logreg
113,UgxweQVuQhnqU7cxccJ4AaABAg,Бұл қыздұрыс айтып отыр Назарбайлар биліктен кеткен жоқ! Билік зомбиге айналды??!,neu,neg,mono,11,fasttext,logreg
115,UgxxLFIUzK6Pw_50qIt4AaABAg,"Мааа страшно айтады екен Айжулдыз, мимикалары страшный екен, аж за экраном коркып отырмын",neu,pos,high,13,fasttext,logreg
122,Ugy5vFvZbfdR_eGsbSR4AaABAg,Соттолгон баарына угулат жашырсанда .ерге тийет деп угулат сот тимболе,neg,neu,high,10,fasttext,logreg
126,UgyBbxMhSJecucBN0Zp4AaABAg,Данияр нервм устайды сол ущрн кормим,neg,neu,med,6,fasttext,logreg
128,UgyDrxf-OyPydjKD1MJ4AaABAg,"Оте керемет жан екен.Акылы коркине Сай. Зарина туралы олай айтпаныздаршы грех на душу не надо.Ол кыз ози биледи,ози жауап бередиго если ондай жагдай болса.",pos,neg,med,27,fasttext,logreg
131,UgyF6mimVlHgkYGuiJV4AaABAg,Жазира ханым Марат аганын айелы ма,neu,pos,low,6,fasttext,logreg
134,UgyIluDPo50hUtK_R194AaABAg,"""Сен ана психөлогты завязывай уже, елки-палки!"" 🤣🤣",pos,neu,high,7,fasttext,logreg
135,UgyKItEngwiKKfDQ4T54AaABAg,Сұрақ ? Слова пацанада неге қазақтың аттарын қойған хотя орыстар түсірген ???,neu,neg,med,10,fasttext,logreg
136,UgyLnD8xt0oJsZHblAd4AaABAg,Әлібек осы видео арқылы .көрген адамның бәрін орысша жазыуға акелді. Биз тилді көтерейік. Қазақстанда,pos,neg,mono,14,fasttext,logreg
139,UgyOhBPi0T8tHEXG_bZ4AaABAg,"Сіңіліме қарап пышақ лақтырыпты байы, жұмысқа шығам десе 😭",neg,neu,mono,8,fasttext,logreg
144,UgyRpK-GROs9xiKCJ9l4AaABAg,"Мяяя не айтады мвна подкастта деп коям ,оказывается кызык екенгой но кішкене коркынышты,но не буду боятся.Аллах ұлық",neu,neg,high,19,fasttext,logreg
151,UgyYiaNyNWeK2-a8rkN4AaABAg,"Лав стори Каны и Айдины = кино: он простой парень со здравыми мыслями на жизнь и будущее, готовый развиваться в современном обществе, но при этом не забывая свои корни и происхождение, начинает карьеру с нуля и знакомится с девушкой из другого (высшего - Меладзе) общества. Она: живет заграницей, работает и видит свое будущее в крупной фирме с успешной карьерой (дети после 35!!) и т.п. От одиночества одним вечером даёт себе ""слабину"" и пишет незнакомому парню, просто наобум. И тут парень, нагыз батыр сиякты, оз колына алып шешим кабылдайды. Обещает и приезжает за ней. Завоевывает сердце девушки, знакомит с обычаями, традициями и устоями казахского народа (от которых она незаметно для себя отдалялась), тем самым переворачивая ее мир и планы на жизнь. В это время она понимает, что он тот самый принц, который настоящий, а не с обложки. Ради него жертвует всем и готова идти вперед с ним бок о бок. Но это не есть шаг назад, так как он становится успешным (вдохновленный своей половинкой, за кадром она много ему советует и подсказывает), а она же рожает сына. Парень непромах (помним, что он здравый!) и готов меняться, развиваться. к примеру, он обращается к психологу, что раньше для него было дикостью, открывает многое из западного мира. Герой фильма - парень, но серый кардинал - она (голова-шея).",neu,neg,low,210,fasttext,logreg
152,UgyZ3oqOgyA8Xufx-2l4AaABAg,28:10 Кананы корсетып жатырма созын болед дегенге😂,pos,neu,,6,fasttext,logreg
154,UgyZuly7JbUEqytpSRd4AaABAg,"Оте дурыс айтады, когам тозган❤",pos,neg,,5,fasttext,logreg
156,Ugy_pYCIR0bGtYJtA2N4AaABAg,марганцовка деген кличка барго ема ахахахах,pos,neu,med,6,fasttext,logreg
157,Ugya-yWHLNDGXIoK5O14AaABAg,Айшолпан үшін тик токка шыққан сайын қайта қайта көрем,pos,neu,mono,9,fasttext,logreg
159,UgyaYHlN0-7tLJ12CJB4AaABAg,"түк мағынасы жоқ бағдарлама болды, бірақ әбден күлдім, осы қалпыда жалғастыра беріңдер (негативсіз) p.s Данчо красавчик",neg,pos,mono,17,fasttext,logreg
161,Ugycd0L43JAIlaEnpMp4AaABAg,Кинога антиреклама болып не истеп отсындар,neu,neg,low,6,fasttext,logreg
164,Ugyd2kunVbecNd9N89J4AaABAg,Абай похож на Гарри Поттер!😂,neu,pos,,5,fasttext,logreg
166,Ugyeu-ww0LkGQvAn_uZ4AaABAg,Мадам инста дива дейды ма 😂,pos,neu,med,5,fasttext,logreg
168,Ugym2vYx2VPRUfVEY594AaABAg,"Как ласкают уши слова человека, который пришел осознанно к своему миропониманию, предназначению и подкрепляет сказанное - строками и Корана. Ощущение полного душевного баланса.Спасибо тебе мудрый казах, достойный сын своего народа. Ведущему спасибо за то, что организовал эту встречу. Спасибо Вам парни👍",pos,neg,low,41,fasttext,logreg
171,UgynsOu_zxt9mPqTsK14AaABAg,2 ки Онбаган какпас отырган уакытта Казак елинде жаксылык кутпендер 😮.,neg,neu,low,9,fasttext,logreg
175,Ugys5H3OiibRVex6AWN4AaABAg,Бәрі түсінікті бірақ Тұрар неге Назарбаев тұралы ондай ой айтты интесно.Я люблю и понимаю у него быль ошибки но никто күшті частной адам бола алмайды иногда нужно и приходится быть дұрыс емес нәрсе жасауға бұлда менің ойым,neg,neu,high,38,fasttext,logreg
176,UgysF3ZQaPb-gADjJMx4AaABAg,Нурмахан саган ешкым айтпайма коя салшы деп. Честно брат коя салш,neg,neu,high,11,fasttext,logreg
177,UgysH5hI3doOpasTiql4AaABAg,Мая ханым бір дұрыс падкаст түсіршеңізші.нені насихаттап отырсыңдар.,neg,pos,low,9,fasttext,logreg
178,UgysJPHjDdTbB1P0MvN4AaABAg,Жаксы кирисип сауда жасаса кутылар бари болады омирде барлыгы болады,pos,neu,med,10,fasttext,logreg
179,UgytTqWCbBG04RAPoyV4AaABAg,Не истейик жинаб берейикпа баланг хайфажоргой😂,pos,neg,,6,fasttext,logreg
183,UgyuliiyYFQ2lh2nZDZ4AaABAg,Ведущий может услышать 🙄 жагаласым әәә деп күліп,pos,neg,high,7,fasttext,logreg
186,Ugyw_YS26JfmJS-75L54AaABAg,"Сэй мо красавица, өнеріне сахналық стиліне,сөз саптауына мүлдем наразылығым жоқ! Қазақстанды ғана танытып қана қоймай өзі жеке тұлға ретінде бүткіл әлемнің есінде қалатындай дәрежеге жетсін! Бірақ,бірақ Асха концертіме шығып бере қойшы(БЕСПЛАТНО)дегенге отказ бергені үшін қаңқу әңгіме айтып кеткені адами жағынан қәте кетті(өз ойым)хотя сол ситуацияға дейін Сэй мо білді ол екеуі якобы жүрді….Бірақ кім біледі олар қай кезде жүрді,мүмкін Асха әйелінен бөлек кеткенде жүрді. Әйелі екеуі өте жиі бөлек кетіп,бірақ ажыраспайды. Концертіне шығып бере алмағанына тым қызу қандылықпен ашуға салынып,ел алдында бүткіл карьерасын құртып жібергісі келді. Женский солидарность көріп тұрғаным жоқ мүлдем,ол бұл ситуацияға дейін білді Асханың секретін!Егер женский солдарность ретінде айтса неге өз концертіне шақырмақшы болды!!!Оның өнерін өзі жағынан продвигать етуді тоқтатар еді шынымен елдің көзін ашқысы келсе…Асха отказ берді, бұл ашуланып,әрі қарай достаспауды шешіп айта салды. Әлде бұл ЖЕКЕ КОНЦЕРТ АЛДЫНДАҒЫ ӨЗІНЕ ЖАСАҒАН ХАЙП ПА ???",neu,neg,low,152,fasttext,logreg
187,Ugyw_sp5FF9mbjgZxh94AaABAg,Жакшы тартылган сериял. Уктабай кордум 🎉🎉🎉,pos,neu,,5,fasttext,logreg
192,Ugz2STF6C_bQRDWD4-d4AaABAg,"Ой, меня тоже не забирали из садика и тоже воспитатель к себе забрала😂😂😂 А ещё как-то потеряли пока домой на санках везли😂😂😂",pos,neu,low,23,fasttext,logreg
193,Ugz2zXc1H9GB_uLbxsp4AaABAg,Еркектин бари ужастиктен коркады и еще машинада жалгыз келе жатып артына карауга коркады😂😂😂,pos,neu,med,13,fasttext,logreg
194,Ugz4_ht6acnLh-BvP2l4AaABAg,Дәстүр әнгиме емес. Тренинг от коуча болды гой😂,pos,neg,high,8,fasttext,logreg
195,Ugz5BB6RZ1KqRenffQF4AaABAg,"25 жас аралыгында, откат кету омирдин калаудун маңызы кетип жатканда не истеу керек",neu,neg,med,12,fasttext,logreg
196,UgzAHXkzNaLqkvtMoBh4AaABAg,ЕМИН МАЛАДЕЧ. НЕМАЛИКИ ГОРОД..АГЫЛЫ АДАМЛАР ЙАРАДЫРЛАР. .СИБРИЗ БАКЫНЫН КРАСИВА ШАХРИ ОЛАР. ПАКА ЯНЕ ВИДИЛ КАГДА ДЕНГИ БУДЕТ ПАЙДУ ТУДА.❤😂😂😂,pos,neu,med,20,fasttext,logreg
198,UgzCW95wUU2GuatKJqd4AaABAg,Шетелге кошип кету керек Бул кызга Казахстан,neu,neg,high,7,fasttext,logreg
200,UgzEHAH68fjew0caQAZ4AaABAg,"Дудь: Алдик, что такое ""ойбой""? Алдияр: Ну это ""одағай сөздер"" Дудь: 🗿",neu,neg,med,11,fasttext,logreg
204,UgzFgkDZVmh3G3VSuYZ4AaABAg,Орыс ғой сөйлеуді қатырады😅 я про дизайнера😅,pos,neg,high,7,fasttext,logreg
206,UgzGdwOSY9m2_8h68vl4AaABAg,"Кто виноват этот козел Назарбаев виноват, незнаю как дальше наши внуки будут жить.А как было при Кунаеве к",neg,neu,mono,19,fasttext,logreg
212,UgzO10QkM_CuUag_VU54AaABAg,"Видно из речи молодых наркош, да и они сами говорят, что в принципе из обеспеченных или по крайней мере не бедствующих семей... Это все от упадка духовности, моральности и нравственности в нашем обществе. На уровне семьи эти вещи не культивируются ща ненадобностью. Только одна мерила успеха- материальное.",neg,neu,mono,47,fasttext,logreg
216,UgzTpWQGyPEMYsdCZJN4AaABAg,"ОТЕ АКЫЛДЫ КЫЗ ЕКЕН!😢❤ ДУРЫС АЙТАДЫ! ДУШПАННЫН БАСЫНА БЕРМЕСЫН, БУЛ ЖАГДАЙДЫ.😢",pos,neg,low,11,fasttext,logreg
218,UgzVMp1zpfIKpZU062h4AaABAg,"Больше всего мне понравилось когда вы рассказала, что прежде чем строить побеспокоились об озеленени. Но мне кажется, что пальмы это банально. Пол жизни живу под пальмами и они уже остое... ли. Хоть и они с финиками и разных видов. Понятно что не нужен особый уход. Но и тени нет. Почему не посадить чинар, ливанский кедр, и пр. Как я понял из проекта он вырос в проектище. Может стоит разбить его на районы по составу туристы, жители, гости купившие и гости из города. Может стоит открыть школы, в том числе музыкальные, художественные, спортивные секции. Чтоб продлить срок туризма открыть водный комплекс . Всех благ ❤.",pos,neg,low,102,fasttext,logreg
221,UgzXzxMjf8Fg8Zl-czR4AaABAg,дархан редко но метко жегызып отырдыго 😂,pos,neg,high,6,fasttext,logreg
222,UgzZh0kWE6gl7jZknP14AaABAg,"3 номер нестеп жур, бірінші гол жаксы автогол рикошетпен катты кінәсі жоқ, бірақ екінші гол анаған неше минут ойланып тебуге уақыт беред? Барда тез жауып тастайтын жерғо ударды, төртінші голда сол өзімен өзі қолын артқа қойып, допқа қарап тұр артында кім бар кім жоқ қарау жоқ немесе де допқа до конца баспен қағуға үлесі жоқ. Общем қуатын игрокко таза",neg,neu,low,58,fasttext,logreg
226,Ugz_yXJCM3d9TxAcVwF4AaABAg,"Нагимуша, попробуйте послушать группу NeonWinchester. Тоже наши ребята с Казахстана. Песни и смыслы очень интересные у них.",neu,pos,mono,17,fasttext,logreg
230,Ugzd9xwdBAeekl89A294AaABAg,"Дом Динары лучше, светлее, уютнее, красивее и не такой огромный и не такой производственный как завод как у Баян!",neg,pos,low,19,fasttext,logreg
231,UgzdAjTd7tf5Ls0IQ0J4AaABAg,"Эмин безусловно, молодец, деятельный разумный человек, при сильном отце не потерялся и не ушел куда не следует, дай Бог, чтобы достойно дожил до седых лет. Всегда стоит держать в уме, что ты всего лишь человек и обстоятельства которые есть, они от Бога, не гордись и не возвышайся и будешь жить. Для Бога не важно построил ты целый город или хижину, важно какая у тебя душа )",pos,neg,mono,65,fasttext,logreg
233,Ugzk_97wPAz28xKeWed4AaABAg,"Давайте честно: Турсен в куртке из кожаных мячей и обуви с пальцами это самый смелый и уверенный в себе мужчина страны. Чтобы ТАК выглядеть и ТАК любить свою женщину, нужен железный стержень💪🏻. Пока другие строят заборы, эта ультра-пара строит свою Вселенную, где всё крутится вокруг Баян и их дочек. Алиса и Алмуша растут в эпицентре этой любви. Лайк, если считаете, что такая гармония в семье это и есть истинный успех, а не просто бренды и метры!🙏🏻🙏🏻",pos,neu,low,77,fasttext,logreg
237,Ugznak_im2lYFGNa_Gx4AaABAg,"""- Откуда у тебя русский язык? - Не поверишь, это то немцы!"" И на этом моменте я сложился пополам😂😂😂",pos,neu,mono,17,fasttext,logreg
239,UgzoSWMd3AFCAyYcwD94AaABAg,Осы составтағы Актерлармен тағы киносы болса екен тосамыз👍🏻👍🏻👍🏻,pos,neu,mono,8,fasttext,logreg
241,UgzrIx_ajrdGy_MF-994AaABAg,Біз нәғып өстіп отырып әңгіме отырып айта алмаймыз?! Сликом тұнықпызба білмим әңгіме бастасаң невтему бітіп қаладығой😂😂😂,pos,neg,low,16,fasttext,logreg
242,UgzrzBTPbSi4ZcCzf154AaABAg,"ХАЛҚЫН СҮЙГЕН ЕСІЛ ЕР... немесе тағы да батыр Бауыржанның жан сыры туралы …. – Қолыммен нұсқай көрсеттім. – Мынаны арқа дейміз, оның төменгі жағын не дейміз? Балалар ұялып, төмен қарады. Айқайлай сөйледім. – Неге сұрағыма жауап бермейсіңдер?! Орта бойлы, толықтау келгені «жамбас», бәкене бойлысы «құйымшақ» дейміз, – деді. – Көтті көт деп айта алмайтын қандай ақынсыңдар? Мәдениеті аз десеңдер де бойларыңда бар нәрсе ғой. Демек, бар нәрсе – шындық. Шындықты жасырып қалай ақын боласыңдар? Үлкен өмірге жаңа араласып жүр екенсіңдер, айтарым, ақын әрқашан адал, батыл болуы керек. Келешекте сол биіктен табылуларыңа тілектеспін. Уақыттарыңды алғаныма ғафу өтінем. Сау болыңдар, қарақтарым. – Сау болыңыз.",neg,pos,mono,94,fasttext,logreg
````

</details>

<a id="source-reports-video-sprint1-script-md"></a>

<details>
<summary>reports/video/sprint1_script.md</summary>

SHA-256: `f21bcf14caab6572aa6dce3bc80e9fc42ecf6babbbd5cf834c2b1337535d0e52`

````markdown
# Sprint 1 Video Report — Full Script & Shot List

Everything needed to record the video, in one file. Follow it top to bottom.

| | |
|---|---|
| **Format** | Phone camera on yourself; screen footage cut in over your voice during Part 3 |
| **Language** | English (Russian/Kazakh = −1 point) |
| **Quality** | 720p minimum |
| **Duration** | 2:00–4:00 (violation = −1 point). Narration is **~360 words ≈ 2:32** |
| **Content rule** | Must show work fragments, not just a talking head (−2 points) |
| **Deadline** | Sunday 23:59. Late within 24h = −2.5 points |

---

# 1. Before you record

- [ ] **Increase VS Code font size** — `Ctrl` `+` four or five times. Small text is
      unreadable after YouTube compression at 720p. This is the most common mistake.
- [ ] **Increase terminal font size** the same way, and run `cls` before the live shot.
- [ ] Open the 4 paper links (section 4) in browser tabs.
- [ ] Open `reports/slides.html` in Chrome, press **F11**, navigate with arrow keys.
- [ ] Have the **photo of your signed semester plan** ready.
- [ ] Close every personal tab, messenger and notification.
- [ ] **`.env` must never appear on screen** — it holds your API key.

---

# 2. The script

Narration is what you say. **Shots** are what the viewer sees while you say it.

## PART 1 — Intro · 0:00–0:25

**Shot:** you, talking to camera. No overlay.

> Hi, I'm Yeskendir. This is my Sprint 1 report for the SDU AI Lab Beta Career program.
>
> My project is about code-switching — mixing two languages in one sentence. Kazakhstani
> people do this constantly online: a comment starts in Russian, finishes in Kazakh. I'm
> building a labeled dataset of such comments and testing how different text
> representations handle them.

## PART 2 — The plan · 0:25–0:42

**Shot A:** photo of your **signed semester plan**, zoomed on the Week 1–2 row. Hold it
on screen for the whole block.

> Sprint 1 was literature review and research framing. Four tasks: review code-switching
> NLP research, review Kazakh resources and find the gap, define the research question
> and hypotheses, and select sources and design the annotation guideline.

---

## PART 3 — What I did · 0:42–2:08

### 3.1 Literature · 0:42–1:05

| Shot | Duration | What's on screen |
|---|---|---|
| **B** | 6 s | **Slide 1** — the field and the benchmarks (top row) |
| **C** | 5 s | **SemEval-2020 Task 9** paper — title + abstract, scroll slowly |
| **E** | 6 s | **Slide 1**, bottom row — the three representation cards |
| **D** | 6 s | **Winata et al. 2021** paper — title + abstract |

> Order is B → C → E → D, following the narration: the field, then the shared task,
> then the three representations, then the Winata paper last.

> The field is concentrated on Hindi–English and Spanish–English. They have benchmarks
> like GLUECoS and LinCE, and a shared task — SemEval 2020 Task 9 — on sentiment of
> code-mixed text. That gave me my task definition.
>
> For representations I studied three: TF-IDF, fastText, and multilingual transformers
> like XLM-R. One paper mattered most: Winata and colleagues found multilingual models
> are not always effective on code-switching.

### 3.2 Kazakh resources and the gap · 1:05–1:32

| Shot | Duration | What's on screen |
|---|---|---|
| **F** | 7 s | **Slide 2** — "the gap moved", three recent works |
| **G** | 6 s | **Yeshpanov 2026**, 100k Kazakhstani reviews — title + abstract |
| **H** | 5 s | **Savelyev 2026**, *Loanword or Switch?* — title + abstract |
| **I** | 6 s | **Slide 2**, the green "what is still open" card |

> Then I reviewed Kazakh resources, and this changed my project. I expected an empty
> field, but recent work exists — including a hundred-thousand review Kazakhstani corpus
> that already compares TF-IDF with multilingual transformers.
>
> So I narrowed my claim. All those comparisons are aggregate. None of them ask whether
> the transformer advantage survives as the text becomes more heavily mixed. That
> question is my contribution.

### 3.3 Research framing · 1:32–1:50

| Shot | Duration | What's on screen |
|---|---|---|
| **J** | 10 s | **Slide 3** — research question and H1 / H2 / H3 |
| **K** | 8 s | **Slide 4** — task, evaluation, measured sources |

> My hypotheses: transformers win overall, but their advantage shrinks as code-switching
> density rises, and fastText degrades less than TF-IDF on heavily mixed text.
>
> The task is three-class sentiment. For evaluation: stratified five-fold
> cross-validation, macro F1, and McNemar's test for significance.

### 3.4 Code, data and results · 1:50–2:08

| Shot | Duration | What's on screen |
|---|---|---|
| **L** | 6 s | **Code:** `src/preprocess/cs_screen.py` **lines 36–113**. Start at `KK_LETTERS = set("әғқңөұүһі")` and the word lists, scroll slowly to `classify()` and `bucket()` |
| **M** | 8 s | **Live terminal** — the command below. Let the percentages appear, then **hold on the `sample mixed comments` block** |
| **N** | 4 s | `annotation/guideline.md` — scroll from "Axis 1 — Sentiment" to "Axis 2 — Code-switch density" |

**The command to run live** (run `cls` first):

```
python -m src.preprocess.cs_screen --infile data/raw/adult_v2.jsonl --show 8
```

Shot M is the most convincing few seconds in the whole video — real percentages and real
mixed Kazakh–Russian comments appear on screen. Do not rush past it.

> Finally I built the collection pipeline and chose sources by measuring them. I pulled
> almost eight thousand comments and wrote a screening script.
>
> It changed my source list. The most popular videos in Kazakhstan are children's gaming
> channels, with almost no code-switching. Long-form interviews gave two and a half times
> more mixing. I also wrote the annotation guideline, with two axes: sentiment and
> code-switching density.

---

## PART 4 — Conclusion · 2:08–2:30

**Shot:** you, no overlay.
**Shot O (optional):** end on the GitHub repository page.

> So Sprint 1 is done: literature reviewed, the gap corrected, hypotheses defined,
> sources measured, pipeline working. The most useful lesson: checking related work
> properly made my question sharper, not weaker.
>
> Next sprint I collect and annotate the corpus. Thanks for watching.

---

# 3. What counts as "results" in Sprint 1

**You have no model results yet** — models start in Sprint 3. Do not imply otherwise;
it is easy to notice and hard to defend. What you do have:

| Result | Number | Shown in |
|---|---|---|
| Comments collected | **7,832** (6,000 + 1,832) | Slide 4, shot M |
| Code-switching in KZ popular chart | **~3%** → rejected | Slide 4, shot M |
| Code-switching in long-form interviews | **~8%** → selected | Slide 4, shot M |
| Sources screened and ranked | 14 channels | `data/sources.csv` |
| Pilot batch ready for annotation | **100 comments**, two passes | `data/interim/pilot_100_pass1.csv` |

Both percentages are **lower bounds** — the screen only recognizes words in its closed
word lists. If asked, say that; do not present them as exact.

---

# 4. Links to open and screenshot

All four verified. Screenshot the **title + abstract** of each.

| # | Paper | Why it's in the video | Link |
|---|---|---|---|
| 1 | **SemEval-2020 Task 9** (SentiMix) | Where the 3-class sentiment task comes from | <https://arxiv.org/abs/2008.04277> |
| 2 | **Winata et al. 2021**, *Are Multilingual Models Effective in Code-Switching?* | Supports H2 | <https://arxiv.org/abs/2103.13309> |
| 3 | **Yeshpanov 2026**, *100,000+ Movie Reviews from Kazakhstan* | The closest related work — the one that changed your framing | <https://arxiv.org/abs/2605.08600> |
| 4 | **Savelyev 2026**, *Loanword or Switch?* | Kazakh–Russian; supports your annotation guideline | <https://arxiv.org/abs/2608.00581> |

**Spare links, also verified:**

- Sitaram et al. 2019, survey — <https://arxiv.org/abs/1904.00784>
- Doğruöz et al., survey — <https://arxiv.org/abs/2301.01967>
- Borisov et al. 2025, code-switched kk–ru MT — <https://arxiv.org/abs/2503.20007>
- KazSAnDRA — <https://arxiv.org/abs/2403.19335>

**Your repository:**
<https://github.com/kaldybekoff/kk-ru-code-switching-classification->

GLUECoS, LinCE, fastText and XLM-R are **not** verified — say their names out loud if you
want, but do not screenshot a page you have not opened.

---

# 5. Slides

Open **`reports/slides.html`** in Chrome → **F11** → arrow keys. Four slides:

1. Code-switching NLP — the field, the benchmarks, the three representations
2. Kazakh–Russian — the gap moved, and what is still open
3. Research question and hypotheses H1 / H2 / H3
4. Task, evaluation, and the measured 3% vs 8% source comparison

Screen-record it, or take four screenshots and cut them in as stills.

---

# 6. Spare shots, if you run short on screen time

| Shot | Path | Why it works |
|---|---|---|
| Anonymization | `src/preprocess/make_pilot.py` lines **41–44** | Four lines stripping URLs and usernames — data ethics, instantly clear |
| Agreement scoring | `src/eval/kappa.py`, the `kappa()` function | Shows you planned annotation reliability, not just collection |
| Source table | `data/sources.csv` | `measured_mixed_pct` and `verified` columns — sources chosen by measurement, gaming channels marked REJECTED |
| The pilot sheet | `data/interim/pilot_100_pass1.csv` in Excel | Real comments with empty label columns — makes next sprint concrete |

Prefer `annotation/guideline.md` over a third code file. It shows research work, not just
programming.

---

# 7. Editing in CapCut

## 7.1 Project setup

New project → top right **Export settings** or the project settings: **1920×1080**,
**30 fps**. Set this first; changing it later re-renders everything.

## 7.2 Track layout

Four tracks, bottom to top:

```
track 4   screen recordings, slides, plan photo     ← the overlays
track 3   Blur effect                               ← blurs everything BELOW it only
track 2   (empty, or text captions if you add any)
track 1   phone video of you + your voice           ← the spine of the whole video
```

**The blur effect must sit below the overlay track.** If it ends up on top, it blurs the
screen recording too and everything becomes unreadable. This is the single mistake that
ruins this edit.

## 7.3 Assembly order

1. **Lay the spine.** Put all phone clips on track 1 in order: Part 1 → Part 2 → Part 3 →
   Part 4. This is your audio for the entire video — never mute or cut it except to
   remove mistakes.
2. **Clean it up.** Play through, and for every stumble or long pause: playhead at the
   cut point → **Ctrl+B** → select the bad piece → **Delete** → close the gap.
   Do this completely before adding any overlays, otherwise every later cut shifts
   everything out of sync.
3. **Add the overlays** on track 4, using the cue table in 7.4.
4. **Add the blur** on track 3, stretched over each overlay region.
5. **Style everything** with the preset in 7.5.
6. **Watch it once end to end** before exporting.

## 7.4 Where each shot starts — use the words, not the timecodes

The timecodes in section 2 are the plan. Your real recording will drift from them, so
**place each overlay by the phrase you are saying**, not by the clock.

| Shot | Drop it in when you say… |
|---|---|
| **A** plan photo | "Sprint 1 was literature review and research framing…" |
| **B** Slide 1 top | "The field is concentrated on Hindi–English…" |
| **C** SemEval paper | "…and a shared task — SemEval 2020 Task 9…" |
| **E** Slide 1 bottom | "For representations I studied three…" |
| **D** Winata paper | "One paper mattered most: Winata and colleagues…" |
| **F** Slide 2 | "Then I reviewed Kazakh resources, and this changed my project…" |
| **G** Yeshpanov paper | "…a hundred-thousand review Kazakhstani corpus…" |
| **H** Savelyev paper | "So I narrowed my claim…" |
| **I** Slide 2 green card | "None of them ask whether the transformer advantage survives…" |
| **J** Slide 3 | "My hypotheses: transformers win overall…" |
| **K** Slide 4 | "The task is three-class sentiment. For evaluation…" |
| **L** code | "…and wrote a screening script." |
| **M** terminal | "It changed my source list. The most popular videos in Kazakhstan…" |
| **N** guideline | "I also wrote the annotation guideline, with two axes…" |
| **O** GitHub *(optional)* | "Next sprint I collect and annotate the corpus." |

**Parts 1 and 4 stay clean — you on camera, no overlay.** The video should open and close
on your face. That is what makes it read as a report rather than a screencast.

Total overlay time: about **98 seconds** across a ~2:35 video. Roughly 60% screen, 40%
you. That ratio is right — it satisfies the "show your work" rule without turning into a
faceless screen recording.

## 7.5 One consistent look for every overlay

Apply the same four settings to **all** overlays so the video looks designed rather than
assembled. Do it once, then copy the clip's attributes to the rest.

| Setting | Where | Value |
|---|---|---|
| Size | **Video → Basic → Scale** | **85%** — leaves a blurred border of you around it |
| Rounded corners | **Mask → Rectangle → Corner radius** | small, just enough to soften |
| Appear | **Animation → In → Fade In** | 0.3 s |
| Disappear | **Animation → Out → Fade Out** | 0.3 s |

Blur strength on track 3: **40–60%**. Stronger looks muddy, weaker doesn't read as
deliberate.

**Mute every overlay clip** — select it → **Audio → Volume** to 0. Your phone audio on
track 1 is the only sound in the video.

## 7.6 The one shot to treat differently

**Shot M, the live terminal.** Scale it to **100%, not 85%** — this is the only shot where
small text matters, and the extra 15% is the difference between readable and not. It is
also the most convincing moment in the video, so give it the full 8 seconds and let the
`sample mixed comments` block sit on screen.

## 7.7 Export

Top right **Export** → **Resolution 1080P** → **Frame rate 30fps** → Export.
Do not tick "Upload to TikTok".

If the file comes out over ~200 MB it is still fine — YouTube re-encodes anyway.

---

# 8. Before submitting

- [ ] Duration between **2:00 and 4:00**
- [ ] Exported at **1280×720** or higher
- [ ] All four Week 1–2 plan items are visible or mentioned (Parts 2, 3.1, 3.2, 3.3, 3.4)
- [ ] No `.env`, no API key, nothing personal anywhere in frame
- [ ] Uploaded to YouTube with visibility **Public** — not Unlisted
- [ ] Title: `SPRINT 1 REPORT | SDU BETA CAREER | Kazakh-Russian Code-Switching`
- [ ] Link submitted to Moodle before **Sunday 23:59**
````

</details>

<a id="source-reports-video-sprint1-youtube-md"></a>

<details>
<summary>reports/video/sprint1_youtube.md</summary>

SHA-256: `f2af9ead5e056a9ac9b5601bcbb9355f6ba5fa0374f5d8e6a5337fa705c0b45c`

````markdown
# YouTube Upload — title, description, chapters

---

## 1. Channel setup

You do not need to configure the channel itself — what matters is the **video's**
visibility. Three things to get right:

1. **Channel must exist.** Go to <https://studio.youtube.com>. If it asks you to create
   a channel, create one under your own name. Nothing else needs configuring.
2. **Visibility: Public.** Not Unlisted. The rubric says "publicly available to
   everyone", and an Unlisted video technically is not.
3. **"Made for kids": No.** YouTube asks this on every upload and it is mandatory.
   Answer **"No, it's not made for kids"**. Marking it as made-for-kids disables
   comments and limits how the video can be shared — it would work against you.

Leave age restriction off. No phone verification is needed: that only applies to videos
longer than 15 minutes.

---

## 2. Title

```
Sprint 1 Report | SDU Beta Career | Kazakh-Russian Code-Switching NLP
```

---

## 3. Description — paste as is, then fix the timestamps

```
Sprint 1 report for the SDU AI Lab Beta Career program (Weeks 1-2).

Project: text classification for Kazakh-Russian code-switched YouTube comments, and a
comparison of TF-IDF, fastText and multilingual transformer representations across
levels of code-switching density.

Kazakhstani users routinely mix Kazakh and Russian inside a single sentence. Both
languages share the Cyrillic alphabet, so unlike the well-studied Hindi-English and
Spanish-English pairs, the script itself gives no signal about where the switch happens.

This sprint covered literature review and research framing: reviewing code-switching NLP
research and text representations, reviewing Kazakh and Turkic NLP resources, defining
the research question and hypotheses, and selecting data sources and designing the
annotation guideline.

Chapters:
00:00 Introduction
00:25 Sprint 1 plan
00:42 Literature review
01:05 Kazakh resources and the research gap
01:32 Research question and hypotheses
01:50 Code, data and results
02:08 Conclusion

Code and documentation:
https://github.com/kaldybekoff/kk-ru-code-switching-classification-

Papers referenced:
SemEval-2020 Task 9 (SentiMix) - https://arxiv.org/abs/2008.04277
Winata et al. 2021, Are Multilingual Models Effective in Code-Switching? - https://arxiv.org/abs/2103.13309
Yeshpanov 2026, 100,000+ Movie Reviews from Kazakhstan - https://arxiv.org/abs/2605.08600
Savelyev 2026, Loanword or Switch? - https://arxiv.org/abs/2608.00581

#sdubetacareer #NLP #CodeSwitching #Kazakh #MachineLearning
```

---

## 4. Chapters — the rules that make them appear

The red progress bar splits into segments only if **all** of these hold. Break one and
nothing shows up, with no error message:

| Rule | Detail |
|---|---|
| First timestamp is `00:00` | Mandatory. Without it, chapters do not render at all. |
| At least 3 chapters | You have 7. |
| Each chapter at least 10 seconds | Your shortest is 17 s. |
| Ascending order | Never out of sequence. |
| Format `MM:SS Title` | Timestamp first, then a space, then the name. |

### Fix the timestamps to match your real video

The numbers above come from the planned timing. **Your exported video will differ.**
If a timestamp does not match, the chapter lands in the wrong place and looks broken.

After exporting, open the file, note where each section actually starts, and correct the
list. The quickest way: upload the video first, play it in YouTube Studio, write down the
seven real times, then edit the description.

If the whole thing is 10 seconds shorter than planned, every chapter after the first
shifts — do not just adjust the first one.

---

## 5. Upload checklist

- [ ] Visibility **Public**
- [ ] "Made for kids" → **No**
- [ ] Title pasted
- [ ] Description pasted, **timestamps corrected to the real video**
- [ ] Chapters visible on the red bar after publishing — check by playing the video
- [ ] GitHub link works when clicked
- [ ] Link submitted to Moodle before **Sunday 23:59**
````

</details>

<a id="source-reports-video-sprint2-edit-guide-md"></a>

<details>
<summary>reports/video/sprint2_edit_guide.md</summary>

SHA-256: `1dfe6134d3c472f4d5c434b813aaedfd49ff49721819b192fac5a56a7b35f662`

````markdown
# Sprint 2 — Editing guide (CapCut)

You have the talking head. This is what to capture for the screen, then how to assemble it.

CapCut menu labels move around between versions. Where the exact wording differs, the
function is described so you can find it.

---

# 1. Screen footage you still need

Record all of this in one sitting, at **1920×1080**, before opening CapCut.

## Before you hit record

- VS Code font: `Ctrl` `+` four or five times. Terminal font the same.
- VS Code: `Ctrl` `B` hides the sidebar, `Ctrl` `J` hides the panel. More code, less chrome.
- Close every personal tab and notification.
- **`.env` must never be visible.** Close that tab now.
- Run `cls` before each terminal take.

## Capture list

Record each as its own clip. Name them as listed so they sort in order.

| File name | What to record | Length |
|---|---|---|
| `s01_videos_csv.mp4` | `data/videos.csv` open, scroll slowly top to bottom | 15 s |
| `s02_cs_screen.mp4` | Terminal: `python -m src.preprocess.cs_screen --by-video` | 12 s |
| `s03_build_corpus.mp4` | Terminal: `python -m src.preprocess.build_corpus`. It takes **27 seconds** — record the whole thing, you will speed the wait up in CapCut | 35 s |
| `s04_anonymize.mp4` | `src/preprocess/textnorm.py` at line 58, the `anonymize` function | 10 s |
| `s05_promo.mp4` | `src/preprocess/textnorm.py` at line 28, comment above `PROMO_RE` | 10 s |
| `s06_langfilter_run.mp4` | Terminal: `python -m src.preprocess.langfilter --infile data/interim/corpus_otherlang.jsonl --show 6` | 20 s |
| `s07_langfilter_code.mp4` | `src/preprocess/langfilter.py` at line 20, the Kyrgyz paragraph | 12 s |
| `s08_guideline.mp4` | `annotation/guideline.md` at line 65, the density table | 12 s |
| `s09_density_run.mp4` | Terminal: `python -m src.preprocess.density`. Runs instantly, so hold on the output for a few seconds after it prints | 12 s |
| `s10_manifest.mp4` | `data/interim/batches/sampling_manifest.md` at line 13 | 12 s |

Record a few seconds more than you need at both ends of every clip. Trimming is easy,
inventing footage is not.

## Two commands that need the exact form above

**`langfilter` must be pointed at `corpus_otherlang.jsonl`.** Running plain `--scan` reads
the cleaned corpus, where the foreign-language comments have already been removed, so it
prints zeros and no examples. Pointed at the held-aside file it reports 866 comments,
100% detection, and prints real Kyrgyz, Ukrainian and Uzbek examples — which is the shot
you actually want on screen.

**`build_corpus` takes 27 seconds.** On camera that is too long to sit through. Record it
in full, then in CapCut cut out the middle of the wait or speed that stretch to 4x. Keep
the moment the results print at normal speed.

## Slides

Open `reports/sprint2_slides.html` in Chrome, `F11`, and screenshot each of the nine
slides with `Win` `Shift` `S`. Save as `slide1.png` … `slide9.png`.

Screenshots beat a screen recording here: no cursor, no scroll wobble, and you can hold
each one exactly as long as the narration needs.

---

# 2. Project setup

New project → **16:9**, **1080p**, **30fps**.

Three tracks, bottom to top:

1. **Track 1** — your talking head and the audio. Everything is timed to this.
2. **Track 2** — slides and screen recordings, sitting on top.
3. **Track 3** — text overlays.

---

# 3. Assembly order

Do it in this order. Skipping to the fun part and cutting B-roll first will cost you.

## Step 1 — lay the voice down

Drop the full talking-head recording on track 1. Cut out the fluffed takes and the gaps
between sentences. You want one clean continuous voice track with natural pauses.

Do not touch visuals yet. **Get the audio to 3:40–3:55 and lock it.**

## Step 2 — mark the parts

Play through once. Every time a new narration part starts, hit `M` to drop a marker. You
should end up with eight markers matching parts 1–8 in `sprint2_narration.md`.

These are your cut points for everything that follows.

## Step 3 — cover with visuals

Now fill track 2. Full mapping in section 4 below.

Your face stays visible for parts 1, the first line of part 5, and part 8. Everything else
is covered.

## Step 4 — text overlays

Only the numbers that matter. Section 5.

## Step 5 — audio

Section 6.

---

# 4. What covers what

Timings are approximate. Follow the words, not the clock.

| Narration line | On track 2 |
|---|---|
| "Hi, I'm Yeskendir…" | nothing — your face |
| "Sprint 2 was building the dataset. Four jobs on the plan…" | `slide1.png` |
| "First I needed sources…" | `slide2.png` |
| "Then I went through the list myself…" | `s01_videos_csv.mp4` |
| "That gave me a hundred and eighty five videos…" | `s01_videos_csv.mp4` continues |
| "I also measured how much code switching…" | `s02_cs_screen.mp4` |
| "Then cleaning. Forty two thousand five hundred…" | `slide3.png` |
| "Almost eight thousand got dropped…" | `s03_build_corpus.mp4` |
| "Author names get dropped the moment the file loads…" | `s04_anonymize.mp4` |
| "The spam filter I built from this corpus…" | `slide4.png` |
| "I checked the word for subscribe…" | `slide4.png` holds |
| "A keyword filter would have deleted real positive comments…" | `s05_promo.mp4` |
| "While I was annotating the first batch…" | **nothing — your face** |
| "Ten percent of those comments weren't Kazakh…" | `slide5.png` |
| "My density metric only knows Kazakh and Russian…" | `slide5.png` holds |
| "In the most heavily mixed group…" | `slide5.png` holds |
| "Kyrgyz shares three letters with Kazakh…" | `s06_langfilter_run.mp4` |
| "Recall a hundred percent, precision ninety four…" | `s07_langfilter_code.mp4` |
| "The guideline labels every comment twice…" | `s08_guideline.mp4` |
| "That second label gets calculated, not eyeballed…" | `slide6.png` |
| "Fifty nine percent of this corpus just drops…" | `slide6.png` holds |
| "Checking that with the guideline turned up three…" | `s09_density_run.mp4` |
| "Sampling is weighted on purpose…" | `slide7.png` |
| "Out of a thousand comments I'd get maybe eight…" | `slide7.png` holds |
| "So I record the weight on every row…" | `s10_manifest.mp4` |
| "Annotation follows the guideline…" | `slide8.png` |
| "Low confidence rows go into a review queue…" | `slide8.png` holds |
| "That's Sprint 2…" | `slide9.png`, then cut to your face for "Thanks for watching" |

**Nothing on screen longer than about eight seconds.** If a slide has to hold longer,
add a slow zoom instead of leaving it static.

---

# 5. Transitions

**Use almost none.** Hard cuts read as confident. Transitions on every cut read as a
student who just found the transitions tab.

Allowed:

- **Hard cut** — everywhere by default. No effect at all.
- **Dissolve, 0.3 s** — only where the topic changes: into part 3 (cleaning), into part 5
  (the finding), into part 8 (closing). Three in the whole video.

Never use: Glitch, Zoom, Spin, Flash, anything with a sound effect.

To add one in CapCut: click the small square between two clips on the same track, pick
**Dissolve**, set duration to 0.3 s.

## Making static shots move

Code screenshots go dead if they just sit there. Pick one per shot:

- **Slow zoom** — select the clip, set Scale to 100% at the start and 108% at the end, with
  a keyframe at each end. Barely noticeable, keeps the frame alive.
- **Speed up dead time** — for `s03_build_corpus.mp4`, select the waiting stretch and set
  4x. Drop back to 1x the moment output starts appearing.
- **Scroll** — already in the recording if you scrolled while capturing.

Do not zoom on the slides. They are designed to be read flat.

---

# 6. Text overlays

Only for numbers the viewer should retain. **Six in total, no more.**

| When | Text | Position |
|---|---|---|
| "a hundred and eighty five videos" | `185 videos` | bottom left |
| "forty five thousand eight hundred" | `45,832 new comments` | bottom left |
| "Forty two thousand five hundred" | `42,497 clean` | bottom left |
| "Ten percent of those comments weren't Kazakh" | `10% not Kazakh` | bottom left |
| "nine percent of the comments weren't Kazakh" | `8.8% of the mixed bucket` | bottom left |
| "Recall a hundred percent, precision ninety four" | `recall 100% · precision 94%` | bottom left |

Style: white, bold, medium size, a soft dark shadow so it survives any background. Same
position every time. On screen for about two seconds, hard in and hard out, no animation.

Do not use CapCut auto-captions. Full subtitles on a four minute report fight with the
code on screen.

---

# 7. Audio

- **Normalize the voice.** Select the audio, turn Normalize on. Aim for peaks around −6 dB.
- **No background music.** It competes with speech and adds nothing to a technical report.
  If you insist, keep it under −30 dB and cut it entirely under part 5.
- **Mute the screen recordings.** Keyboard clicks are distracting. Select each clip on
  track 2 and set its volume to zero.
- **Reduce noise** if your room hisses: select the audio, enable noise reduction, listen
  back. It sometimes makes the voice sound thin, so compare before keeping it.

---

# 8. Export

| Setting | Value |
|---|---|
| Resolution | 1080p |
| Frame rate | 30fps |
| Bitrate | High (or 12–16 Mbps) |
| Format | MP4 |
| Codec | H.264 |

File name: `sprint2_report_kaldybek.mp4`

---

# 9. Before you upload

- [ ] Total length is between 2:00 and 4:00
- [ ] **`.env` is nowhere in the video.** Scrub the whole timeline and check
- [ ] Every piece of code on screen is readable at 720p — play it back at 720p, not full size
- [ ] No messenger notification appears in any screen recording
- [ ] Audio does not clip; the voice is even from start to finish
- [ ] Your face is on screen at the start and at the end
- [ ] Nothing about later sprints crept in

---

# 10. If it comes out over four minutes

Cut in this order. Each is self contained.

1. "I also measured how much code switching each source really has" plus `s02_cs_screen.mp4` — 10 s
2. "Fifty nine percent of this corpus just drops the Kazakh letters" — 8 s
3. "Author names get dropped the moment the file loads" plus `s04_anonymize.mp4` — 9 s

That is 27 seconds without touching the finding in part 5, which is the part worth keeping.
````

</details>

<a id="source-reports-video-sprint2-narration-md"></a>

<details>
<summary>reports/video/sprint2_narration.md</summary>

SHA-256: `99b5e7f6957df77ef3b1a3208d2e9fb3874b3fafb9cde8224e77e67838e27b56`

````markdown
# Sprint 2 - Narration only

Read this straight through into the camera. Screen footage gets cut in afterwards.

**Pause for about a second at every blank line.** That gives you clean cut points when you
edit, and it stops the whole thing sounding rushed.

Numbers are written the way you say them, not the way you'd type them.

About 500 words. Roughly three and a half minutes at a normal pace.

---

## 1

Hi, I'm Yeskendir. This is my Sprint 2 report for the Academic Beta Career program.

Sprint 2 was building the dataset. Four jobs on the plan. Collect and clean the corpus.
Strip out anything irrelevant, duplicated or spam. Anonymize it. And annotate it,
reviewing the cases that aren't clear cut.

---

## 2

First I needed sources. I wrote a script that searches Kazakhstani channels for long
videos and sorts them by how many comments they actually have.

Then I went through the list myself and added thirteen videos by hand.

That gave me a hundred and eighty five videos, and forty five thousand eight hundred new
comments. With Sprint 1, about fifty three thousand.

I also measured how much code switching each source really has. So I'm picking sources on
evidence, not on a guess.

---

## 3

Then cleaning. Forty two thousand five hundred comments made it through.

Almost eight thousand got dropped as irrelevant, duplicated or spam. Comments too short to
mean anything. Emoji only ones. Timestamps. Exact duplicates. Duplicates with the words
shuffled around. And copypasta posted under three or more different videos.

Author names get dropped the moment the file loads. Links and mentions get replaced.
Nothing after that carries anything identifying.

---

## 4

The spam filter I built from this corpus, not from a template.

I checked the word for "subscribe", expecting spam. Thirty six hits, and almost every one
was somebody saying they'd subscribed because they liked the show.

A keyword filter would have deleted real positive comments. So now something only counts
as spam if it has a link and a promo word together.

---

## 5

While I was annotating the first batch, I found something I wasn't looking for.

Ten percent of those comments weren't Kazakh. They were Kyrgyz, Uzbek and Ukrainian.

My density metric only knows Kazakh and Russian. So it scored the Kyrgyz with both, and
about seventy percent of it came out looking code switched.

In the most heavily mixed group, nine percent of the comments weren't Kazakh at all.

Kyrgyz shares three letters with Kazakh and has none of the other four. I built a filter
on that, then tested it on comments I'd already labelled myself.

Recall a hundred percent, precision ninety four. The contamination is gone.

---

## 6

The guideline labels every comment twice. Once for sentiment, once for how heavily the two
languages are mixed.

That second label gets calculated, not eyeballed. Same comment, same group, every time.

Fifty nine percent of this corpus just drops the Kazakh letters, so I index words by their
stripped form too.

Checking that with the guideline turned up three arithmetic mistakes in the guideline's
own examples. I fixed them.

---

## 7

Sampling is weighted on purpose. Sample evenly and eighty eight percent of what comes back
is one language.

Out of a thousand comments I'd get maybe eight heavily mixed ones. Nowhere near enough.

So I record the weight on every row, and keep a separate even sample, so I can still say
how common this really is.

Annotation follows the guideline, and every label carries a confidence flag. Low
confidence rows go into a review queue, plus a random twelve percent of the confident
ones.

---

## 8

That's Sprint 2. Corpus collected, cleaned, anonymized, and annotation running with a
trail I can go back and check.

Thanks for watching.

---

# Reading notes

**Slow down on part 5.** It's the most interesting thing in the sprint and the easiest to
rush. Take a proper breath before "Ten percent of those comments weren't Kazakh."

**Three places where a stumble is likely.** Practise each once:

- "forty five thousand eight hundred"
- "Recall a hundred percent, precision ninety four"
- "eighty eight percent"

**Say the numbers, don't read them.** "Forty two thousand five hundred", not "42,497".
Rounding out loud is fine and sounds more natural.

**If you fluff a line**, pause two seconds and start that sentence again from the
beginning. The silence makes it trivial to cut.

**Record part 8 twice**, once looking at the camera and once looking slightly off. Gives
you a choice when you edit.

**If you come in over four minutes**, cut the last paragraph of part 2 and the third
paragraph of part 6. Both are self contained and nothing later depends on them.

**Shot list is in** `reports/sprint2_video_script.md` - which part maps to which
screenshot or screen recording. You only need it when editing, not while you speak.
````

</details>

<a id="source-reports-video-sprint2-script-md"></a>

<details>
<summary>reports/video/sprint2_script.md</summary>

SHA-256: `c7b7447c076eb06cc4eaf8b1b8ef5b0fad6996187f2788f7d23e84ad39b52f01`

````markdown
# Sprint 2 Video Report — Script & Shot List

Scope is **Weeks 3–4 only**: collecting, cleaning, removing irrelevant/duplicated/spam
content, anonymizing, and annotating with review of ambiguous cases. Nothing about later
sprints.

| | |
|---|---|
| **Format** | Phone camera on yourself; screen footage cut in over your voice |
| **Language** | English (Russian/Kazakh = −1 point) |
| **Quality** | 720p minimum |
| **Duration** | 2:00–4:00. Narration is **~500 words ≈ 3:35** |
| **Content rule** | Must show work fragments, not just a talking head (−2 points) |
| **Deadline** | Sunday 23:59. Late within 24h = −2.5 points |

---

# 1. Before you record

- [ ] **Increase VS Code font size** — `Ctrl` `+` four or five times. Small text is
      unreadable after YouTube compression at 720p. Most common mistake.
- [ ] **Increase terminal font size** the same way. Run `cls` before every live shot.
- [ ] Open `reports/sprint2_slides.html` in Chrome, **F11**, arrow keys to navigate.
- [ ] Photo of your **signed semester plan**, Week 3–4 row, ready to show.
- [ ] Close every personal tab, messenger and notification.
- [ ] **`.env` must never appear on screen** — it holds your API key. Close that tab.
- [ ] Pre-run the four commands in section 3 so nothing errors live on camera.

**Open these VS Code tabs in advance**, in this order, so you can switch instantly.
Line numbers are where to scroll — press `Ctrl` `G` and type the number.

| # | File | Scroll to | Used in |
|---|---|---|---|
| 1 | `data/videos.csv` | top (186 rows) | Part 2 |
| 2 | `src/preprocess/textnorm.py` | **line 58** — `anonymize()` | Part 3 |
| 3 | `src/preprocess/textnorm.py` | **line 28** — the `подпис` comment above `PROMO_RE` | Part 4 |
| 4 | `src/preprocess/langfilter.py` | **line 20** — "Kyrgyz. Shares ө ү ң…" | Part 5 |
| 5 | `annotation/guideline.md` | **line 65** — Axis 2, density scale | Part 6 |
| 6 | `data/interim/batches/sampling_manifest.md` | **line 13** — inclusion probabilities | Part 7 |

Tabs 2 and 3 are the same file at two places — open it twice (`Ctrl` `\` splits the
editor) or just scroll between takes.

**Slides:** `reports/sprint2_slides.html` — open in Chrome, `F11`, arrow keys.
Slide numbers in the script match the order they appear in.

**Never on screen:** `.env` — it holds your API key.

---

# 2. The script

**Left column = what you say. Right column = what is on screen while you say it.**
One row ≈ one sentence. Switch the shot at the start of each row.

---

## PART 1 — Intro · 0:00–0:20

| You say | On screen |
|---|---|
| "Hi, I'm Yeskendir. This is my Sprint 2 report for the Academic Beta Career program." | **You, to camera.** No overlay. |
| "Sprint 2 was dataset preparation and annotation." | **Slide 1** of `reports/sprint2_slides.html` — the four task cards |
| "Four tasks: collect and clean the corpus, remove irrelevant, duplicated and spam content, anonymize it, and annotate it with review of the ambiguous cases." | **Photo of your signed semester plan** (on your phone / in an image viewer), zoomed on the Week 3–4 row. Hold it. |

---

## PART 2 — Collection · 0:20–0:58

| You say | On screen |
|---|---|
| "I started by finding sources. A discovery script searched eleven Kazakhstani channels for long-form videos and ranked them by how many comments they actually have." | **Slide 2** of `reports/sprint2_slides.html` — 185 videos |
| "I checked the list by hand and added thirteen videos myself." | **VS Code → `data/videos.csv`** (tab 1). Scroll slowly so titles and comment counts are readable. |
| "From a hundred and eighty-five videos I pulled forty-five thousand eight hundred new comments. With Sprint 1 that is fifty-three thousand in total." | Keep scrolling **`data/videos.csv`**, then cut back to **Slide 2** |
| "I also re-measured how much code-switching each source actually contains, so the selection is based on measurement, not assumption." | **Terminal:** run `python -m src.preprocess.cs_screen --by-video` and let the per-video table scroll |

---

## PART 3 — Cleaning · 0:58–1:40

| You say | On screen |
|---|---|
| "Then cleaning. Forty-two thousand five hundred comments survived." | **Slide 3** — the 53,664 → 42,497 funnel |
| "Nearly eight thousand were removed as irrelevant, duplicated or spam." | Stay on **Slide 3**, the removal table is visible |
| "Comments too short to carry meaning, emoji-only, timestamp pointers, exact duplicates, word-reordered duplicates, and copypasta posted under three or more different videos." | **Terminal:** run `python -m src.preprocess.build_corpus`. Let the dropped-reason table print live. **Do not cut the pause while it computes.** |
| "Anonymization drops author names when the file is loaded, and replaces links and mentions with placeholders. Nothing downstream carries identifying information." | **VS Code → `src/preprocess/textnorm.py` line 58** (tab 2) — the `anonymize()` function |

---

## PART 4 — The spam filter · 1:40–2:05

| You say | On screen |
|---|---|
| "The spam filter is built from this data, not from a template." | **Slide 4** — the `подпис` finding |
| "I profiled the word meaning 'subscribe', expecting spam. Thirty-six matches — and almost all of them were genuine praise." | Stay on **Slide 4** so both example comments are readable |
| "A keyword filter would have deleted real positive examples. So a comment counts as spam only when a link and a promotional keyword appear together." | **VS Code → `src/preprocess/textnorm.py` line 28** (tab 3) — the comment above `PROMO_RE` explaining why `подпис` is not on the list |

---

## PART 5 — What annotation surfaced · 2:05–2:47

The strongest part of the sprint. Slow down here.

| You say | On screen |
|---|---|
| "Annotating the first batch surfaced something I did not expect." | **You, to camera**, briefly — it lands better on your face |
| "Ten percent of the comments were not Kazakh at all. Kyrgyz, Uzbek, Ukrainian." | **Slide 5** — contamination |
| "My density metric only knows Kazakh and Russian, so it scored Kyrgyz with both models and filed seventy percent of it as code-switched." | Stay on **Slide 5**, left card |
| "In the most heavily mixed bucket, nine percent of the comments were not Kazakh." | Stay on **Slide 5**, right card with the 0.3% / 8.8% table |
| "Kyrgyz shares three letters with Kazakh but has none of the other four. I built a filter on that, and checked it on the comments I had already labelled." | **Terminal:** run `python -m src.preprocess.langfilter --infile data/interim/corpus_otherlang.jsonl --show 6` — prints 866 caught, 100%, with real Kyrgyz / Ukrainian / Uzbek examples |
| "Recall a hundred percent, precision ninety-four. Contamination is now zero." | **VS Code → `src/preprocess/langfilter.py` line 20** (tab 4) — "Kyrgyz. Shares ө ү ң with Kazakh but has none of ә ғ қ һ" |

---

## PART 6 — The density scale · 2:47–3:15

| You say | On screen |
|---|---|
| "The guideline labels every comment on two axes: sentiment, and how heavily the two languages are mixed." | **VS Code → `annotation/guideline.md` line 65** (tab 5) — Axis 2, the density scale table |
| "Mixing density is computed by a deterministic procedure rather than judged by eye, so the same comment always gets the same bucket." | **Slide 6** — density is computed, not judged |
| "Borrowings shared by both languages count as the base language, not as a switch. Fifty-nine percent of this corpus drops the Kazakh-specific letters, so words are also indexed by their stripped form." | Stay on **Slide 6**, the four method cards |
| "Checking the procedure with the guideline found three arithmetic errors in the guideline's own worked examples, which I corrected." | **Terminal:** run `python -m src.preprocess.density` — the five worked examples print with their buckets |

---

## PART 7 — Sampling and annotation · 3:15–3:50

| You say | On screen |
|---|---|
| "Sampling is stratified. A uniform sample of these comments is eighty-eight percent monolingual." | **Slide 7** — stratified sampling |
| "Out of a thousand comments it would give about eight heavily mixed examples — far too few to study." | Stay on **Slide 7** |
| "So the sample is enriched, and the enrichment is recorded: every row carries the probability it was included with, and a separate uniform sample gives the true frequency." | **VS Code → `data/interim/batches/sampling_manifest.md` line 13** (tab 6) — the inclusion-probability table |
| "Annotation follows the guideline, and every label carries a confidence flag." | **Slide 8** — annotation and audit |
| "Every low-confidence row, plus a random twelve percent of the confident ones, goes into a queue for review of the ambiguous cases." | Stay on **Slide 8**, the "why the random 12%" card |

---

## PART 8 — Close · 3:50–3:58

| You say | On screen |
|---|---|
| "That is Sprint 2: the corpus collected, cleaned, anonymized, and annotation running with an audit trail. Thank you." | **You, to camera** |

---

# 3. Commands to pre-run before recording

Run each once so it is warm and cannot fail on camera:

```bash
python -m src.preprocess.cs_screen --by-video
python -m src.preprocess.build_corpus
python -m src.preprocess.langfilter --infile data/interim/corpus_otherlang.jsonl --show 6
python -m src.preprocess.density
```

`build_corpus` takes about 27 seconds; `density` is instant. Record the long one in full
and speed the wait up when you edit.

---

# 4. Numbers you may be asked about

| Claim | Number |
|---|---|
| Videos | 185 (172 by script + 13 by hand) |
| New comments this sprint | 45,832 |
| Total raw | 53,664 |
| Clean pool | 42,497 |
| Removed as irrelevant / duplicated / spam | 7,846 |
| Removed as another language | 866 |
| Language filter recall / precision | 100% / 94% |
| Contamination in the most-mixed bucket, before → after | 8.8% → 0.00% |
| Comments in the annotation sample | 1,000 + 150 |
| Videos represented in the sample | 196 |
| Share of corpus written without Kazakh-specific letters | 59% |

---

# 5. If you overrun 4:00

Cut in this order — each cut is self-contained:

1. Last row of PART 2 (`cs_screen --by-video`) — 10 seconds
2. Last row of PART 3 (anonymization sentence) — the slide already states it
3. First row of PART 6 (the guideline two-axes sentence)

Do **not** cut PART 5. The contamination finding is what shows the work was done
carefully, and it is the thing a reviewer remembers.
````

</details>

<a id="source-reports-video-sprint2-youtube-md"></a>

<details>
<summary>reports/video/sprint2_youtube.md</summary>

SHA-256: `2f56caf93a3e1ac0198db71b159ade91644278eb51ca5915c68fb99f2d77ecac`

````markdown
# Sprint 2 — YouTube upload

---

## 0. Do this before you upload

**Push the Sprint 2 code first.** The description links to the repository, and right now
that repository contains only Sprint 1. Every file shown in the video — `build_corpus.py`,
`langfilter.py`, `density.py`, `make_batches.py` — is sitting uncommitted on your machine.

A reviewer who follows the link will not find the code they just watched you run. See
section 6.

---

## 1. Title

```
Sprint 2 Report | Dataset Preparation and Annotation | Kazakh-Russian Code-Switching NLP
```

92 characters, inside YouTube's 100-character limit. The part that shows in search results
is roughly the first 60, so "Sprint 2 Report | Dataset Preparation" carries the meaning on
its own.

---

## 2. Description — paste as is, then fix the timestamps

```
Sprint 2 report for the Academic Beta Career program (Weeks 3-4).

Project: text classification for Kazakh-Russian code-switched YouTube comments, and a
comparison of TF-IDF, fastText and multilingual transformer representations across
levels of code-switching density.

Kazakhstani users routinely mix Kazakh and Russian inside a single sentence. Both
languages share the Cyrillic alphabet, so unlike the well-studied Hindi-English and
Spanish-English pairs, the script itself gives no signal about where the switch happens.

This sprint covered dataset preparation and annotation: collecting the raw comment
corpus from the selected sources, removing irrelevant, duplicated and spam content,
anonymizing personal information, and annotating the sample with review of the
ambiguous cases.

185 videos, 53,664 raw comments, 42,497 after cleaning. The spam rules were derived by
profiling this corpus rather than from a generic template. Annotation surfaced that 10%
of the first batch was not Kazakh at all but Kyrgyz, Uzbek or Ukrainian, which a
language filter now removes.

Chapters:
00:00 Introduction
00:20 Collecting the corpus
00:58 Cleaning and anonymization
01:40 Building the spam filter from the data
02:05 What annotation surfaced
02:47 Measuring code-switching density
03:15 Sampling, annotation and audit

Code and documentation:
https://github.com/kaldybekoff/kk-ru-code-switching-classification-

#betacareer #NLP #CodeSwitching #Kazakh #MachineLearning #DataAnnotation
```

If the program requires a specific hashtag for submissions, add it to that last line.

---

## 3. Fix the timestamps to match your real video

The numbers above come from the planned timing. **Your exported video will differ.** A
timestamp that does not match puts the chapter in the wrong place and looks careless.

Quickest way: upload the video first, play it in YouTube Studio, write down where each
section actually starts, then edit the description.

If the video came out shorter than planned, every chapter after the first shifts. Do not
just adjust the first one.

### Rules that make chapters appear

The red progress bar splits into segments only if **all** of these hold. Break one and
nothing renders, with no error message:

| Rule | Detail |
|---|---|
| First timestamp is `00:00` | Mandatory. Without it nothing renders at all. |
| At least 3 chapters | You have 7. |
| Each chapter at least 10 seconds | Shortest here is 25 s. |
| Ascending order | Never out of sequence. |
| Format `MM:SS Title` | Timestamp first, a space, then the name. |

---

## 4. Upload steps

1. Go to <https://studio.youtube.com>
2. **Create** (top right) → **Upload videos**
3. Drag in `sprint2_report_kaldybek.mp4`
4. Paste the title and description from sections 1 and 2
5. Thumbnail: upload one if you made it, otherwise pick the frame where a slide is on
   screen rather than one mid-blink
6. **"Made for kids" → No, it's not made for kids.** Mandatory question. Marking it
   made-for-kids disables comments and limits sharing, which works against you.
7. Age restriction: leave off
8. Next → Next → Next through the checks screens
9. **Visibility: Public.** Not Unlisted. The rubric says publicly available to everyone,
   and an Unlisted video technically is not.
10. Publish

No phone verification needed — that only applies to videos over 15 minutes.

---

## 5. After publishing

- [ ] Play the video and confirm the chapters appear on the red bar
- [ ] Click the GitHub link in the description and confirm it opens the repository
- [ ] Confirm the Sprint 2 code is actually visible there
- [ ] Watch it once at 720p and confirm the code on screen is readable
- [ ] Scrub the whole video and confirm `.env` never appears
- [ ] Submit the link to Moodle before the deadline

---

## 6. Pushing the Sprint 2 code

The repository currently ends at Sprint 1. These are new and uncommitted:

```
src/preprocess/textnorm.py        shared cleaning rules
src/preprocess/build_corpus.py    the cleaning pipeline shown in the video
src/preprocess/langfilter.py      the language filter shown in the video
src/preprocess/density.py         the density metric shown in the video
src/preprocess/make_batches.py    stratified sampling
src/preprocess/merge_annotations.py
src/collect/discover_videos.py    source discovery
src/eval/validate_annotations.py
src/eval/folds.py
src/eval/compare.py
src/features/representations.py
src/models/run_cv.py
src/annotate/                     annotation tooling
data/videos.csv                   the 185 videos
```

Two things to check before pushing:

**`.env` must not be committed.** It is covered by `.gitignore`, but confirm with
`git status` that it does not appear in the list of files to be added.

**`.env.example` is currently deleted.** Restore it — it is the template that lets
someone else set the project up:

```bash
git checkout .env.example
```

**Documentation is gitignored.** `.gitignore` has a `*.md` rule with an exception only for
`README.md`, so `annotation/guideline.md` and `docs/sampling_design.md` will not go up.
For a research project the guideline is a methodology artifact and its version history
matters. If you want them in the repository, add these lines to `.gitignore`:

```
!annotation/*.md
!docs/*.md
```

Then commit and push. Ask me and I will do it properly with a clean commit message.
````

</details>

<a id="source-reports-video-sprint3-capcut-ru-md"></a>

<details>
<summary>reports/video/sprint3_capcut_ru.md</summary>

SHA-256: `60ff77d11b58b1e519b06e07ff59c4546b5168f5b14846ed88b7d9deea08f825`

````markdown
# Sprint 3: монтаж в CapCut по уже записанному английскому голосу

Этот файл — русская инструкция для монтажа готовой записи. Английские слова в кавычках — **точные ориентиры из сценария**: найди их на своей аудиодорожке и поставь склейку **сразу после последнего слова** в кавычках. Русский текст рядом объясняет смысл. Время в таблице примерное: если ты говорил быстрее или медленнее, ориентируйся на голос, а не на секунды.

## Что импортировать

- Твоё записанное видео и, если голос записан отдельно, файл голоса.
- `sprint3_slide1.png` … `sprint3_slide9.png` из этой папки. Все картинки уже 1920 × 1080.
- Дополнительно сделай крупные скриншоты кода и отчётов, перечисленных ниже. Для монтажной версии достаточно **статичных** скриншотов: прокручивать код на записи не требуется.

## Монтаж по словам

| Примерное время | Сразу после английских слов в записи | Смысл по-русски | Что поставить на экран |
|---|---|---|---|
| 0:00 | Начало записи: `Hi, I'm Yeskendir` | Приветствие | Твоё лицо, без картинок. |
| 0:05–0:07 | `Sprint Three report.` | «Отчёт за третий спринт» | **Слайд 1**: `sprint3_slide1.png`. Держи до конца вступления. |
| ~0:16 | `measured performance.` | «измеренные результаты» | **Слайд 2**: `sprint3_slide2.png`. На нём числа 1,000 / 24 / 976. |
| ~0:25–0:31 | `were blank.` | «976 были пустыми» | Крупный скриншот начала `reports/sprint3_corpus_audit.md`, где видны строки `Complete annotations: 24` и `Unannotated: 976`. |
| ~0:38 | `three known skip cases,` | «три пропущенных случая» | **Слайд 3**: `sprint3_slide3.png`, схема 1,000 → −3 → 997. Держи на фразе `nine hundred ninety-seven usable rows` и при перечислении классов. |
| ~0:52 | `the model revision` | «версия модели» | Крупный скриншот `src/annotate/xlmr_silver.py`: сначала строки 17–18 с моделью и ревизией, затем строки 110–115 с сохранением `revision` и `probabilities`. Если две части кода не помещаются в один кадр, используй два скриншота по 3–4 секунды. |
| ~1:00 | `reproduced.` | «можно проверить и воспроизвести» | **Слайд 4**: `sprint3_slide4.png`. Держи 67%, κ 0.510 и κ 0.254 на экране во время соответствующих слов. |
| ~1:18 | `point two five four.` | «каппа 0,254» | Скриншот раздела `Blind Codex review vs local AI` в `reports/sprint3_silver_audit.md`. В кадре должны быть 100, 0.670, 0.510 и строка о том, что это AI labels, а не согласие двух людей. |
| ~1:26 | `inter-annotator agreement.` | «не согласие между двумя людьми» | **Слайд 5**: `sprint3_slide5.png`. На нём три вида признаков. |
| ~1:37–1:42 | `fastText document vectors.` | «векторы документов fastText» | Скриншот `src/features/representations.py`: классы `TfidfWord` (строка 42), `TfidfChar` (59), `FastTextDoc` (77). Можно сделать три быстрых кадра по 2 секунды с названиями классов. |
| ~1:47 | `logistic regression classifier.` | «один и тот же классификатор логистической регрессии» | Скриншот `src/models/run_cv.py`, строки 40–49: `LogisticRegression` и `BASELINE_REPS`. Держи до конца фразы про обучение fastText. |
| ~1:52 | `embedding training.` | «обучение эмбеддингов» | **Слайд 6**: `sprint3_slide6.png`. Здесь группа видео и числа 557 / 475 / 82 / 98. |
| ~2:02 | `not just individual comments.` | «разделял по видео, а не только по комментариям» | Скриншот `src/eval/folds.py` около строки 55: `make_splits`, группировка по видео. |
| ~2:09 | `another eighty-two silver rows stayed internal.` | «82 строки остались во внутренней части» | Скриншот `src/models/run_review_holdout.py`, строки 36–55. Выдели проверку пересечения `video_id` и `comment_id`. Держи до конца фразы про 98 тестовых комментариев. |
| ~2:17 | `unseen videos.` | «из видео, которых не было в обучении» | **Слайд 7**: `sprint3_slide7.png`. Это диаграмма Macro F1: 0.462 / 0.532 / 0.552. Держи во время перечисления трёх результатов. |
| ~2:34 | `fifty-seven point one percent accuracy.` | «точность 57,1%» | Крупный скриншот **верхней таблицы** `reports/sprint3_silver_baselines.md`. Видны `Accuracy`, `Macro precision`, `Macro recall`, `Macro F1` и три модели. |
| ~2:44 | `confusion matrices.` | «матрицы ошибок» | **Слайд 8**: `sprint3_slide8.png`. Выдели красную ячейку **17**: негативные комментарии, предсказанные как нейтральные. |
| ~2:53 | `so that score is uncertain.` | «поэтому оценка этой группы ненадёжна» | **Слайд 9**: `sprint3_slide9.png`. |
| ~2:57 | `quality audit,` | «проверка качества» | Верни твоё лицо на финальные слова `and trained baselines.` Закрой видео чистой склейкой после последнего слова. |

Слова на дорожке важнее примерных меток. Если после `model revision` код появляется слишком рано, подвинь эту склейку к `probabilities`; если последний кадр с лицом получается короче секунды, показывай лицо уже с начала фразы `Sprint Three delivers`.

## Как собрать в CapCut

1. Создай проект **16:9, 1920 × 1080, 30 fps**. Положи готовую запись с голосом на основную дорожку. Если записаны отдельные голос и камера, синхронизируй их по речи и затем заблокируй аудиодорожку.
2. Включи отображение **звуковой волны** и добавь маркеры на фразах из таблицы. Начни с границ восьми смысловых частей: примерно 0:00, 0:16, 0:43, 1:00, 1:26, 1:52, 2:17, 2:44. Потом уточни остальные склейки по словам.
3. Положи слайды и скриншоты **на дорожку над видео**. Начало каждого изображения совмести с фразой из таблицы. Растяни картинку до следующего перехода. Для кадра с лицом оставь верхнюю дорожку пустой.
4. Скриншоты кода увеличь так, чтобы читались названия классов и проверок. В CapCut используй кадрирование или масштаб, а не мелкий текст на весь экран. Можно добавить короткую рамку вокруг 24 / 976, κ 0.510, 0.552 и красной 17.
5. Не добавляй длинных переходов: обычная склейка лучше сохраняет связь между словами и цифрами. Финал обрежь после `baselines.`; экспортируй в **1080p / 30 fps** и один раз пересмотри экспорт со звуком.

### Где лежат материалы

- Картинки и эта инструкция: `reports/video/`.
- Сценарий с полным английским текстом: `reports/video/sprint3_script.md`.
- Для изображения с диаграммой отдельно есть `reports/video/sprint3_macro_f1.png`, но эта диаграмма уже встроена в слайд 7.

**Важная формулировка для субтитров:** в проекте проверку делали два AI-прохода. Не подписывай `κ 0.510` как согласие двух людей или как точность по человеческому эталону.
````

</details>

<a id="source-reports-video-sprint3-script-md"></a>

<details>
<summary>reports/video/sprint3_script.md</summary>

SHA-256: `3e3bea3af219b5dcc51908027ba5a6960c1686407aac43f654922fed0cb5e190`

````markdown
# Sprint 3 video — 3:00 script and shot list

Speak **English**: the Sprint 1 and 2 video briefs in this repository say the
course deducts a point for Russian or Kazakh narration. This text is written
for a calm pace of roughly 125 words per minute. The timings are edit targets;
record the voice first and trim pauses to reach exactly 3:00.

## Before recording

1. Open `reports/video/sprint3_slides.html` in a browser. Press `F11`; use the
   right and left arrow keys to switch slides. The result chart is already
   embedded from `sprint3_macro_f1.png`. Ready-to-import 1920×1080 PNG files
   are also provided as `sprint3_slide1.png` through `sprint3_slide9.png`.
2. In VS Code, open the tabs below in this order. Zoom the editor to at least
   150% so the code remains readable at 1080p.
3. Record at 1920×1080, 30 fps. Record the screen inserts separately from
   your talking-head take, then place them over the voice. Keep `.env`, raw
   comments, notification pop-ups, and personal tabs out of the frame.

| Tab | File and position | Show when |
|---|---|---|
| 1 | `reports/sprint3_corpus_audit.md`, top | 0:31–0:43 |
| 2 | `src/annotate/xlmr_silver.py`, lines 17–18 and 110–115 | 0:52–1:00 |
| 3 | `reports/sprint3_silver_audit.md`, blind review section | 1:18–1:26 |
| 4 | `src/features/representations.py`, lines 42, 59, 77 | 1:42–1:49 |
| 5 | `src/models/run_cv.py`, line 49 | 1:49–1:52 |
| 6 | `src/eval/folds.py`, line 55 | 2:02–2:09 |
| 7 | `src/models/run_review_holdout.py`, lines 36–55 | 2:09–2:17 |
| 8 | `reports/sprint3_silver_baselines.md`, top and confusion matrix | 2:34–2:50 |

## Exact voiceover and screen sequence

### 0:00–0:16 · Opening

**Say:**

> Hi, I'm Yeskendir. This is my Sprint Three report. My project classifies
> sentiment in Kazakh–Russian code-switched YouTube comments. This sprint
> covers corpus validation, three baseline models, and their measured
> performance.

**Show:** 0:00–0:07, your face looking into the camera. At “corpus validation,”
cut to **slide 1** (0:07–0:16). No scrolling.

### 0:16–0:43 · The corpus audit

**Say:**

> I audited the frozen sample of one thousand comments. The original
> annotation sheets had only twenty-four sentiment labels; nine hundred
> seventy-six were blank. So I kept those sheets separate and built an
> AI-labeled silver corpus. A multilingual classifier predicted every sampled
> comment. After removing three known skip cases, I had nine hundred
> ninety-seven usable rows.

**Show:** **Slide 2** at 0:16–0:31: highlight 1,000 / 24 / 976. Then show the
top of **`reports/sprint3_corpus_audit.md`** at 0:31–0:38, zoomed so the
“Complete annotations” and “Unannotated” rows are legible. Switch to
**slide 3** at 0:38–0:43 for 1,000 → −3 → 997.

### 0:43–1:00 · What the silver corpus contains

**Say:**

> These rows contain three hundred fifty-eight positive, two hundred
> ninety-two negative, and three hundred forty-seven neutral comments. I saved
> the model revision and probabilities with its predictions, so the labeling
> step can be checked and reproduced.

**Show:** Stay on **slide 3**. Briefly cut at 0:52 to **`src/annotate/xlmr_silver.py`**
near lines 17–18 and 90–110, showing the pinned model revision and saved
probabilities. Return to slide 3 by 1:00.

### 1:00–1:26 · Validation and agreement

**Say:**

> For quality control, a separate Codex AI pass reviewed one hundred
> comments without seeing those predictions. Exact sentiment agreement was
> sixty-seven percent, with Cohen's kappa at point five one. Density labels
> compared with the rule-based algorithm had kappa point two five four. No
> second person annotated the subset, so this is AI agreement, not human
> inter-annotator agreement.

**Show:** **Slide 4** at 1:00–1:18, holding 67%, κ 0.510 and κ 0.254 long
enough to read. At 1:18–1:26, open **`reports/sprint3_silver_audit.md`** and
show the “Blind Codex review vs local AI” table. Keep the line saying these
are AI labels visible.

### 1:26–1:52 · The model code

**Say:**

> I built three baseline pipelines: word TF-IDF, character TF-IDF, and
> fastText document vectors. Each fed the same logistic regression
> classifier. I trained fastText embeddings on forty-one thousand four
> hundred ninety-seven unsampled comments, keeping the sampled texts out of
> embedding training.

**Show:** **Slide 5** at 1:26–1:42. At “Each fed,” cut to VS Code:
**`src/features/representations.py`** lines 42, 59, and 77, one quick clip
per class (1:42–1:49). At 1:49–1:52 show
**`src/models/run_cv.py`** line 49: `BASELINE_REPS`.

### 1:52–2:17 · Fair evaluation

**Say:**

> To prevent leakage, I separated videos, not just individual comments. The
> silver training pool has five hundred fifty-seven rows. Five frozen grouped
> folds produced four hundred seventy-five out-of-fold predictions; another
> eighty-two silver rows stayed internal. The blind AI review contributed
> ninety-eight usable test comments from unseen videos.

**Show:** **Slide 6** at 1:52–2:02. Then VS Code at **`src/eval/folds.py`**
line 55 (2:02–2:09), showing grouped splitting. Follow with
**`src/models/run_review_holdout.py`** lines 36–55 (2:09–2:17), where overlap
by comment ID and video ID is rejected. Point the cursor at the video check.

### 2:17–2:44 · Baseline results

**Say:**

> Here are the blind-review results. Word TF-IDF reached macro F one of point
> four six two. FastText reached point five three two, and character TF-IDF
> led at point five five two. Character TF-IDF and fastText both had
> fifty-seven point one percent accuracy. The full report also gives macro
> precision, recall, scores for each class, and confusion matrices.

**Show:** **Slide 7**, the full-screen bar chart, at 2:17–2:34. At “accuracy,”
cut to the top table in **`reports/sprint3_silver_baselines.md`** at
2:34–2:44. Highlight the accuracy, macro precision, recall and F1 columns.

### 2:44–3:00 · One error and the conclusion

**Say:**

> One clear error: the character model called seventeen negative comments
> neutral. The high-density group has only seven examples, so that score is
> uncertain. Sprint Three delivers an exploratory silver corpus, quality audit,
> and trained baselines.

**Show:** **Slide 8** and its red “17” confusion cell at 2:44–2:53. Cut to
**slide 9** at 2:53–2:57, then return to your face for the final sentence
(2:57–3:00). End on a clean cut, not a fade while you are still speaking.

## Editing order

1. Record the eight voice parts as separate takes. Add a short silence before
   each part, then cut those silences in the editor.
2. Put the voice on track 1. Mark the eight start times above. Put the provided
   slide PNGs and code screen captures on track 2 at those marks.
3. Keep overlays simple: only the 1,000 → 997 flow, κ 0.510, and the three
   macro-F1 values need emphasis. Avoid tiny CSV text.
4. Export 1080p / 30 fps. Listen once while watching the final export to
   check that every number appears on screen as it is spoken.

The chart is generated from the saved 98-row predictions by running
`python reports/video/make_sprint3_chart.py`.
````

</details>

<a id="source-reports-video-sprint4-narration-md"></a>

<details>
<summary>reports/video/sprint4_narration.md</summary>

SHA-256: `6744cabcb042f54ea0253a5adba51b623e746346c7ed8ef7520b76f289d0c255`

````markdown
# Sprint 4 — narration for a 2:30 video

Read in English at a calm pace. Pause briefly between parts. The headings and
time marks are editing cues, not spoken words.

## 0:00–0:19

Hi, I'm Yeskendir. This is my Sprint Four report for the Academic Beta Career
program. My project classifies sentiment in Kazakh–Russian code-switched
YouTube comments. This sprint, I compared a multilingual transformer with the
Sprint Three baselines.

## 0:19–0:47

I used the pretrained XLM-R base encoder. Each comment goes through its
multilingual tokenizer. I average the output vectors over real tokens,
excluding padding, then use the same logistic regression classifier as the
baselines. The encoder stays frozen, and its model version is pinned for
reproducibility.

## 0:47–1:13

I checked the corpus and token lengths. Seven of the five
hundred fifty-seven silver training comments exceed the two hundred fifty-six
token limit. None of the ninety-eight review comments do. For a fair
comparison, I used the same cleaned text and video-grouped splits as in
Sprint Three.

## 1:13–1:40

Five-fold cross-validation gave four hundred seventy-five
predictions per model. FastText led with macro F one of point five
nine three. Character TF-IDF reached point five six one. XLM-R reached point
five zero five, and word TF-IDF reached point four three two. Re-running the
baselines gave exactly the same predictions as last sprint.

## 1:40–2:08

The blind AI review came from videos excluded from training.
On its ninety-eight comments, character TF-IDF reached macro F one of point
five five two, fastText point five three two, word TF-IDF point four six two,
and XLM-R point three seven one. The transformer found only four of
twenty-nine negative comments. My expectation that it would perform best
is not supported.

## 2:08–2:30

These are exploratory results. The training labels came from another XLM-R
model, and the review is AI-labeled, not human gold. Only seven review comments
are in the highest code-switching group, so I cannot judge the density
hypothesis yet. Sprint Four delivers the transformer pipeline and comparable
results. Next, I need human annotation for a stronger
evaluation. Thanks for watching.
````

</details>

<a id="source-reports-video-sprint4-video-script-md"></a>

<details>
<summary>reports/video/sprint4_video_script.md</summary>

SHA-256: `6e30e844aaaade09ffed0ec5bdfc2f8da9f41783ccc1e4d8b0d80431fa3e7968`

````markdown
# Sprint 4 — video script and screen plan (about 2:30)

Say only the English text under **Voice**. The Russian **Screen** cues are for
editing. Record your voice first; align each screen change to the quoted
English phrase, rather than forcing the exact second. About 300 spoken words.

Before recording, open the files named below in VS Code. Zoom to at least
150%. Show only the named lines or table, not a whole page of tiny text. Keep
`.env`, raw comments, and personal tabs out of the recording.

## 0:00–0:19 — introduction

**Voice:**

> Hi, I'm Yeskendir. This is my Sprint Four report for the Academic Beta Career
> program. My project classifies sentiment in Kazakh–Russian code-switched
> YouTube comments. This sprint, I compared a multilingual transformer with the
> Sprint Three baselines.

**Screen:** Первые 8 секунд — ты в кадре. На словах **“This sprint”** покажи
строку Sprint 4 в `PROJECT_PLAN.md` и выдели *Transformer-Based Models*.

## 0:19–0:42 — transformer code

**Voice:**

> I used the pretrained XLM-R base encoder. Each comment goes through its
> multilingual tokenizer. I average the output vectors over real tokens,
> excluding padding, then use the same logistic regression classifier as the
> baselines. The encoder stays frozen, and its model version is pinned for
> reproducibility.

**Screen:** На **“pretrained XLM-R base encoder”** открой
`src/features/representations.py`, строки 160–199: покажи `TransformerDoc`
и загрузку `AutoTokenizer` / `AutoModel`. На **“average the output vectors”**
переключись на строки 200–220 и задержись на `attention_mask` и `pooled`.
На **“model version is pinned”** быстро покажи строки 34–35 с commit hash.

## 0:42–1:05 — corpus preparation and fair splits

**Voice:**

> I checked the corpus and token lengths. Seven of the five hundred
> fifty-seven silver training comments exceed the two hundred fifty-six token
> limit. None of the ninety-eight review comments do. For a fair comparison,
> I used the same cleaned text and video-grouped splits as in Sprint Three.

**Screen:** На **“checked the corpus”** покажи верхнюю таблицу
`reports/sprint4_corpus_audit.md`; выдели **557 / 7** и **98 / 0** в столбце
`truncated`. На **“video-grouped splits”** открой `src/models/run_cv.py`,
строки 69–76: видна проверка, что одно видео не попало в разные части.

## 1:05–1:31 — cross-validation results

**Voice:**

> Five-fold cross-validation gave four hundred seventy-five predictions per
> model. FastText led with macro F one of point five nine three. Character
> TF-IDF reached point five six one. XLM-R reached point five zero five, and
> word TF-IDF reached point four three two. Re-running the baselines gave
> exactly the same predictions as last sprint.

**Screen:** Покажи только верхнюю таблицу `reports/sprint4_cv_metrics.md`.
Увеличь её так, чтобы читались четыре строки и колонка `Macro F1`. Выделяй
строки по мере перечисления результатов. На последней фразе можно показать
пункт о совпадении предсказаний в `reports/sprint4_status.md` (строки 17–20).

## 1:31–2:01 — blind AI review and main finding

**Voice:**

> The blind AI review came from videos excluded from training. On its
> ninety-eight comments, character TF-IDF reached macro F one of point five
> five two, fastText point five three two, word TF-IDF point four six two, and
> XLM-R point three seven one. The transformer found only four of twenty-nine
> negative comments. My expectation that it would perform best is not
> supported.

**Screen:** На **“videos excluded from training”** покажи
`src/models/run_review_holdout.py`, строки 34–40, с проверкой пересечения
`video_id`. На **“character TF-IDF reached”** переключись на верхнюю таблицу
`reports/sprint4_review_metrics.md` и выделяй четыре значения `Macro F1`.
На **“only four of twenty-nine negative comments”** покажи в том же отчёте
секцию `xlmr + logreg`, строку `neg` в per-class metrics и строку `neg` в
confusion matrix: **2 / 4 / 23**.

## 2:01–2:30 — limits and closing

**Voice:**

> These are exploratory results. The training labels came from another XLM-R
> model, and the review is AI-labeled, not human gold. Only seven review
> comments are in the highest code-switching group, so I cannot judge the
> density hypothesis yet. Sprint Four delivers the transformer pipeline and
> comparable results. Next, I need human annotation for a stronger
> evaluation. Thanks for watching.

**Screen:** На **“exploratory results”** покажи конец
`reports/sprint4_corpus_audit.md`, где прямо указаны происхождение silver
меток и ограничение AI review. На **“Only seven review comments”** покажи
строку `high | 7` в таблице `By density` для XLM-R в
`reports/sprint4_review_metrics.md`. На **“Sprint Four delivers”** вернись
лицом в кадр и оставайся в нём до конца.
````

</details>

<a id="source-reports-video-sprint5-video-script-md"></a>

<details>
<summary>reports/video/sprint5_video_script.md</summary>

SHA-256: `47108186be498f7bf3a808a72579c291ccd384d13e7f679ca45e504a2971dae2`

````markdown
# Sprint 5 — English video script and exact CapCut cues (about 2:30)

**Read only the English text in the “Voice” blocks.** The Russian instructions
are for editing. Record the voice first. In CapCut, move each visual cut to the
**end of the exact quoted words**, even if your recording does not match the
approximate timestamps. The spoken text is 321 words; at about 128–130 words
per minute it fits approximately 2:30.

## Готовые вставки

Я уже сделал `sprint5_slide1.png` … `sprint5_slide9.png` в этой папке. Каждый
файл — **1920 × 1080**, в том же тёмном стиле, что слайды Sprint 3. Просто
импортируй все девять PNG в CapCut. Они также собраны в
`sprint5_capcut_assets.zip`. Файл `sprint5_slides.html` позволяет
просмотреть их как презентацию в браузере: `F11`, стрелки вправо/влево.

| Файл | Что на нём |
|---|---|
| `sprint5_slide1.png` | Титр Sprint 5 |
| `sprint5_slide2.png` | Сетка четырёх представлений и двух классификаторов |
| `sprint5_slide3.png` | 475 CV и 98 AI review, плюс **реальный фрагмент кода** проверки `video_id` из `src/models/run_cv.py` |
| `sprint5_slide4.png` | График macro-F1 для silver CV |
| `sprint5_slide5.png` | График macro-F1 для отдельной AI review |
| `sprint5_slide6.png` | **Реальный фрагмент кода** перестановочного теста из `src/eval/sprint5.py` |
| `sprint5_slide7.png` | Единственное значимое сравнение, +0.174 и p=0.0336 |
| `sprint5_slide8.png` | Распределение по плотности переключения языков, `high = 7` |
| `sprint5_slide9.png` | Ограничение разметки, `24 / 1,000`, и следующий шаг |

Слайды уже содержат подписи источников. Для видео достаточно этих PNG и твоей
записи лица. Если хочешь именно запись экрана с прокруткой кода, замени
слайд 3 коротким клипом `src/models/run_cv.py` (строки 70–76), а слайд 6 —
клипом `src/eval/sprint5.py` (функция `cluster_swap_p`, строки 85–102).
Увеличь шрифт VS Code до 150% и не показывай `.env`, сырые комментарии или
личные вкладки.

### Быстрая карта монтажа

| Ориентир | Сразу после этих слов в английской записи | Что на верхнюю дорожку CapCut |
|---|---|---|
| 0:00 | Начало записи | Ничего: твоё лицо |
| ~0:04 | “Sprint Five” | `sprint5_slide1.png` |
| ~0:15 | Начало “I tested word TF-IDF” | `sprint5_slide2.png` |
| ~0:34 | “same comments” | `sprint5_slide3.png` |
| ~0:54 | “silver labels” | `sprint5_slide4.png` |
| ~1:10 | “ranking changed” | `sprint5_slide5.png` |
| ~1:32 | “paired permutation test” | `sprint5_slide6.png` |
| ~1:40 | “Only one” | `sprint5_slide7.png` |
| ~1:52 | “different levels of code-switching” | `sprint5_slide8.png` |
| ~2:09 | “These results are exploratory” | `sprint5_slide9.png` |
| ~2:22 | Начало “Next, I will complete” | Убери верхнюю дорожку: снова твоё лицо |

Секунды приблизительные. Если говоришь быстрее или медленнее, ставь склейку
по последнему слову в кавычках.

## 0:00–0:15 — introduce the task

**Voice:**

> Hi, I'm Yeskendir. In Sprint Five, I compared text representations for
> Kazakh–Russian sentiment classification. The goal was to predict whether a
> YouTube comment was positive, negative, or neutral.

**Screen:** Начни с лица, без картинок. **Сразу после “Sprint Five”** положи
`sprint5_slide1.png` поверх видео. Держи до слов “I tested word TF-IDF”.

## 0:15–0:32 — show the eight systems

**Voice:**

> I tested word TF-IDF, character TF-IDF, fastText, and the multilingual
> transformer XLM-R. I paired each representation with logistic regression and
> a linear SVM. That gave me eight systems to compare.

**Screen:** На **“I tested word TF-IDF”** переключись на
`sprint5_slide2.png`. На нём уже видны все четыре представления, оба
классификатора и восемь комбинаций. Держи до конца слов “same comments”.

## 0:32–0:50 — explain the fair comparison

**Voice:**

> Every system was tested on the same comments. I used five frozen
> cross-validation folds grouped by video, so comments from one video could
> not appear on both sides of a split. I also used a separate AI review of
> ninety-eight comments from different videos.

**Screen:** **Сразу после “same comments”** поставь `sprint5_slide3.png`.
Покажи его весь блок: слева 475 CV, справа 98 review, внизу настоящий код,
который запрещает одному видео пересекать разбиения. На словах **“grouped by
video”** можешь добавить простую рамку вокруг нижних двух строк кода.

## 0:50–1:08 — silver cross-validation result

**Voice:**

> On cross-validation with AI-generated silver labels, fastText with logistic
> regression performed best, with a macro-F1 score of zero point five nine
> three. Character TF-IDF scored zero point five six one, and XLM-R scored
> zero point five zero five.

**Screen:** **Сразу после “silver labels”** поставь `sprint5_slide4.png`.
На нём уже есть четыре крупные полосы с числами. Держи без переходов до
слов “But the ranking changed”.

## 1:08–1:28 — separate AI-review result

**Voice:**

> But the ranking changed on the separate AI review. Character TF-IDF led
> with zero point five five two. FastText scored zero point five three two,
> while XLM-R scored zero point three seven one. The difference between
> character TF-IDF and fastText was small.

**Screen:** **Сразу после “ranking changed”** сделай жёсткую склейку на
`sprint5_slide5.png`. На нём явно написано *Blind AI review*, поэтому зритель
не перепутает наборы. Держи до слов “To test whether”. Разница `0.019`
уже напечатана в нижней строке слайда.

## 1:28–1:50 — statistical significance

**Voice:**

> To test whether the differences were meaningful, I ran a paired permutation
> test at the video level. I then applied Holm correction across sixteen
> comparisons. Only one remained significant: fastText with SVM outperformed
> XLM-R with SVM, with an adjusted p-value of zero point zero three three six.

**Screen:** **Сразу после “paired permutation test”** поставь
`sprint5_slide6.png` с настоящим кодом перестановки целых видео. **Сразу
после “Only one”** переключись на `sprint5_slide7.png`. На нём уже крупно
показаны `1 of 16`, пара моделей и `Holm p = 0.0336`. Держи до слов
“I also checked performance”.

## 1:50–2:08 — code-switch density

**Voice:**

> I also checked performance at different levels of code-switching. However,
> the review set had only seven comments in the highest-density group. That is
> too little data to make a reliable claim about how language mixing changes
> the model ranking.

**Screen:** **Сразу после “different levels of code-switching”** поставь
`sprint5_slide8.png`. Число 7 уже выделено жёлтым. Держи до слов
“These results are exploratory”.

## 2:08–2:22 — limitation

**Voice:**

> These results are exploratory because the labels came from AI systems, not
> human annotators. Only twenty-four of the one thousand sampled comments have
> completed human annotation. I cannot claim human-gold performance yet.

**Screen:** **Сразу после “These results are exploratory”** поставь
`sprint5_slide9.png`. На нём указаны AI-метки, `24 / 1,000` и следующий
шаг. Держи до начала следующей фразы “Next, I will complete”.

## 2:22–2:30 — closing

**Voice:**

> Next, I will complete human annotation and repeat the comparison on an
> independent human-labeled test set. Thanks for watching.

**Screen:** На **“Next, I will complete human annotation”** верни своё лицо
и оставайся в кадре до конца, как в Sprint 3 и 4. После **“Thanks for
watching”** заверши чистой склейкой, не затемняй кадр во время речи.

## Final CapCut pass

1. Create a **16:9, 1920 × 1080, 30 fps** project. Put your talking-head
   recording and voice on track 1. Cut bad takes and lock the voice before
   adding B-roll. Turn on the waveform.
2. Import `sprint5_slide1.png` through `sprint5_slide9.png`. Put each PNG on
   track 2 at the exact spoken trigger above. Press `M` at the end of the
   trigger phrase; use the timestamps only to find the rough location. Leave
   track 2 empty at the beginning and end, when your face should be visible.
3. Use **hard cuts** by default. If a crop holds longer than about eight
   seconds, add a slight 100%→108% zoom or switch to its second crop. No
   glitch, spin, flash, or sound-effect transitions.
4. The important numbers are already large on the slides. Do **not** cover code or
   tables with full auto-captions; the older CapCut guides avoided that for
   readability. If subtitles are required by the course, place them in a
   clear lower band and check every technical term.
5. Normalize voice; mute any screen recordings. Leave out background music,
   following the earlier reports. Export **MP4, 1080p, 30 fps**. Play the
   exported video once and check that the silver and review tables cannot be
   mistaken for each other.
````

</details>

<a id="source-reports-video-sprint6-recording-en-0230-sprint6-recording-en-0230-md"></a>

<details>
<summary>reports/video/sprint6_recording_en_0230/sprint6_recording_en_0230.md</summary>

SHA-256: `bb161cb24ddf61f92b4bf3e8bb7039de2b35be552f1ebb3f8398495533667d99`

````markdown
# Sprint 6 recording script and editing plan — 02:30

Read only the VOICE paragraphs. All instructions and graphics are in English.
Record the eight blocks separately and fit each take into its time interval.
Each EDIT cue names the exact phrase after which the image must change.
Switch immediately after its final word, while keeping the voice continuous.

The timeline totals 150 seconds. Your delivery determines the precise timing
of changes within each block. If a block finishes early, hold the last image
and leave a short pause. If it runs over, record that block slightly faster.

## 00:00–00:15 — Introduction

**VOICE**

> Hi, I'm Yeskendir. In Sprint Six, I focused on model and error analysis. I checked ninety-six manually labeled Kazakh–Russian comments, comparing model performance across comment length and levels of language mixing.

**EDIT**

Start on camera. Immediately after "model and error analysis", show 01_overview.png. Keep it visible until the next cue.

## 00:15–00:35 — The analysis code

**VOICE**

> Let's look at the code. This function builds a confusion matrix. It shows which positive, negative, and neutral labels the model confuses. All eight systems use the same evaluation set. I also count incorrect predictions and examine recognition of negative comments.

**EDIT**

Immediately after "look at the code", show 02_code.png. Highlight confusion_matrix when you say "confusion matrix". Highlight (prediction != y).sum() at "count incorrect predictions".

## 00:35–00:55 — The results

**VOICE**

> Here are the results. Character TF-IDF with logistic regression had the highest macro F one, at zero point five six four. It recognized eight of sixteen negative comments. FastText with the same classifier missed all sixteen, predicting neutral for fifteen of them.

**EDIT**

Immediately after "Here are the results", show 03_results.png. Emphasize 8/16 at "eight of sixteen" and 0/16 at "missed all sixteen".

## 00:55–01:20 — Examples of errors

**VOICE**

> Next, specific errors. I examined twelve selected mistakes. In one comment, the words meaning so sweet appeared with crying and broken-heart emojis. The human label was positive, but the prediction was negative. Other examples involved short texts, informal spelling, slang, and Russian words inside Kazakh structures. Some comments combined praise with criticism, making sentiment ambiguous.

**EDIT**

Immediately after "specific errors", show 04_errors.png. Highlight Positive → Negative after "the prediction was negative". The English wording on the card paraphrases the source comment.

## 01:20–01:40 — Language mixing

**VOICE**

> Now, language mixing. Character TF-IDF scored about zero point six two on monolingual comments and zero point three six in the highest-mixing group. However, that group contains only eleven comments. These small groups support an exploratory comparison, and stronger conclusions need more data.

**EDIT**

Immediately after "language mixing", show 05_density.png. Point to n=11 after "only eleven comments".

## 01:40–01:55 — Comment length

**VOICE**

> I also checked comment length. With logistic regression, fastText led on short comments, character TF-IDF on medium comments, and XLM-R on long ones. The overall ranking hides these differences between groups.

**EDIT**

Immediately after "comment length", show 06_length.png. Follow the three rows as you say "short", "medium", and "long".

## 01:55–02:15 — Embedding visualization

**VOICE**

> For visualization, I used principal component analysis. This code reduces the embeddings to two coordinates. Here is the plot. Each point represents a comment. Color and shape indicate language mixing. The groups overlap in this view. Classification quality is evaluated separately using the metrics.

**EDIT**

Immediately after "principal component analysis", show 07_pca_code.png. Immediately after "Here is the plot", switch to 08_embedding_pca.png. Point to the legend at "Color and shape".

## 02:15–02:30 — Conclusion

**VOICE**

> Sprint Six identified model strengths and limitations. After correcting for multiple comparisons, no differences between systems reached statistical significance. I will use these findings to explain the final results and their limitations. Thank you.

**EDIT**

Return to camera at 02:15. After "model strengths and limitations", optionally show 09_conclusion.png. Return to camera before "Thank you". End at exactly 02:30.

## Editor setup

Create a 1920×1080 project at 30 fps. Place markers at 00:15, 00:35, 00:55,
01:20, 01:40, 01:55, 02:15, and 02:30. Place the voice blocks in these slots.
Import the nine PNG files from sprint6_recording_en_assets. Put images above
the camera track. Use straight cuts at the quoted phrases. Fit the PCA plot
inside the frame, preserving its aspect ratio. The other cards are 1920×1080.
Check that the exported video ends at 00:02:30.

## Pronunciation

TF-IDF — tee eff eye dee eff
macro F one — MAC-roh eff one
fastText — fast text
XLM-R — ex el em ar

## Evidence

The figures and examples come from the project's Sprint 6 error analysis.
The significance statement comes from the human-review comparison in Sprint 5.
The code shown is taken from src/eval/error_analysis.py and
src/eval/plot_embeddings.py. The PCA plot is the existing project output.
The error example is paraphrased in English. The density and length results
describe small groups with different class distributions.

This recording package is stored under reports/video/, which Git ignores.
````

</details>

<a id="source-reports-video-sprint6-recording-en-0230-sprint6-recording-en-0230-txt"></a>

<details>
<summary>reports/video/sprint6_recording_en_0230/sprint6_recording_en_0230.txt</summary>

SHA-256: `8f6d15465cf181f8d5c2e3702c9b2ad370646c98150d9b5f01f83fd8ca7cf572`

````text
SPRINT 6 — RECORDING SCRIPT AND EDITING PLAN — 02:30

Read only the VOICE paragraphs. All instructions and graphics are in English.
Record the eight blocks separately and fit each take into its time interval.
Each EDIT cue names the exact phrase after which the image must change.
Switch immediately after its final word, while keeping the voice continuous.

The timeline totals 150 seconds. Your delivery determines the precise timing
of changes within each block. If a block finishes early, hold the last image
and leave a short pause. If it runs over, record that block slightly faster.

00:00–00:15 — Introduction

VOICE
Hi, I'm Yeskendir. In Sprint Six, I focused on model and error analysis. I checked ninety-six manually labeled Kazakh–Russian comments, comparing model performance across comment length and levels of language mixing.

EDIT
Start on camera. Immediately after "model and error analysis", show 01_overview.png. Keep it visible until the next cue.

00:15–00:35 — The analysis code

VOICE
Let's look at the code. This function builds a confusion matrix. It shows which positive, negative, and neutral labels the model confuses. All eight systems use the same evaluation set. I also count incorrect predictions and examine recognition of negative comments.

EDIT
Immediately after "look at the code", show 02_code.png. Highlight confusion_matrix when you say "confusion matrix". Highlight (prediction != y).sum() at "count incorrect predictions".

00:35–00:55 — The results

VOICE
Here are the results. Character TF-IDF with logistic regression had the highest macro F one, at zero point five six four. It recognized eight of sixteen negative comments. FastText with the same classifier missed all sixteen, predicting neutral for fifteen of them.

EDIT
Immediately after "Here are the results", show 03_results.png. Emphasize 8/16 at "eight of sixteen" and 0/16 at "missed all sixteen".

00:55–01:20 — Examples of errors

VOICE
Next, specific errors. I examined twelve selected mistakes. In one comment, the words meaning so sweet appeared with crying and broken-heart emojis. The human label was positive, but the prediction was negative. Other examples involved short texts, informal spelling, slang, and Russian words inside Kazakh structures. Some comments combined praise with criticism, making sentiment ambiguous.

EDIT
Immediately after "specific errors", show 04_errors.png. Highlight Positive → Negative after "the prediction was negative". The English wording on the card paraphrases the source comment.

01:20–01:40 — Language mixing

VOICE
Now, language mixing. Character TF-IDF scored about zero point six two on monolingual comments and zero point three six in the highest-mixing group. However, that group contains only eleven comments. These small groups support an exploratory comparison, and stronger conclusions need more data.

EDIT
Immediately after "language mixing", show 05_density.png. Point to n=11 after "only eleven comments".

01:40–01:55 — Comment length

VOICE
I also checked comment length. With logistic regression, fastText led on short comments, character TF-IDF on medium comments, and XLM-R on long ones. The overall ranking hides these differences between groups.

EDIT
Immediately after "comment length", show 06_length.png. Follow the three rows as you say "short", "medium", and "long".

01:55–02:15 — Embedding visualization

VOICE
For visualization, I used principal component analysis. This code reduces the embeddings to two coordinates. Here is the plot. Each point represents a comment. Color and shape indicate language mixing. The groups overlap in this view. Classification quality is evaluated separately using the metrics.

EDIT
Immediately after "principal component analysis", show 07_pca_code.png. Immediately after "Here is the plot", switch to 08_embedding_pca.png. Point to the legend at "Color and shape".

02:15–02:30 — Conclusion

VOICE
Sprint Six identified model strengths and limitations. After correcting for multiple comparisons, no differences between systems reached statistical significance. I will use these findings to explain the final results and their limitations. Thank you.

EDIT
Return to camera at 02:15. After "model strengths and limitations", optionally show 09_conclusion.png. Return to camera before "Thank you". End at exactly 02:30.

EDITOR SETUP

Create a 1920×1080 project at 30 fps. Place markers at 00:15, 00:35, 00:55,
01:20, 01:40, 01:55, 02:15, and 02:30. Place the voice blocks in these slots.
Import the nine PNG files from sprint6_recording_en_assets. Put images above
the camera track. Use straight cuts at the quoted phrases. Fit the PCA plot
inside the frame, preserving its aspect ratio. The other cards are 1920×1080.
Check that the exported video ends at 00:02:30.

PRONUNCIATION

TF-IDF — tee eff eye dee eff
macro F one — MAC-roh eff one
fastText — fast text
XLM-R — ex el em ar

EVIDENCE

The figures and examples come from the project's Sprint 6 error analysis.
The significance statement comes from the human-review comparison in Sprint 5.
The code shown is taken from src/eval/error_analysis.py and
src/eval/plot_embeddings.py. The PCA plot is the existing project output.
The error example is paraphrased in English. The density and length results
describe small groups with different class distributions.

This recording package is stored under reports/video/, which Git ignores.
````

</details>

<a id="source-reports-video-sprint6-recording-en-0230-md"></a>

<details>
<summary>reports/video/sprint6_recording_en_0230.md</summary>

SHA-256: `bb161cb24ddf61f92b4bf3e8bb7039de2b35be552f1ebb3f8398495533667d99`

````markdown
# Sprint 6 recording script and editing plan — 02:30

Read only the VOICE paragraphs. All instructions and graphics are in English.
Record the eight blocks separately and fit each take into its time interval.
Each EDIT cue names the exact phrase after which the image must change.
Switch immediately after its final word, while keeping the voice continuous.

The timeline totals 150 seconds. Your delivery determines the precise timing
of changes within each block. If a block finishes early, hold the last image
and leave a short pause. If it runs over, record that block slightly faster.

## 00:00–00:15 — Introduction

**VOICE**

> Hi, I'm Yeskendir. In Sprint Six, I focused on model and error analysis. I checked ninety-six manually labeled Kazakh–Russian comments, comparing model performance across comment length and levels of language mixing.

**EDIT**

Start on camera. Immediately after "model and error analysis", show 01_overview.png. Keep it visible until the next cue.

## 00:15–00:35 — The analysis code

**VOICE**

> Let's look at the code. This function builds a confusion matrix. It shows which positive, negative, and neutral labels the model confuses. All eight systems use the same evaluation set. I also count incorrect predictions and examine recognition of negative comments.

**EDIT**

Immediately after "look at the code", show 02_code.png. Highlight confusion_matrix when you say "confusion matrix". Highlight (prediction != y).sum() at "count incorrect predictions".

## 00:35–00:55 — The results

**VOICE**

> Here are the results. Character TF-IDF with logistic regression had the highest macro F one, at zero point five six four. It recognized eight of sixteen negative comments. FastText with the same classifier missed all sixteen, predicting neutral for fifteen of them.

**EDIT**

Immediately after "Here are the results", show 03_results.png. Emphasize 8/16 at "eight of sixteen" and 0/16 at "missed all sixteen".

## 00:55–01:20 — Examples of errors

**VOICE**

> Next, specific errors. I examined twelve selected mistakes. In one comment, the words meaning so sweet appeared with crying and broken-heart emojis. The human label was positive, but the prediction was negative. Other examples involved short texts, informal spelling, slang, and Russian words inside Kazakh structures. Some comments combined praise with criticism, making sentiment ambiguous.

**EDIT**

Immediately after "specific errors", show 04_errors.png. Highlight Positive → Negative after "the prediction was negative". The English wording on the card paraphrases the source comment.

## 01:20–01:40 — Language mixing

**VOICE**

> Now, language mixing. Character TF-IDF scored about zero point six two on monolingual comments and zero point three six in the highest-mixing group. However, that group contains only eleven comments. These small groups support an exploratory comparison, and stronger conclusions need more data.

**EDIT**

Immediately after "language mixing", show 05_density.png. Point to n=11 after "only eleven comments".

## 01:40–01:55 — Comment length

**VOICE**

> I also checked comment length. With logistic regression, fastText led on short comments, character TF-IDF on medium comments, and XLM-R on long ones. The overall ranking hides these differences between groups.

**EDIT**

Immediately after "comment length", show 06_length.png. Follow the three rows as you say "short", "medium", and "long".

## 01:55–02:15 — Embedding visualization

**VOICE**

> For visualization, I used principal component analysis. This code reduces the embeddings to two coordinates. Here is the plot. Each point represents a comment. Color and shape indicate language mixing. The groups overlap in this view. Classification quality is evaluated separately using the metrics.

**EDIT**

Immediately after "principal component analysis", show 07_pca_code.png. Immediately after "Here is the plot", switch to 08_embedding_pca.png. Point to the legend at "Color and shape".

## 02:15–02:30 — Conclusion

**VOICE**

> Sprint Six identified model strengths and limitations. After correcting for multiple comparisons, no differences between systems reached statistical significance. I will use these findings to explain the final results and their limitations. Thank you.

**EDIT**

Return to camera at 02:15. After "model strengths and limitations", optionally show 09_conclusion.png. Return to camera before "Thank you". End at exactly 02:30.

## Editor setup

Create a 1920×1080 project at 30 fps. Place markers at 00:15, 00:35, 00:55,
01:20, 01:40, 01:55, 02:15, and 02:30. Place the voice blocks in these slots.
Import the nine PNG files from sprint6_recording_en_assets. Put images above
the camera track. Use straight cuts at the quoted phrases. Fit the PCA plot
inside the frame, preserving its aspect ratio. The other cards are 1920×1080.
Check that the exported video ends at 00:02:30.

## Pronunciation

TF-IDF — tee eff eye dee eff
macro F one — MAC-roh eff one
fastText — fast text
XLM-R — ex el em ar

## Evidence

The figures and examples come from the project's Sprint 6 error analysis.
The significance statement comes from the human-review comparison in Sprint 5.
The code shown is taken from src/eval/error_analysis.py and
src/eval/plot_embeddings.py. The PCA plot is the existing project output.
The error example is paraphrased in English. The density and length results
describe small groups with different class distributions.

This recording package is stored under reports/video/, which Git ignores.
````

</details>

<a id="source-reports-video-sprint6-video-script-md"></a>

<details>
<summary>reports/video/sprint6_video_script.md</summary>

SHA-256: `5e4b815154fec65cfddf1886412e3160ff9c6913b9ea06a5173c68efc3f219ee`

````markdown
# Sprint 6 Video Script | Weeks 11–12 | 2:30

**Topic:** Model and Error Analysis  
**Presenter:** Yeskendir Kaldybek

Read only the **Voice** blocks. The narration is 312 words, timed for **2:30** at roughly 125 words per minute. Record each block separately and fit it to the listed interval. Place the [English graphics](sprint6_english_capcut_assets.zip) above the camera track and keep the audio continuous. Cut after the quoted words and end the timeline at **2:30**. If you add subtitles, use the English narration below.

## 0:00–0:14 — Introduction

**Voice**

> Hi, I’m Yeskendir Kaldybek. In Sprint Six, I studied where our sentiment models made mistakes on Kazakh and Russian YouTube comments, including comments that mix both languages.

**Edit**

Start on camera. After **“Sprint Six”**, show [01_title.png](sprint6_english_assets/01_title.png) for three to four seconds, then return to the camera.

## 0:14–0:34 — How I checked the errors

**Voice**

> I used the same held-out comments for all eight systems. I started with a confusion matrix. It shows which labels each model predicted and where those predictions differed from the reference labels. I also grouped the results by comment length and language mixing.

**Edit**

After **“I started with a confusion matrix”**, show [02_code.png](sprint6_english_assets/02_code.png). It contains the actual `confusion_rows` function and an English explanation. Keep it visible through the end of the block.

## 0:34–0:56 — Which model struggled with negative comments

**Voice**

> Character TF-IDF with logistic regression had the highest macro F one, at zero point five six four. The negative class showed the clearest weakness. Character TF-IDF correctly identified eight of sixteen negative comments. FastText with logistic regression missed all sixteen, calling fifteen of them neutral.

**Edit**

After **“had the highest macro F one”**, show [03_results.png](sprint6_english_assets/03_results.png). After **“the clearest weakness”**, switch to [04_negative_class.png](sprint6_english_assets/04_negative_class.png).

## 0:56–1:21 — One concrete example

**Voice**

> I then looked at twelve selected errors. In one comment, the writer described a moment as “so sweet” and used crying and broken-heart emojis. The reference label was positive, but the model predicted negative. Other errors involved short comments, informal spelling, and mixed-language phrases. These examples show why context matters for sentiment.

**Edit**

After **“twelve selected errors”**, show [05_example.png](sprint6_english_assets/05_example.png). The card shows the translated excerpt in English. When you say **“the model predicted negative”**, briefly emphasize **Negative**.

## 1:21–1:46 — Performance by language mixing

**Voice**

> Next, I compared four levels of language mixing. Character TF-IDF scored about zero point six two on monolingual comments and zero point three six in the group with the most mixing. That group had only eleven comments, including two negative examples. The sample is too small for a firm conclusion about the trend.

**Edit**

After **“four levels of language mixing”**, show [06_density.png](sprint6_english_assets/06_density.png). At **“only eleven comments”**, draw attention to the highlighted **High** row.

## 1:46–2:06 — Embedding plot

**Voice**

> I also plotted the XLM-R embeddings using principal component analysis. Each point represents a comment. The color and shape show its mixing group. The groups overlap in this two-dimensional view. I used the score tables to compare performance across those groups.

**Edit**

After **“principal component analysis”**, show [07_pca.png](sprint6_english_assets/07_pca.png) full-screen. At **“the color and shape”**, draw attention to the English legend on the right. Keep the plot visible until **2:06**.

## 2:06–2:30 — Conclusion

**Voice**

> The error analysis showed a weakness that an overall score can hide. Some systems rarely recognized negative comments. After adjusting for multiple comparisons, none of the differences between systems reached statistical significance. In the final report, I’ll use these findings to explain the strengths and limitations of the comparison. Thank you.

**Edit**

At **2:06**, return to the camera. After **“reached statistical significance”**, place the transparent [08_conclusion_overlay.png](sprint6_english_assets/08_conclusion_overlay.png) above the camera track. Remove the overlay for **“Thank you”** and end at **2:30**.

## Pronunciation

- **TF-IDF** — tee eff eye dee eff
- **XLM-R** — ex el em ar
- **macro F one** — MAC-roh eff one
- **monolingual** — mon-oh-LING-gwuhl
````

</details>

<a id="source-reports-week10-audit-md"></a>

<details>
<summary>reports/week10_audit.md</summary>

SHA-256: `befc3205607ec71db72dcf8d0cdba7640c406f0139b5d2619c40900e9fc51482`

````markdown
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
````

</details>

## Реестр удалённых файлов reports

| Путь | Байт | SHA-256 |
|---|---:|---|
| `reports/.build/build_deck.mjs` | 13034 | `74e9269f44e4287cef1cccf2cc5a8fe50c63653a6523522916782a30c301489f` |
| `reports/.build/candidate.pptx` | 49301 | `e4173119c0e71fcbd40715f72ded0b8a0e98be8be65a007e3b58321780346dcb` |
| `reports/.build/candidate.pptx.inspect.ndjson` | 26335 | `a3e2813b0849e445cb65f497e4aa131981a6e95dafae21aab5e354c590ce4484` |
| `reports/.build/kazakh_russian_sentiment_previous.pptx` | 49381 | `b795730743860e7e79365b1bcd9e7b83f69d8e6f13cbf5776216296caceb3171` |
| `reports/.build/slide-1.png` | 34093 | `b025c896351a7745d721ba7d1f2a6c111ab8bc7c99d9233587846412f0af8af5` |
| `reports/.build/slide-2.png` | 57311 | `efe5cc1ff4e366f54000d839a848b41a2a19c2a1f814536ed8b2ce9401a7bee4` |
| `reports/.build/slide-3.png` | 69457 | `d17f6eba0ce532ffdfcbc1c64a3475d11987ce37767c2425ed714647415652db` |
| `reports/.build/slide-4.png` | 52394 | `c45fabe26758e4f7bf41c173807532fa0d95d5127e15f35d47ee873b4372e016` |
| `reports/.build/slide-5.png` | 54228 | `fcd669044e47f1b2779a9bc4337b3d30d9968ca939b542d844893e2ee96280dc` |
| `reports/.build/slide-6.png` | 51051 | `401255385645c47b692f67946116d0c7cb1fa96a2f13523cfaa46513c6a4aa9d` |
| `reports/.build/slide-7.png` | 44867 | `a6a2c70000b95b7a638660e42e1d93bf88859fccfa5e06c0f29e0015f4bfbf23` |
| `reports/.build/slide-8.png` | 56543 | `bdf5ddbe2b3ffafc186328698a658817f3e3edc851fc52e1c98156307dbc3681` |
| `reports/.build/slide-9.png` | 53111 | `15fc9c316647340fc4187a4830ad73f7d2e7dd050594679e52e9b2bdf0bd9270` |
| `reports/.build/sprint6_english_assets.py` | 6928 | `9173cda53230b8fe7b20e84502f361c0268225d16e3df70c5283e46115af71ca` |
| `reports/.build/sprint6_english_preview.png` | 334934 | `e80c06385ec40b01c18750a0181dfd05892ea6bc06eef05ffaf1030f4f0b641b` |
| `reports/.build/sprint6_recording_en.py` | 14039 | `10ace77a0b2c5a80fd99c06fe6ccd0fdac97ab8bcfefac0ce0ffaf9592952ab1` |
| `reports/.build/validation-final.json` | 4059 | `457545c97a92faeaa15c6f0d7bd53e29b4ffb00c1689760e909182ab88724585` |
| `reports/.build/validation.json` | 4059 | `3782045d1daae64616cafc925ab20545578e61d3ced4b64592ff59325cf35cba` |
| `reports/.gitkeep` | 1 | `01ba4719c80b6fe911b091a7c05124b64eeece964e09c058ef8f9805daca546b` |
| `reports/annotation_completion.md` | 1587 | `92b358fd73ecf8631b48138497306ff9795fc2ace49ccec9771ff33459175de5` |
| `reports/automatic_expansion.md` | 3996 | `347257fb3ab930ff074303651cbcf89706cb7f87f3c86b06be2cdf284525c646` |
| `reports/defense/kazakh_russian_sentiment_final.pptx` | 49301 | `e4173119c0e71fcbd40715f72ded0b8a0e98be8be65a007e3b58321780346dcb` |
| `reports/defense_notes.md` | 3587 | `a719dba51babd8dbad2a2b5aa9ff5abc2b8cd4013a2062a0762bdfaa445ca553` |
| `reports/embedding_pca.png` | 101993 | `2c12a791a7e15f31456c23b72f640968a1b40a8af578685edaad472029cf4090` |
| `reports/error_analysis.md` | 4971 | `f7ff96528e379744c928f70f754732d64a5afb3fb80545b775aae4db6a7d8176` |
| `reports/figures/automatic_expansion.png` | 52270 | `e9d3acf701ff3f1cac76403dd10d25d322934f0a920c3faa92a5a6794cf4d7ff` |
| `reports/figures/class_distribution.png` | 53804 | `27868a348d7338f83fb5cabc1a4a896930a1b51edf7d6aabed90785057b1c1fd` |
| `reports/figures/confusion_matrices.png` | 72684 | `ffac8dab395a1b5092de14882383bfb3ae30f1f609aeea331ba8537bb3127c5e` |
| `reports/figures/density_and_length.png` | 115358 | `feeeb0c1134be810891dc3c83f32d9370d083e9d8a48bc12d9321bc0b3849117` |
| `reports/figures/model_comparison.png` | 61907 | `899b7f73d80342ab6a75bd89c1aca694068f60c79a8411fc848a960d5520f805` |
| `reports/figures/paired_intervals.png` | 48115 | `1db72fe43ec9de33c81d5fc62398eb5ac3012d8c1fa341af7e2d8017f08bc947` |
| `reports/final_report.md` | 7291 | `3b665534a0d5ca8384ac5537b25b652555daf2aee80957f6232a33a66718897c` |
| `reports/history/silver_v1/notebooks/.gitkeep` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` |
| `reports/history/silver_v1/notebooks/01_data_and_protocol.ipynb` | 49450 | `b4602a3fc440d6f034f25ab4579be4e83504454e4c94e0efb70bf20d0c053d4f` |
| `reports/history/silver_v1/notebooks/02_model_comparison.ipynb` | 91708 | `0f5663a8a4cf3bd282686ef0667807996ca1218e4394c57a2f3f650e0d605eab` |
| `reports/history/silver_v1/notebooks/03_error_analysis.ipynb` | 155651 | `78f50714c3d2bdec1f8f698e78fb04799bd373790444303e0ba73bc6a6bd0e93` |
| `reports/history/silver_v1/notebooks/04_training_and_demo.ipynb` | 10363 | `bb07b78c0c7f5f4807ed7c18bcb563b45b1a96134f6f98c33c2f23cec8346908` |
| `reports/history/silver_v1/notebooks/README.md` | 1040 | `a9ab0e533964aed59e1ba4c503eb273495636b018d3189d9013137d21cd4f6ce` |
| `reports/history/silver_v1/project_annotations_before_manual.csv` | 433201 | `b9904f3ba1ffff5c2de224a92da17030a43517c7c6e4ec0a13f24c224e8fb2dc` |
| `reports/history/silver_v1/PROJECT_PLAN.md` | 1516 | `31f08875d0c87f8b9758201b220467e75cf6176c9e95a7bd2fcc4969e8ceb6c7` |
| `reports/history/silver_v1/README.md` | 3610 | `ed6aa612af69669f1355c49d32ddaa8570fbb9c29ba9d40cc32eb07af05f1ed2` |
| `reports/history/silver_v1/reports/annotation_completion.md` | 1258 | `d142e6cdbbaa6d6f7473a7c0341ca21b2fec615ad9e981e1f459c7499351a14b` |
| `reports/history/silver_v1/reports/defense_notes.md` | 1711 | `f4b2fe891ba51eb8844c0bd29f81aa7ce8bcc871d892616d8618fc7c0e4c8115` |
| `reports/history/silver_v1/reports/figures/class_distribution.png` | 48533 | `189bae5492346a5d212c4ca614fd873c731ec80edd4af4aa584c4b4bf5192373` |
| `reports/history/silver_v1/reports/figures/confusion_matrices.png` | 62571 | `50247740c4302c13f92126e62e0423aa2c2d5cd9743740555e3dfa13e29a844d` |
| `reports/history/silver_v1/reports/figures/density_and_length.png` | 115535 | `33dd32cb9ad162e4676760ddaf4ed4de050b1eb31c5f04d3427d9b192fd1b659` |
| `reports/history/silver_v1/reports/figures/model_comparison.png` | 60937 | `a55c9367a64a3c724e92426cc20dc8ccddae3f127fb60dd15cf11085e9a69579` |
| `reports/history/silver_v1/reports/figures/paired_intervals.png` | 45906 | `5a79daf1a4704127b1d7f56e3f6998bb12c3a1848c7b5a53c4824f5a1fc808de` |
| `reports/history/silver_v1/reports/final_report.md` | 5202 | `6c8f294b893e046fddcb1f61cf19dba95012db294b2ec4b9ba72618240523ad5` |
| `reports/history/silver_v1/reports/plan_audit.md` | 1675 | `223bda88d3d962a8b655c3519aa73f3ca0be89fa83f30771680a7100be9167ef` |
| `reports/history/silver_v1/reports/tables/annotation_summary.json` | 639 | `2d040672e891f3e293180f63c7cde81f045e712c7503e65dec44c3e6d9a90d77` |
| `reports/history/silver_v1/reports/tables/density_metrics.csv` | 449 | `6de1c43e1d147328753df47180e46fed67d85382e86d57c5089d695b854acdca` |
| `reports/history/silver_v1/reports/tables/input_sha256.json` | 822 | `70454019398dbfd3e4464691cb7e47200d58fcf658144e81d12b0747b33338af` |
| `reports/history/silver_v1/reports/tables/length_metrics.csv` | 371 | `cdd383490c012f0bdc3e3b12aa9299a44122283a86c14fba2edaf39169b66ccd` |
| `reports/history/silver_v1/reports/tables/model_comparison.csv` | 960 | `46660eba2d3be04aec7ed58fccfb27ab6304327bbe63e905d9dcdd164f180f96` |
| `reports/history/silver_v1/reports/tables/notebook_environment.csv` | 137 | `21dfbfd0eb368b888aca6262abc316caaff74a825e3fa760e4b7697112793a93` |
| `reports/history/silver_v1/reports/tables/paired_tests.csv` | 2333 | `873322c0bdc4d0bcd5885fef79a142f89f8f85d137e566ce9a61d739314f3d8f` |
| `reports/history/silver_v1/reports/tables/per_class_metrics.csv` | 1803 | `089fe89966774ca85f40221133d0f324d46c843e42c92b9cc6ecdfcbc43229de` |
| `reports/history/silver_v1/reports/tables/reviewed_errors.csv` | 1423 | `88635c0be2d6a0066afdce4a2f9e72f181f70d52e4b02e97fdba21db5dfd2527` |
| `reports/manual_corpus_and_skip_audit.md` | 4317 | `0a2c1e9a00de4964e51aa8081c757a89d001b42e632b3d381d6a6da1947177d4` |
| `reports/plan_audit.md` | 1107 | `1a3c04ea6dcf53b7f582810429b117cc53c1edb7b618c73c0c7f9fef414b1a64` |
| `reports/research_report.md` | 35491 | `43365341be15436ab8b50ec50f97257433093825e7ab73a70f9a59bcb2b204ea` |
| `reports/reviewed_expansion.md` | 2551 | `5fa6e864bea86eebd88e685cf3fae996ad11a94feb41ae2617aae10dda655310` |
| `reports/sprint3_corpus_audit.md` | 1067 | `595cb13bb95edcadba1f2d5b99effdfdd7446a4ff24b1c307ee52e93bd7b8345` |
| `reports/sprint3_silver_audit.md` | 1812 | `5bb304af29a359b31790fed2a081d039f9e2c0843ca1f75d398152264c0d8188` |
| `reports/sprint3_silver_baselines.md` | 2846 | `d9b41e55fc526836da135f0d3ac560aa6e7b5d7706fd6483f7dec78c4eb33eac` |
| `reports/sprint3_silver_cv.md` | 2616 | `94f699bb696e7be2ef4eac9fef5fe6caa72b861cf36ab1360ff878051c9748fb` |
| `reports/sprint3_status.md` | 4240 | `1adbaf03faff1d6db9ab8d68edddae5c29171955eb834ddadd64f6f9d5e9e49a` |
| `reports/sprint4_corpus_audit.md` | 1122 | `4e8491f6174dec772ed2ac088324aee887d4dcd4b54b0bbe03e3cb5bba6a6b39` |
| `reports/sprint4_cv_comparison.md` | 4720 | `8aeba6420dec5110de9ff3386db3fe45ef08dd93500a34523dcdb8256bcb3146` |
| `reports/sprint4_cv_metrics.md` | 3355 | `37ae40ef0b1fcb285e33ca8ab59b80bd29dc93aecce4105fb31cdcc21a04b080` |
| `reports/sprint4_review_comparison.md` | 3422 | `e8ee851149ab9603d316c6ebb2ea068a0a04213e24d98a9c47c92a9d7fefd626` |
| `reports/sprint4_review_metrics.md` | 3577 | `3e53123e4cf70a37f2eada1789fa58e1b7c37667ec1a1ebf9239d1afdbd5186f` |
| `reports/sprint4_status.md` | 4943 | `8ab78bd30d1cf5e1c606f86070321a816f2dba5a1911b155f2aab450419648c6` |
| `reports/sprint5_comparison.md` | 5612 | `0bb5353db003703e3e6551b60d0bb2b45997bf0d6e1cae09df12edee8ab49dca` |
| `reports/sprint5_cv_metrics.md` | 7076 | `4990f859f444749d09e21c2d00aa4845ad1ad5c7d5284e798c12ca55e5914975` |
| `reports/sprint5_human_review.md` | 6132 | `2136eb1f0d1fc0b62a8816015c3b99ff3697d5a6149e758387b960f7785f6bd4` |
| `reports/sprint5_review_metrics.md` | 7260 | `8c120249963f51a4ddc6a2740b3ada281eb45af163a3d6492df043a4fcc8db4e` |
| `reports/sprint5_status.md` | 5395 | `83299f8e16abee07431d1e31f11891c40a4c5172dbb8e950851f9067ca2fa2be` |
| `reports/sprint6_error_analysis.md` | 4688 | `6f6c6f3c99e110be91a7555231af1c24092eed1368dbe29e972cb458db643962` |
| `reports/tables/analysis_summary.json` | 15915 | `2e4aeeccd24ab5e6f860e61de86f404a8b085c89db023739f9a3aa1473eabc35` |
| `reports/tables/annotation_summary.json` | 1589 | `c62cfb8faa3011673cae9bfeef51d9106b3367a9d92868bdf9c475c7e5343f69` |
| `reports/tables/density_metrics.csv` | 454 | `1e020bf122af9e7423077fa86fcea7c405c74f698a0ea6d26185ed95882a64bb` |
| `reports/tables/input_sha256.json` | 1031 | `6dd0878e4ae1b287a90b64359f12cb3c7f892892aca2ad2dfd16ab89c52ff6dc` |
| `reports/tables/length_metrics.csv` | 373 | `2a2cbf9241c0d71fa13a80e352b5d354827df1aa8d6b14459f34b1a9af7ead73` |
| `reports/tables/model_comparison.csv` | 1009 | `e0c0e5c4e27f4c2c9952be90111f2def1a4705e26a047abe4016cdce2bd00a6f` |
| `reports/tables/notebook_environment.csv` | 137 | `21dfbfd0eb368b888aca6262abc316caaff74a825e3fa760e4b7697112793a93` |
| `reports/tables/paired_tests.csv` | 2376 | `9bd8f0e542e21e756e414304f69896eb304c86600172c79dce0f9e956d8f6b7b` |
| `reports/tables/per_class_metrics.csv` | 1868 | `93fff84d4f60000843a181272c92db18d329672ef7f9837d82b5cba8e93f6b5f` |
| `reports/tables/reviewed_errors.csv` | 33530 | `59947a115b46e7ce79d63800a88ab5ad20706ba2fc185b881b994c553104ca5e` |
| `reports/video/make_sprint3_chart.py` | 3201 | `fd97df0270ad27ce2a910b5d9d764bbedc170fdefaaa3d325403aa5fb9c2925c` |
| `reports/video/sprint1_script.md` | 15061 | `f21bcf14caab6572aa6dce3bc80e9fc42ecf6babbbd5cf834c2b1337535d0e52` |
| `reports/video/sprint1_slides.html` | 7735 | `ef03700db86aca188e10749de4faa05b78895415280410d26f626a8b6e1ab51b` |
| `reports/video/sprint1_thumbnail.html` | 2433 | `2d360bb5fc5728e821f7f462e1dc733d7437d3e31e3c8d56febc08b94ccc0bac` |
| `reports/video/sprint1_youtube.md` | 4008 | `f2af9ead5e056a9ac9b5601bcbb9355f6ba5fa0374f5d8e6a5337fa705c0b45c` |
| `reports/video/sprint2_edit_guide.md` | 10545 | `1dfe6134d3c472f4d5c434b813aaedfd49ff49721819b192fac5a56a7b35f662` |
| `reports/video/sprint2_narration.md` | 4883 | `99b5e7f6957df77ef3b1a3208d2e9fb3874b3fafb9cde8224e77e67838e27b56` |
| `reports/video/sprint2_script.md` | 10775 | `c7b7447c076eb06cc4eaf8b1b8ef5b0fad6996187f2788f7d23e84ad39b52f01` |
| `reports/video/sprint2_slides.html` | 16292 | `efca97b7ecb1d09ed0a4cd647664b2c01b5f0bca4e4881f5131b38e8cbf46903` |
| `reports/video/sprint2_youtube.md` | 6180 | `2f56caf93a3e1ac0198db71b159ade91644278eb51ca5915c68fb99f2d77ecac` |
| `reports/video/sprint3_capcut_ru.md` | 9509 | `60ff77d11b58b1e519b06e07ff59c4546b5168f5b14846ed88b7d9deea08f825` |
| `reports/video/sprint3_macro_f1.png` | 80650 | `f8474e4d26e8b24d453d68008825bf1a6d505279430c857490904456121e5b08` |
| `reports/video/sprint3_script.md` | 7234 | `3e3bea3af219b5dcc51908027ba5a6960c1686407aac43f654922fed0cb5e190` |
| `reports/video/sprint3_slide1.png` | 70128 | `cd3025090aa89258a198dcfa7f5c359fe3edcc3a64709cb40c8fa7f270c71447` |
| `reports/video/sprint3_slide2.png` | 74294 | `9029ab8ce4836e3dce13599a11132c367d01231577490c02dee53fc7d2b662a0` |
| `reports/video/sprint3_slide3.png` | 85889 | `e29981a5c7cd33dd4435305928a3850333065c3ae4d4d05d204a640e5c474fb7` |
| `reports/video/sprint3_slide4.png` | 82274 | `f84eab608c314d6bfbca8389e8c882f634311d590ec5e170105b0899e109f4bf` |
| `reports/video/sprint3_slide5.png` | 82404 | `446361042b7c68807e2b528d730695445e3d5a202744ed0cebb9fa7f796884ef` |
| `reports/video/sprint3_slide6.png` | 88566 | `4587c1a382a8a9a02c2d637e49e29ab1d1c44176a866f844e9cec93a21a606c2` |
| `reports/video/sprint3_slide7.png` | 97536 | `46c75bcad3adf588b195f5d00a1cad8b870272ee54fc1091e9608fa7601e70c4` |
| `reports/video/sprint3_slide8.png` | 68739 | `da2596a9798eb6b84974b5d01e3ea2ed70be4c904af2318614bf99d817c3dace` |
| `reports/video/sprint3_slide9.png` | 65029 | `42a941318422d32c67d5e4a96e59a465a58241f7aba2c5dc5c70c8ea3ded374a` |
| `reports/video/sprint3_slides.html` | 9810 | `d25e8fbea91dc02503926b82f52c331637f396756f3283a34957cf6c7d1da475` |
| `reports/video/sprint4_narration.md` | 2227 | `6744cabcb042f54ea0253a5adba51b623e746346c7ed8ef7520b76f289d0c255` |
| `reports/video/sprint4_video_script.md` | 5519 | `6e30e844aaaade09ffed0ec5bdfc2f8da9f41783ccc1e4d8b0d80431fa3e7968` |
| `reports/video/sprint5_capcut_assets.zip` | 599425 | `db13f6ddbb523a4499a8e5e261369169ff89a28fe1d3e24f732f64ab5fa209bf` |
| `reports/video/sprint5_slide1.png` | 57219 | `826883bfef7744ff2276fac00a1fead35cb8e9b0e9ebe178f3193d5a68eaf904` |
| `reports/video/sprint5_slide2.png` | 79365 | `eb3d843b27b8a21ac1250aae51a6e5e0a4daa16a78a87e30d76eacb8853eb3a5` |
| `reports/video/sprint5_slide3.png` | 90882 | `e0bfadb923e1f85759b0657646579cc51fd3235ced3cec917ed795704b458f5e` |
| `reports/video/sprint5_slide4.png` | 76008 | `c3c82560c8790fe4888a5b10bd5b147be0cf377d034245841eb42e6e2369fedc` |
| `reports/video/sprint5_slide5.png` | 77245 | `435b506aca1046aadb1fd79b5005d526de8e564632cfce5dce02f690403f108f` |
| `reports/video/sprint5_slide6.png` | 77833 | `a52a16db9431ca1a5ef2a3807cbb40ee6e9eaa6a08090c1eea655f11caad91de` |
| `reports/video/sprint5_slide7.png` | 77031 | `76e5fe887827d251d8e0125f96db13a2dfa2a246ba23d8f701726e83df3d3372` |
| `reports/video/sprint5_slide8.png` | 73550 | `a9549db365b611a4b7bc1ea75c3a6d92b2277cf2553a820232d1a0fc97627dfb` |
| `reports/video/sprint5_slide9.png` | 73004 | `8b6fff7c643fad3cce675def52103dcca151df7269f682ace7a9f6e464deb482` |
| `reports/video/sprint5_slides.html` | 10380 | `925f19b19b6677c2bb62730ac4bed53d4778e2832ec04e8dffe6e106e3da6b38` |
| `reports/video/sprint5_video_script.md` | 10597 | `47108186be498f7bf3a808a72579c291ccd384d13e7f679ca45e504a2971dae2` |
| `reports/video/sprint6_english_assets/01_title.png` | 48807 | `b60e3897ca4f8eeabf5dfb3b2ae1d86bd3c3a0a14c1c3d73b930b055594473ca` |
| `reports/video/sprint6_english_assets/02_code.png` | 65084 | `182f6676ceee3dc1eaff5eb1dcc2974c2fbd3d524583e85048d85aa531843596` |
| `reports/video/sprint6_english_assets/03_results.png` | 65345 | `d812dd0240dc3f462aaffe98f1fab02bfc06f124e675f0b74d3a805b92fe30d6` |
| `reports/video/sprint6_english_assets/04_negative_class.png` | 61204 | `b1d0192f8a8091364c87866912232e3eb650a94bf7b537ef655fbb89b906897d` |
| `reports/video/sprint6_english_assets/05_example.png` | 66954 | `b24ddb60733353e1d97a6a6b51ab99a22e1238037aeccbf076b8cdd4b819ddf2` |
| `reports/video/sprint6_english_assets/06_density.png` | 74931 | `b7f76e7dd3834a3a900417db6f6e9343a886f79fc70a91d598b70bdd46a60bc3` |
| `reports/video/sprint6_english_assets/07_pca.png` | 138587 | `38f2f6dee4de938b1dcf860d3f4c9d7dfd2553e7533b570756859608de3a7d31` |
| `reports/video/sprint6_english_assets/08_conclusion_overlay.png` | 31119 | `f46546a133110ccf2b2b349f17220f042772f02a08fa91e59868de739a27d8ce` |
| `reports/video/sprint6_english_capcut_assets.zip` | 480104 | `27e2298018febb11041e13184140d28c208ab9669983dee4b0310cfd5ecc3fa9` |
| `reports/video/sprint6_recording_en_0230/sprint6_recording_en_0230.md` | 5703 | `bb161cb24ddf61f92b4bf3e8bb7039de2b35be552f1ebb3f8398495533667d99` |
| `reports/video/sprint6_recording_en_0230/sprint6_recording_en_0230.txt` | 5560 | `8f6d15465cf181f8d5c2e3702c9b2ad370646c98150d9b5f01f83fd8ca7cf572` |
| `reports/video/sprint6_recording_en_0230/sprint6_recording_en_assets/01_overview.png` | 66160 | `5a191be7991c9daa4152e2bb0b2f6c45459b1920fe22c40353f2f34873dc0fc4` |
| `reports/video/sprint6_recording_en_0230/sprint6_recording_en_assets/02_code.png` | 91515 | `96cc21e1dd430b45cd5a661687c00982f9bdcdafe31fddea0afcc0aef5df5c5a` |
| `reports/video/sprint6_recording_en_0230/sprint6_recording_en_assets/03_results.png` | 94136 | `9ad6fc4ab9ce78538e323ce1e2a283d268bb735351c91c37b99f2dee9665b4d9` |
| `reports/video/sprint6_recording_en_0230/sprint6_recording_en_assets/04_errors.png` | 103623 | `68dbe8e5941184b5162e8508c4ca2ee00ed7146e5339cec00a96964a2a5a6420` |
| `reports/video/sprint6_recording_en_0230/sprint6_recording_en_assets/05_density.png` | 89619 | `d7d1f1cdb748fb73aaeb553f0927d9d5841e943c290ebb1d030edfce15fa0c31` |
| `reports/video/sprint6_recording_en_0230/sprint6_recording_en_assets/06_length.png` | 90602 | `c78b625768aeda02244881feba22b54f5c7a40844ab5535bc8a3431d6eaf4050` |
| `reports/video/sprint6_recording_en_0230/sprint6_recording_en_assets/07_pca_code.png` | 81225 | `2c95fdefb20322186a5185b67f18068c904dc2484364acff6bafa86ec9036afe` |
| `reports/video/sprint6_recording_en_0230/sprint6_recording_en_assets/08_embedding_pca.png` | 74537 | `622fd1bba1deae33263c7d264f40a5e4ceb0d09fdabbeadbccd2b2e92b9626dc` |
| `reports/video/sprint6_recording_en_0230/sprint6_recording_en_assets/09_conclusion.png` | 88536 | `99164a5ab0d31f7945c3816ee8369a623e500fa80de87e1bc2d5e426989b0bae` |
| `reports/video/sprint6_recording_en_0230.md` | 5703 | `bb161cb24ddf61f92b4bf3e8bb7039de2b35be552f1ebb3f8398495533667d99` |
| `reports/video/sprint6_recording_en_0230.zip` | 687582 | `8c145e90d7e86353b5d1a5c38d13ec497ca24b8ebe694f340c4f58dd4fa9d3f3` |
| `reports/video/sprint6_recording_en_assets/01_overview.png` | 66160 | `5a191be7991c9daa4152e2bb0b2f6c45459b1920fe22c40353f2f34873dc0fc4` |
| `reports/video/sprint6_recording_en_assets/02_code.png` | 91515 | `96cc21e1dd430b45cd5a661687c00982f9bdcdafe31fddea0afcc0aef5df5c5a` |
| `reports/video/sprint6_recording_en_assets/03_results.png` | 94136 | `9ad6fc4ab9ce78538e323ce1e2a283d268bb735351c91c37b99f2dee9665b4d9` |
| `reports/video/sprint6_recording_en_assets/04_errors.png` | 103623 | `68dbe8e5941184b5162e8508c4ca2ee00ed7146e5339cec00a96964a2a5a6420` |
| `reports/video/sprint6_recording_en_assets/05_density.png` | 89619 | `d7d1f1cdb748fb73aaeb553f0927d9d5841e943c290ebb1d030edfce15fa0c31` |
| `reports/video/sprint6_recording_en_assets/06_length.png` | 90602 | `c78b625768aeda02244881feba22b54f5c7a40844ab5535bc8a3431d6eaf4050` |
| `reports/video/sprint6_recording_en_assets/07_pca_code.png` | 81225 | `2c95fdefb20322186a5185b67f18068c904dc2484364acff6bafa86ec9036afe` |
| `reports/video/sprint6_recording_en_assets/08_embedding_pca.png` | 74537 | `622fd1bba1deae33263c7d264f40a5e4ceb0d09fdabbeadbccd2b2e92b9626dc` |
| `reports/video/sprint6_recording_en_assets/09_conclusion.png` | 88536 | `99164a5ab0d31f7945c3816ee8369a623e500fa80de87e1bc2d5e426989b0bae` |
| `reports/video/sprint6_video_script.md` | 4762 | `5e4b815154fec65cfddf1886412e3160ff9c6913b9ea06a5173c68efc3f219ee` |
| `reports/week10_audit.md` | 7298 | `befc3205607ec71db72dcf8d0cdba7640c406f0139b5d2619c40900e9fc51482` |
