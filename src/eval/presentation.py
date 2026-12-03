"""Shared, offline analysis for the final presentation notebooks."""

import csv
import hashlib
import json
from collections import Counter

import numpy as np
from sklearn.metrics import accuracy_score, precision_recall_fscore_support

from src.eval.density_groups import COUNTS, load_groups
from src.eval.folds import load_labeled
from src.eval.sprint5 import (DATA, LABELS, REPS, CLFS, ROOT, frozen_references,
                              macro, paired_tests, read_grid)
from src.models.run_cv import validate_inputs

HUMAN = DATA / "human_review"
CV = DATA / "predictions_sprint5_grouped_silver_cv.csv"
FIGURES = ROOT / "reports/figures"
TABLES = ROOT / "reports/tables"
NAMES = {"tfidf_word": "Word TF-IDF", "tfidf_char": "Character TF-IDF",
         "fasttext": "fastText", "xlmr": "Frozen XLM-R"}


def unique(rows):
    result = {r['comment_id']: r for r in rows}
    if len(result) != len(rows) or not result or '' in result:
        raise ValueError("Empty data or duplicate/empty comment IDs")
    return result


def load_legacy_experiment():
    """Validate published artifacts without raw data, model downloads or caches."""
    train_path = DATA / "corpus_silver_train.csv"
    train = unique(load_labeled(train_path))
    test = unique(load_labeled(HUMAN / "holdout.csv"))
    annotations = unique(load_labeled(HUMAN / "annotations.csv"))
    usable = {cid for cid, r in annotations.items() if r['sentiment'] != 'skip'}
    if usable != test.keys():
        raise ValueError("Human holdout must match all usable manual annotations")
    for cid, row in test.items():
        if row.get('label_source') != 'human' or annotations[cid].get('label_source') != 'human':
            raise ValueError(f"Human test has an unexpected annotation source: {cid}")
        if (row['text'], row['sentiment']) != (annotations[cid]['text'], annotations[cid]['sentiment']):
            raise ValueError(f"Human annotation differs from holdout: {cid}")
    cv_ref, _ = frozen_references(train_path, HUMAN / "holdout.csv", DATA / "folds_silver.json")
    expected = {cid: (r['sentiment'], r['density'], 'human_review', r['video_id'], int(r['n_tokens']))
                for cid, r in test.items()}
    counts = load_groups(COUNTS)
    y, _, videos, predictions, lengths = read_grid(HUMAN / "predictions.csv", expected)
    cv_y, _, cv_videos, cv_predictions, _ = read_grid(CV, cv_ref)
    ids = sorted(test)
    paths = [train_path, DATA / 'folds_silver.json', COUNTS, CV,
             HUMAN / 'annotations.csv', HUMAN / 'holdout.csv', HUMAN / 'predictions.csv']
    return dict(version='silver_v1', protocol='human_review', directory=HUMAN,
                counts_path=COUNTS, paths=paths, corpus=train,
                split=json.loads((DATA / 'folds_silver.json').read_text(encoding='utf-8')),
                train=train, test=test, annotations=annotations, ids=ids, y=y,
                videos=videos, predictions=predictions, lengths=lengths,
                density=np.array([counts.get(cid, '') for cid in ids]),
                cv_y=cv_y, cv_videos=cv_videos, cv_predictions=cv_predictions)


