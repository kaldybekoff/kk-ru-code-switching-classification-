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
