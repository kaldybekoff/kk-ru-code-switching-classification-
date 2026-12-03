"""Reproduce the Week 11–12 analysis from the frozen human review predictions."""

from collections import Counter

import numpy as np
from sklearn.metrics import confusion_matrix

from src.eval.density_groups import COUNTS, load_groups
from src.eval.human_review import PREDICTIONS, holdout, references, signatures
from src.eval.sprint5 import BUCKETS, CLFS, LABELS, REPS, ROOT, macro, read_grid

OUT = ROOT / "reports/sprint6_error_analysis.md"
NAMES = {"tfidf_word": "Word TF-IDF", "tfidf_char": "Character TF-IDF",
         "fasttext": "fastText", "xlmr": "XLM-R"}

# These are qualitative observations of selected errors, not a coded prevalence sample.
# The case number is the 1-based index when the 96 human holdout IDs are sorted.
CASES = [
    (2, "pos", "neg", "Negation and contrast", "The author describes tears as courage. The wording includes 'не слабость' (not weakness)."),
    (6, "pos", "neu", "Language mixing", "The author praises the ad-free podcast. The phrase 'тыңдауға кайф' conveys enjoyment."),
    (9, "neu", "neg", "Informal punctuation", "A question about buying clothes ends with '?!' and a Kazakh form of address."),
    (13, "pos", "neu", "Quotation and ambiguity", "The author quotes a statement about Kazakhs; the attitude is mainly conveyed by context."),
    (17, "neg", "neu", "Informal spelling", "Criticism of the host contains elongated vowels in 'бәлеее' and 'қайтааа'."),
    (21, "pos", "neu", "Language-scope boundary", "The words are mostly Uzbek. This is one of the rows previously skipped by Codex."),
    (26, "pos", "neg", "Slang", "The slang word 'ЖЁСТКООО' and laughter accompany clear praise."),
    (48, "neu", "pos", "Mixed sentiment", "A compliment about appearance appears alongside criticism of makeup in this episode."),
    (51, "pos", "neg", "Emoji and context", "Tears and a broken-heart emoji accompany 'так мило' (so sweet)."),
    (60, "neg", "neu", "Mixing and morphology", "The criticism embeds the Russian verb 'хайповать' in a Kazakh construction."),
    (87, "pos", "neg", "Short text", "In five words the author calls someone easygoing and comfortable to be around, adding 😍."),
    (89, "pos", "neg", "Short text and spelling variation", "A Kazakh wish for happiness omits distinctive Kazakh letters."),
]


def confusion_rows(y, prediction):
    return confusion_matrix(y, prediction, labels=LABELS)


def group_table(y, video, groups, predictions):
    lines = [
        "| Group | n | Videos | pos/neg/neu | " + " | ".join(NAMES[r] for r in REPS) + " |",
        "|---|---:|---:|---:|" + "---:|" * len(REPS),
    ]
    for name, mask in groups:
        n = int(mask.sum())
        if not n:
            continue
        counts = Counter(y[mask])
        scores = " | ".join(f"{macro(y[mask], predictions[rep, 'logreg'][mask]):.3f}"
                            for rep in REPS)
        class_counts = "/".join(str(counts[label]) for label in LABELS)
        lines.append(f"| {name} | {n} | {len(set(video[mask]))} | {class_counts} | {scores} |")
    return lines


def render():
    from src.eval.presentation import load_experiment, render_error_report
    experiment = load_experiment()
    if experiment['version'] in ('human_v2', 'reviewed_v3'):
        return render_error_report(experiment)
    human, ai = references()
    rows = holdout(human, ai)
    y, _, video, predictions, lengths = read_grid(PREDICTIONS, signatures(rows))
    counts = load_groups(COUNTS)
    density = np.array([counts.get(cid, "") for cid in sorted(rows)])
    lines = [
        "# Sprint 6. Model and error analysis", "",
        f"This analysis uses the main evaluation set of {len(y)} comments from "
        f"{len(set(video))} videos. Every macro-F1 score "
        "is averaged over the positive, negative and neutral classes.", "",
        "## Profiles of the eight systems", "",
        "| Representation | Classifier | Macro-F1 | Errors | Negative examples recognized |",
        "|---|---|---:|---:|---:|",
    ]
    for rep in REPS:
        for clf in CLFS:
            prediction = predictions[rep, clf]
            matrix = confusion_rows(y, prediction)
            lines.append(f"| {NAMES[rep]} | {clf} | {macro(y, prediction):.3f} | "
                         f"{int((prediction != y).sum())}/{len(y)} | "
                         f"{matrix[1, 1]}/{int(matrix[1].sum())} |")

    lines += [
        "", "### Confusion matrices for logistic regression", "",
        "Each cell gives the prediction counts in `pos / neg / neu` order for the reference class.", "",
        "| Representation | Reference pos | Reference neg | Reference neu |",
        "|---|---:|---:|---:|",
    ]
    for rep in REPS:
        matrix = confusion_rows(y, predictions[rep, "logreg"])
        cells = [" / ".join(str(n) for n in row) for row in matrix]
        lines.append(f"| {NAMES[rep]} | " + " | ".join(cells) + " |")

    covered = int(np.count_nonzero(density != ""))
    missing = sum(cid not in counts for cid in rows)
    lines += [
        "", "## Code-switching density", "",
        f"Frozen word counts assign a density group to {covered} of {len(y)} texts. "
        f"{missing} rows have no frozen counts; the other excluded "
        "rows have fewer than five assigned words. They all remain in the overall metrics. "
        "Subgroup results are descriptive. Language shares are estimated by a dictionary; "
        "some groups are small and differ in class composition.", "",
    ]
    lines += group_table(y, video, [(band, density == band) for band in BUCKETS], predictions)
    lines += [
        "", "## Comment length", "",
        "Length is taken from the corpus before density grouping. The group boundaries support "
        "descriptive comparison. Class composition is shown for every group.", "",
    ]
    lines += group_table(y, video, [("≤6 words", lengths <= 6),
                                    ("7–15 words", (lengths >= 7) & (lengths <= 15)),
                                    ("≥16 words", lengths >= 16)], predictions)
    lines += [
        "", "## Qualitative review", "",
        "This review covers 12 selected character TF-IDF errors with logistic "
        "regression. Reference labels and predictions are preserved. The examples illustrate "
        "error mechanisms. Estimating their prevalence would require coding all errors "
        "under a shared protocol. The public descriptions shorten the original comments.", "",
        "| Case | Label | Prediction | Observation | Evidence in the text |",
        "|---:|---|---|---|---|",
    ]
    char = predictions["tfidf_char", "logreg"]
    for case, actual, predicted, tag, explanation in CASES:
        if (y[case - 1], char[case - 1]) != (actual, predicted):
            raise ValueError(f"Reviewed case {case} does not match frozen predictions")
        lines.append(f"| {case} | {actual} | {predicted} | {tag} | {explanation} |")
    lines += [
        "", "The case number is the position in the sorted ID list "
        "of the 96 evaluation rows. [Metrics and statistical tests](sprint5_human_review.md)", "",
        "Reproduce from the repository root", "",
        "```powershell",
        "python -m src.eval.error_analysis",
        "```", "",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    if (ROOT / 'data/labeled/active_experiment.json').exists():
        OUT = ROOT / 'reports/error_analysis.md'
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(render(), encoding="utf-8")
    print(OUT)