def load_experiment(version=None):
    active = DATA / 'active_experiment.json'
    if version is None:
        version = json.loads(active.read_text(encoding='utf-8'))['version'] if active.exists() else 'silver_v1'
    if version == 'silver_v1':
        return load_legacy_experiment()
    if version not in ('human_v2', 'reviewed_v3'):
        raise ValueError(f'Unknown experiment version: {version}')
    directory = DATA / version
    metadata = json.loads((directory / 'experiment.json').read_text(encoding='utf-8'))
    for name, digest in metadata['files_sha256'].items():
        if hashlib.sha256((directory / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f'Frozen human experiment input changed: {name}')
    annotations = unique(load_labeled(directory / 'annotations.csv'))
    corpus = unique(load_labeled(directory / 'corpus.csv'))
    train = unique(load_labeled(directory / 'train.csv'))
    test = unique(load_labeled(directory / 'holdout.csv'))
    split = json.loads((directory / 'folds.json').read_text(encoding='utf-8'))
    validate_inputs(list(corpus.values()), split)
    if set(train) != {cid for fold in split['folds'] for cid in fold} or set(test) != set(split['test']):
        raise ValueError('Human train/holdout files differ from frozen partitions')
    usable = {cid for cid, r in annotations.items() if r['sentiment'] != 'skip' and not r['exclusion_reason']}
    if usable != corpus.keys():
        raise ValueError('Human modeling corpus differs from usable annotations')
    for source in (annotations, corpus, train, test):
        for cid, row in source.items():
            if row.get('label_source') != 'human':
                raise ValueError(f'Non-human labels in the manual experiment: {cid}')
            if (row['text'], row['sentiment']) != (annotations[cid]['text'], annotations[cid]['sentiment']):
                raise ValueError(f'Manual annotation differs between partitions: {cid}')
    if {r['video_id'] for r in train.values()} & {r['video_id'] for r in test.values()}:
        raise ValueError('A video crosses the manual training/holdout boundary')
    fold_of = {cid: str(k) for k, ids in enumerate(split['folds'], 1) for cid in ids}
    def signature(source, protocol):
        return {cid: (r['sentiment'], r['density'], protocol(cid), r['video_id'], int(r['n_tokens']))
                for cid, r in source.items()}
    expected = signature(test, lambda cid: version)
    cv_expected = signature(train, lambda cid: fold_of[cid])
    counts_path = directory / 'density_word_counts.csv'
    groups = load_groups(counts_path)
    y, _, videos, predictions, lengths = read_grid(directory / 'predictions.csv', expected)
    cv_y, _, cv_videos, cv_predictions, _ = read_grid(directory / 'predictions_cv.csv', cv_expected)
    ids = sorted(test)
    paths = [directory / name for name in ['annotations.csv', 'corpus.csv', 'train.csv', 'holdout.csv',
             'folds.json', 'density_word_counts.csv', 'predictions.csv', 'predictions_cv.csv', 'experiment.json']]
    return dict(version=version, protocol=version, directory=directory, counts_path=counts_path,
                paths=paths, metadata=metadata, corpus=corpus, split=split,
                train=train, test=test, annotations=annotations, ids=ids, y=y, videos=videos,
                predictions=predictions, lengths=lengths,
                density=np.array([groups.get(cid, '') for cid in ids]),
                cv_y=cv_y, cv_videos=cv_videos, cv_predictions=cv_predictions)


def metric_rows(experiment):
    rows = []
    y = experiment['y']
    for rep in REPS:
        for clf in CLFS:
            pred = experiment['predictions'][rep, clf]
            precision, recall, f1, _ = precision_recall_fscore_support(
                y, pred, labels=LABELS, average='macro', zero_division=0)
            rows.append(dict(representation=rep, classifier=clf, n=len(y),
                             accuracy=float(accuracy_score(y, pred)),
                             macro_precision=float(precision), macro_recall=float(recall),
                             macro_f1=float(f1), cv_macro_f1=macro(
                                 experiment['cv_y'], experiment['cv_predictions'][rep, clf])))
    return rows


def subgroup_rows(experiment, groups):
    rows = []
    y = experiment['y']
    for name, mask in groups:
        if not np.any(mask):
            continue
        counts = Counter(y[mask])
        row = dict(group=name, n=int(mask.sum()),
                   videos=len(set(experiment['videos'][mask])),
                   **{label: counts[label] for label in LABELS})
        for rep in REPS:
            row[rep] = macro(y[mask], experiment['predictions'][rep, 'logreg'][mask])
        rows.append(row)
    return rows


def write_csv(name, rows):
    TABLES.mkdir(parents=True, exist_ok=True)
    path = TABLES / name
    with path.open('w', encoding='utf-8-sig', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return path


def comparison_plot(rows, experiment=None):
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(10, 5), layout='constrained')
    x = np.arange(len(REPS))
    for offset, clf, color in [(-0.19, 'logreg', '#137f85'), (0.19, 'svm', '#a85c2f')]:
        values = [next(r['macro_f1'] for r in rows if r['representation'] == rep
                       and r['classifier'] == clf) for rep in REPS]
        bars = ax.bar(x + offset, values, width=.36, label=clf, color=color)
        ax.bar_label(bars, fmt='%.3f', padding=4, fontsize=10)
    title = (f"Human holdout · {len(experiment['y'])} comments · {len(set(experiment['videos']))} videos"
             if experiment is not None else f"Human holdout · {rows[0]['n']} comments")
    ax.set(xticks=x, xticklabels=[NAMES[r] for r in REPS],
           ylim=(0, min(1, max(r['macro_f1'] for r in rows) + .15)),
           ylabel='Macro-F1 (three fixed classes)', title=title)
    ax.legend(frameon=False)
    ax.spines[['top', 'right']].set_visible(False)
    return fig


def save_figure(fig, name):
    FIGURES.mkdir(parents=True, exist_ok=True)
    path = FIGURES / name
    fig.savefig(path, dpi=180, facecolor='white', bbox_inches='tight')
    return path


def export_analysis(experiment, tests=None):
    """Export all presentation tables and figures from the active paired data."""
    import matplotlib.pyplot as plt
    from sklearn.metrics import confusion_matrix
    metrics = metric_rows(experiment)
    y, predictions = experiment['y'], experiment['predictions']
    tests = tests if tests is not None else paired_tests(y, experiment['videos'], predictions)
    write_csv('model_comparison.csv', metrics)
    write_csv('paired_tests.csv', tests)
    save_figure(comparison_plot(metrics, experiment), 'model_comparison.png')
    per_class = []
    for (rep, clf), pred in predictions.items():
        p, r, f, n = precision_recall_fscore_support(y, pred, labels=LABELS, zero_division=0)
        per_class.extend(dict(representation=rep, classifier=clf, label=label, support=int(count),
                              precision=float(precision), recall=float(recall), f1=float(f1))
                         for label, precision, recall, f1, count in zip(LABELS, p, r, f, n))
    write_csv('per_class_metrics.csv', per_class)
    density = subgroup_rows(experiment, [(band, experiment['density'] == band)
                                        for band in ['mono', 'low', 'med', 'high']])
    length = experiment['lengths']
    lengths = subgroup_rows(experiment, [('<=6 words', length <= 6),
             ('7-15 words', (length >= 7) & (length <= 15)), ('>=16 words', length >= 16)])
    write_csv('density_metrics.csv', density)
    write_csv('length_metrics.csv', lengths)
    fig, axes = plt.subplots(1, 4, figsize=(15, 3.8), layout='constrained')
    vmax = max(Counter(y).values())
    for ax, rep in zip(axes, REPS):
        matrix = confusion_matrix(y, predictions[rep, 'logreg'], labels=LABELS)
        ax.imshow(matrix, cmap='Blues', vmin=0, vmax=vmax)
        for i in range(3):
            for j in range(3):
                ax.text(j, i, str(matrix[i, j]), ha='center', va='center',
                        color='white' if matrix[i, j] > vmax / 2 else '#172b3a')
        ax.set(xticks=range(3), xticklabels=LABELS, yticks=range(3), yticklabels=LABELS,
               xlabel='Predicted', ylabel='Human label', title=NAMES[rep] + ' + LR')
    save_figure(fig, 'confusion_matrices.png')
    fig, axes = plt.subplots(1, 2, figsize=(13, 4), layout='constrained')
    for ax, rows, title in [(axes[0], density, 'Code-switch density'), (axes[1], lengths, 'Text length')]:
        matrix = np.array([[row[rep] for rep in REPS] for row in rows])
        ax.imshow(matrix, cmap='YlGnBu', vmin=0, vmax=1, aspect='auto')
        for i in range(len(rows)):
            for j in range(len(REPS)):
                ax.text(j, i, f'{matrix[i, j]:.3f}', ha='center', va='center',
                        color='white' if matrix[i, j] > .6 else '#172b3a')
        ax.set(xticks=range(4), xticklabels=['Word', 'Char', 'fastText', 'XLM-R'],
               yticks=range(len(rows)), yticklabels=[f"{r['group']} (n={r['n']})" for r in rows],
               title=title + ' · LR macro-F1')
    save_figure(fig, 'density_and_length.png')
    selected = [r for r in tests if r['first'] == 'tfidf_char+logreg']
    fig, ax = plt.subplots(figsize=(9, 3.8), layout='constrained')
    for i, row in enumerate(selected):
        ax.plot([row['ci_low'], row['ci_high']], [i, i], color='#137f85', linewidth=3)
        ax.scatter(row['delta'], i, color='#137f85', s=65)
    ax.axvline(0, color='#666', linestyle='--', linewidth=1)
    ax.set(yticks=range(len(selected)), yticklabels=[r['second'] for r in selected],
           xlabel='Δ macro-F1 and 95% video-bootstrap interval', title='Character TF-IDF + LR · paired contrasts')
    save_figure(fig, 'paired_intervals.png')
    fig, axes = plt.subplots(1, 2, figsize=(10, 4), layout='constrained')
    for ax, name, labels in [(axes[0], 'Training · human labels', [r['sentiment'] for r in experiment['train'].values()]),
                              (axes[1], 'Holdout · human labels', y)]:
        counts = Counter(labels)
        bars = ax.bar(LABELS, [counts[label] for label in LABELS], color=['#137f85', '#ac4d45', '#536b90'])
        ax.bar_label(bars, padding=3)
        ax.set(title=name, ylabel='Comments', ylim=(0, max(counts.values()) * 1.2))
    save_figure(fig, 'class_distribution.png')
    plt.close('all')
    # Every error is exported; the notebook can select illustrative cases without a prevalence claim.
    best = max(metrics, key=lambda row: row['macro_f1'])
    prediction = predictions[best['representation'], best['classifier']]
    errors = [dict(case=i + 1, comment_id=cid, text=experiment['test'][cid]['text'],
                   human=y[i], prediction=prediction[i], density=experiment['density'][i],
                   n_tokens=int(length[i]), representation=best['representation'], classifier=best['classifier'])
              for i, cid in enumerate(experiment['ids']) if y[i] != prediction[i]]
    if errors:
        write_csv('reviewed_errors.csv', errors)
    manifest = {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                for path in experiment['paths']}
    (TABLES / 'input_sha256.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    result = dict(metrics=metrics, tests=tests, per_class=per_class, density=density,
                  length=lengths, errors=errors, best=best)
    (ROOT / 'reports/error_analysis.md').write_text(render_error_report(experiment, result), encoding='utf-8')
    return result


def render_error_report(experiment, result=None):
    from sklearn.metrics import confusion_matrix
    metrics = result['metrics'] if result else metric_rows(experiment)
    y, predictions = experiment['y'], experiment['predictions']
    lines = [f"# Model and error analysis - {experiment['version']}", '',
             f"Main test: {len(y)} human annotations from {len(set(experiment['videos']))} videos. "
             'Training uses reviewed labels, including model-assisted human review, from the same annotator.', '',
             '| Representation | Classifier | Macro-F1 | Errors | Negative examples recognized |',
             '|---|---|---:|---:|---:|']
    for row in metrics:
        rep, clf = row['representation'], row['classifier']
        pred = predictions[rep, clf]
        neg = y == 'neg'
        lines.append(f"| {NAMES[rep]} | {clf} | {row['macro_f1']:.3f} | "
                     f"{int((pred != y).sum())}/{len(y)} | {int(((pred == 'neg') & neg).sum())}/{int(neg.sum())} |")
    lines += ['', '## Confusion matrices · logistic regression', '',
              'Rows are human labels; columns are predictions in `pos / neg / neu` order.', '',
              '| Representation | pos | neg | neu |', '|---|---|---|---|']
    for rep in REPS:
        matrix = confusion_matrix(y, predictions[rep, 'logreg'], labels=LABELS)
        lines.append(f"| {NAMES[rep]} | " + ' | '.join(' / '.join(map(str, r)) for r in matrix) + ' |')
    length = experiment['lengths']
    sets = [('Code-switching density', [(band, experiment['density'] == band) for band in ['mono','low','med','high']]),
            ('Length', [('≤6 words', length <= 6), ('7–15 words', (length >= 7) & (length <= 15)), ('≥16 words', length >= 16)])]
    for title, groups in sets:
        rows = subgroup_rows(experiment, groups)
        lines += ['', f'## {title}', '', '| Group | n | Videos | pos/neg/neu | ' + ' | '.join(NAMES.values()) + ' |',
                  '|---|---:|---:|---|---:|---:|---:|---:|']
        for row in rows:
            cells = ' | '.join(f"{row[rep]:.3f}" for rep in REPS)
            composition = '/'.join(str(row[label]) for label in LABELS)
            lines.append(f"| {row['group']} | {row['n']} | {row['videos']} | {composition} | {cells} |")
    lines += ['', 'Subgroup results are descriptive: class composition and length differ. '
              'Density is measured by a dictionary independently of manual sentiment.', '',
              '## Error examples', '',
              'The first 12 errors of the system with the highest observed macro-F1, ordered by ID. '
              'These examples are illustrative; error types have not been coded to estimate their prevalence.', '',
              '| Case | Human label | Prediction | Text |', '|---:|---|---|---|']
    best = max(metrics, key=lambda row: row['macro_f1'])
    pred = predictions[best['representation'], best['classifier']]
    errors = [(i, cid) for i, cid in enumerate(experiment['ids']) if y[i] != pred[i]]
    for i, cid in errors[:12]:
        text = experiment['test'][cid]['text'].replace('|', '\\|').replace('\n', ' ')[:230]
        lines.append(f"| {i + 1} | {y[i]} | {pred[i]} | {text} |")
    lines += ['', '[Full metrics and statistical tests](../PROJECT_CONTEXT.md#source-reports-final-report-md) · [All errors](tables/reviewed_errors.csv)', '']
    return '\n'.join(lines)


def main():
    import matplotlib
    matplotlib.use('Agg')
    experiment = load_experiment()
    result = export_analysis(experiment)
    best = result['best']
    summary = {key: value for key, value in result.items() if key not in ('errors',)}
    (TABLES / 'analysis_summary.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f"Best observed: {best['representation']} + {best['classifier']}, macro-F1={best['macro_f1']:.3f}")


if __name__ == '__main__':
    main()
