"""Import the completed blind queue and freeze a versioned human experiment."""

import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

from sklearn.metrics import cohen_kappa_score

from src.eval.folds import load_labeled, make_splits
from src.models.run_cv import validate_inputs
from src.preprocess.density import Density

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'data/labeled'
VERSION = DATA / 'human_v2'
MANUAL = ROOT / 'data/interim/manual_900.csv'
ORIGINAL = DATA / 'human_review/annotations.csv'
LABELS = ('pos', 'neg', 'neu', 'skip')


def index(rows):
    result = {row['comment_id']: row for row in rows}
    if len(result) != len(rows) or not result or '' in result:
        raise ValueError('Empty data or duplicate/empty comment IDs')
    return result


def combine(project, first, remaining):
    """Keep identifiers/text immutable; import only explicit manual decisions."""
    if first.keys() & remaining.keys() or first.keys() | remaining.keys() != project.keys():
        raise ValueError('The manual sources must cover the sample exactly once')
    result = []
    for cid, original in project.items():
        manual = first[cid] if cid in first else remaining[cid]
        label = manual.get('sentiment', '').strip().lower()
        if manual.get('text') != original['text']:
            raise ValueError(f'Manual text differs from sampled text: {cid}')
        if label not in LABELS:
            raise ValueError(f'Missing or invalid manual sentiment: {cid}')
        row = dict(original)
        excluded_scope = original.get('exclusion_reason') == 'existing_corpus_scope_exclusion'
        row.update(sentiment=label, label_source='human', annotator_id='reviewer_A',
                   annotation_model='', annotation_revision='', notes=manual.get('notes', ''),
                   manual_batch='initial_100' if cid in first else 'remaining_900',
                   exclusion_reason='human_skip' if label == 'skip' else
                                    ('existing_corpus_scope_exclusion' if excluded_scope else ''),
                   evaluation_role='excluded' if label == 'skip' or excluded_scope else 'pending_split')
        if not row['exclusion_reason'] and (row.get('density') not in ('mono', 'low', 'med', 'high')
                                           or not row.get('video_id')):
            raise ValueError(f'Missing metadata for usable manual comment: {cid}')
        result.append(row)
    return result


def write_csv(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix('.csv.tmp')
    with temporary.open('w', encoding='utf-8-sig', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(path)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--remaining', type=Path, default=MANUAL)
    args = parser.parse_args()
    project_path = DATA / 'project_annotations.csv'
    first, remaining = index(load_labeled(ORIGINAL)), index(load_labeled(args.remaining))
    if len(first) != 100 or len(remaining) != 900:
        raise ValueError('Expected the original 100 and completed 900 manual reviews')
    inputs = {'initial_100_sha256': sha(ORIGINAL), 'remaining_900_sha256': sha(args.remaining)}
    if (VERSION / 'experiment.json').exists():
        previous = json.loads((VERSION / 'experiment.json').read_text(encoding='utf-8'))
        if previous['manual_inputs'] != inputs:
            raise ValueError('Manual inputs changed; create a new experiment version instead of replacing v2')
        print('human_v2 already prepared with these exact manual inputs; frozen files preserved')
        return
    project = index(load_labeled(project_path))
    merged = combine(project, first, remaining)
    usable = [row for row in merged if not row['exclusion_reason']]
    # Select and freeze once, before running the new experiment or inspecting its scores.
    folds, test_ids = make_splits(usable, k=5, test_share=.25, seed=2026)
    split = dict(seed=2026, k=5, test_share=.25, n_labeled=len(usable),
                 folds=folds, test=test_ids, version='human_v2')
    validate_inputs(usable, split)
    test_set = set(test_ids)
    for row in merged:
        if not row['exclusion_reason']:
            row['evaluation_role'] = 'human_holdout' if row['comment_id'] in test_set else 'human_training'
    train = [row for row in merged if row['evaluation_role'] == 'human_training']
    test = [row for row in merged if row['evaluation_role'] == 'human_holdout']
    # Model inputs carry human labels only; teacher predictions remain in the provenance export.
    fields = ['comment_id', 'text', 'sentiment', 'density', 'base_lang', 'video_id',
              'n_tokens', 'sample', 'label_source', 'annotator_id', 'manual_batch',
              'evaluation_role', 'exclusion_reason', 'notes']
    clean = lambda rows: [{key: row[key] for key in fields} for row in rows]
    VERSION.mkdir(parents=True, exist_ok=True)
    backup = ROOT / 'reports/history/silver_v1'
    backup.mkdir(parents=True, exist_ok=True)
    (backup / 'project_annotations_before_manual.csv').write_bytes(project_path.read_bytes())
    # Preserve all presentation artifacts from the previous experiment as versioned history.
    for folder in ['reports/figures', 'reports/tables', 'notebooks']:
        source = ROOT / folder
        for path in source.glob('*'):
            if path.is_file():
                target = backup / folder / path.name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(path.read_bytes())
    for name in ['README.md', 'PROJECT_PLAN.md', 'reports/final_report.md',
                 'reports/annotation_completion.md', 'reports/plan_audit.md',
                 'reports/defense_notes.md']:
        path = ROOT / name
        if path.exists():
            target = backup / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(path.read_bytes())
    write_csv(VERSION / 'annotations.csv', clean(merged))
    write_csv(VERSION / 'corpus.csv', clean(usable))
    write_csv(VERSION / 'train.csv', clean(train))
    write_csv(VERSION / 'holdout.csv', clean(test))
    (VERSION / 'folds.json').write_text(json.dumps(split, indent=2) + '\n', encoding='utf-8')
    density = Density.load()
    counts = []
    for row in merged:
        measured = density.measure(row['text'])
        counts.append(dict(comment_id=row['comment_id'], kk_tokens=measured['kk'], ru_tokens=measured['ru']))
    write_csv(VERSION / 'density_word_counts.csv', counts)
    write_csv(project_path, merged)
    teacher_ids = [r for r in merged if r['sentiment'] != 'skip']
    matches = sum(r['sentiment'] == r['model_sentiment'] for r in teacher_ids)
    summary = dict(version='human_v2', protocol='human_v2', total=len(merged),
                   usable=len(usable), skipped=sum(r['sentiment'] == 'skip' for r in merged),
                   scope_excluded=sum(r['exclusion_reason'] == 'existing_corpus_scope_exclusion' for r in merged),
                   sentiments=dict(Counter(r['sentiment'] for r in merged)),
                   train_n=len(train), test_n=len(test),
                   train_videos=len({r['video_id'] for r in train}), test_videos=len({r['video_id'] for r in test}),
                   manual_inputs=inputs,
                   teacher_n=len(teacher_ids), teacher_matches=matches,
                   teacher_agreement=matches / len(teacher_ids),
                   teacher_kappa=float(cohen_kappa_score([r['sentiment'] for r in teacher_ids],
                                                       [r['model_sentiment'] for r in teacher_ids])),
                   selection='200 seeded grouped candidates; sentiment x density balance, no model scores',
                   inference_scope='Retrospective exploratory comparison; labels by one human, model choices from earlier experiments')
    summary['files_sha256'] = {p.name: sha(p) for p in VERSION.glob('*') if p.is_file()}
    (VERSION / 'experiment.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
