"""Publish complete project annotations while preserving the human reference set."""

import argparse
import csv
import hashlib
import json
import math
from collections import Counter
from pathlib import Path

from sklearn.metrics import cohen_kappa_score

from src.annotate.xlmr_silver import MODEL, MODEL_REVISION, OUT as PREVIOUS
from src.eval.corpus_audit import BATCHES, MANIFEST, load_sheets
from src.eval.folds import load_labeled

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'data/labeled'
HUMAN = DATA / 'human_review/annotations.csv'
LABELS = ('pos', 'neg', 'neu')


def index(rows):
    result = {r['comment_id']: r for r in rows}
    if len(result) != len(rows) or not result or '' in result:
        raise ValueError('Empty input or duplicate/empty comment IDs')
    return result


def assemble(sheets, manifest, predictions, human, training, previously_usable):
    """Validate alignment and merge labels without changing the frozen experiment."""
    if sheets.keys() != manifest.keys() or predictions.keys() != manifest.keys():
        raise ValueError('Predictions and sheets must exactly cover the sampled manifest')
    if not human.keys() <= sheets.keys() or not training.keys() <= sheets.keys():
        raise ValueError('Human/training comments are missing from the sample')
    human_videos = {manifest[cid]['video_id'] for cid in human}
    if any(manifest[cid]['video_id'] in human_videos for cid in training):
        raise ValueError('Frozen training videos intersect the human reference set')
    result = []
    for cid, meta in manifest.items():
        row, prediction = sheets[cid], predictions[cid]
        if prediction['model'] != MODEL or prediction.get('revision') != MODEL_REVISION:
            raise ValueError(f'Unexpected model or revision for {cid}')
        if prediction['text_sha256'] != hashlib.sha256(row['text'].encode('utf-8')).hexdigest():
            raise ValueError(f'Prediction text hash differs for {cid}')
        probabilities = prediction['probabilities']
        if (set(probabilities) != set(LABELS)
                or any(not math.isfinite(p) or not 0 <= p <= 1 for p in probabilities.values())
                or abs(sum(probabilities.values()) - 1) > .00001
                or prediction['label'] != max(probabilities, key=probabilities.get)):
            raise ValueError(f'Invalid prediction probabilities/label for {cid}')
        reference = human.get(cid)
        if reference is not None and (
                reference['text'] != row['text'] or reference['sentiment'] not in (*LABELS, 'skip')
                or reference.get('label_source') != 'human'):
            raise ValueError(f'Invalid human reference for {cid}')
        sentiment = reference['sentiment'] if reference is not None else prediction['label']
        if sentiment == 'skip':
            role, reason = 'excluded', 'human_skip'
        elif cid not in previously_usable and reference is None:
            role, reason = 'excluded', 'existing_corpus_scope_exclusion'
        elif reference is not None:
            role, reason = 'human_holdout', ''
        elif cid in training:
            role, reason = 'frozen_training', ''
        else:
            role, reason = 'outside_frozen_training', ''
        if role != 'excluded' and (row['density'] not in ('mono', 'low', 'med', 'high')
                                   or row['base_lang'] not in ('kk', 'ru')):
            raise ValueError(f'Missing density/language for a usable comment: {cid}')
        sorted_probs = sorted(probabilities.values(), reverse=True)
        result.append(dict(
            comment_id=cid, text=row['text'], sentiment=sentiment,
            density=row['density'], base_lang=row['base_lang'],
            video_id=meta['video_id'], n_tokens=meta['n_tokens'], sample=meta['sample'],
            label_source='human' if reference is not None else 'automatic_model',
            annotator_id=reference.get('annotator_id', 'reviewer_A') if reference is not None else '',
            annotation_model='' if reference is not None else MODEL,
            annotation_revision='' if reference is not None else MODEL_REVISION,
            model_sentiment=prediction['label'], model_confidence=sorted_probs[0],
            low_confidence=sorted_probs[0] < .6 or sorted_probs[0] - sorted_probs[1] < .15,
            evaluation_role=role, exclusion_reason=reason,
            notes=reference.get('notes', '') if reference is not None else '',
        ))
    return result


