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