def read_predictions(path):
    return index([json.loads(line) for line in path.read_text(encoding='utf-8').splitlines() if line.strip()])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--predictions', type=Path, required=True)
    parser.add_argument('--out', type=Path, default=DATA / 'project_annotations.csv')
    parser.add_argument('--report', type=Path, default=ROOT / 'reports/annotation_completion.md')
    args = parser.parse_args()
    active = DATA / 'active_experiment.json'
    if active.exists() and json.loads(active.read_text(encoding='utf-8'))['version'] in ('human_v2', 'reviewed_v3'):
        raise SystemExit('The human corpus is complete. Automatic finalization is historical and '
                         'must not replace human_v2. Use python -m src import-manual for manual inputs.')
    sheets, issues = load_sheets(sorted(p for p in BATCHES.glob('*.csv')
                                       if p.stem.startswith(('natural_', 'enriched_'))))
    if issues:
        raise ValueError(f'Annotation sheet issues: {issues}')
    sheets = {cid: value[0] for cid, value in sheets.items()}
    manifest = index([r for r in load_labeled(MANIFEST) if r['sample'] != 'retest'])
    predictions = read_predictions(args.predictions)
    human = index(load_labeled(HUMAN))
    training = index(load_labeled(DATA / 'corpus_silver_train.csv'))
    usable = index(load_labeled(DATA / 'corpus_silver.csv'))
    rows = assemble(sheets, manifest, predictions, human, training, usable)
    manual_ids = [cid for cid, row in human.items() if row['sentiment'] in LABELS]
    y = [human[cid]['sentiment'] for cid in manual_ids]
    predicted = [predictions[cid]['label'] for cid in manual_ids]
    matches = sum(a == b for a, b in zip(y, predicted))
    summary = dict(total=len(rows), label_sources=dict(Counter(r['label_source'] for r in rows)),
                   sentiment=dict(Counter(r['sentiment'] for r in rows)),
                   roles=dict(Counter(r['evaluation_role'] for r in rows)),
                   low_confidence_automatic=sum(r['low_confidence'] for r in rows if r['label_source'] == 'automatic_model'),
                   reference_n=len(y), reference_matches=matches,
                   reference_agreement=matches / len(y),
                   reference_kappa=float(cohen_kappa_score(y, predicted, labels=LABELS)),
                   model=MODEL, revision=MODEL_REVISION)
    if PREVIOUS.exists():
        previous = read_predictions(PREVIOUS)
        if previous.keys() != predictions.keys():
            raise ValueError('New run covers different comments from the previous run')
        summary['rerun_matches'] = sum(previous[cid]['label'] == p['label'] for cid, p in predictions.items())
    args.out.parent.mkdir(parents=True, exist_ok=True)
    temporary = args.out.with_suffix('.csv.tmp')
    with temporary.open('w', encoding='utf-8-sig', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(args.out)
    public_predictions = DATA / 'annotation_predictions.jsonl'
    public_predictions.write_text(''.join(json.dumps(p, ensure_ascii=False) + '\n'
                                          for p in predictions.values()), encoding='utf-8')
    summary_path = ROOT / 'reports/tables/annotation_summary.json'
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    roles = summary['roles']
    report = [
        '# Project Sample Annotation Completed', '', '1 December 2026', '',
        'The agreed method permits automatic annotation without a second human annotator. '
        'The supplied 100 human decisions remain an independent reference. '
        'The complete corpus is not described as manually annotated.', '',
        f"All {len(rows)} comments have a final decision: "
        f"{summary['label_sources'].get('human', 0)} human and "
        f"{summary['label_sources'].get('automatic_model', 0)} automatic.", '',
        '| Label | Comments |', '|---|---:|',
        *[f"| {label} | {summary['sentiment'].get(label, 0)} |" for label in (*LABELS, 'skip')], '',
        '## Label sources and experiment partitions', '',
        f"- Human holdout: {roles.get('human_holdout', 0)} usable decisions; "
        f"{sum(r['exclusion_reason'] == 'human_skip' for r in rows)} human skips.",
        f"- Frozen training data: {roles.get('frozen_training', 0)} rows, unchanged.",
        f"- Outside frozen training: {roles.get('outside_frozen_training', 0)} rows. "
        'They are not added automatically because some belong to held-out videos.',
        f"- Pre-existing scope exclusions: "
        f"{sum(r['exclusion_reason'] == 'existing_corpus_scope_exclusion' for r in rows)}; preserved.", '',
        f"The automatic model agreed with {matches} of {len(y)} usable human decisions "
        f"({matches / len(y):.1%}; kappa = {summary['reference_kappa']:.3f}). "
        'This measures model–human agreement. Predictions do not replace human answers.', '',
        f"Low model confidence is flagged for {summary['low_confidence_automatic']} automatic rows: "
        'maximum probability < 0.60 or a gap < 0.15 between the two highest probabilities. '
        'This is a diagnostic flag; it neither excludes rows nor requires a second annotator.', '',
        f"Pinned model: `{MODEL}`, revision `{MODEL_REVISION}`. "
        'Automatic decisions retain probabilities and the source-text SHA-256.', '',
        f"Labels matching the earlier automatic run: {summary.get('rerun_matches', 'not checked')}/{len(rows)}.", '',
        '## Files', '',
        '- [Complete final annotation](../data/labeled/project_annotations.csv).',
        '- [Automatic model outputs](../data/labeled/annotation_predictions.jsonl).',
        '- [Machine-readable summary](tables/annotation_summary.json).', '',
        'The eight-system evaluation tables and the 96-row human holdout are unchanged. '
        'Exporting these annotations is not a new model experiment.', '',
        '```powershell',
        "python -m src.annotate.finalize --predictions data/labeled/annotation_predictions.jsonl", '```', '',
    ]
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text('\n'.join(report), encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(args.out)


if __name__ == '__main__':
    main()
