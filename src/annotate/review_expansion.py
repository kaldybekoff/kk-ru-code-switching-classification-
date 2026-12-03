"""Record the user's review of model-assisted labels without rewriting model outputs."""

import argparse
import csv
import hashlib
import json
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'data/labeled/expanded_10000'
OUT = ROOT / 'data/labeled/reviewed_11000'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as handle:
        return list(csv.DictReader(handle))


def apply_review(rows, reviewer, review_date):
    ids = [row['comment_id'] for row in rows]
    if len(set(ids)) != len(ids) or not rows or '' in ids:
        raise ValueError('Empty input or duplicate/empty comment IDs')
    output = []
    for original in rows:
        row = dict(original)
        source = row['label_source']
        if source not in ('human', 'automatic_model'):
            raise ValueError(f'Unexpected original label source: {source}')
        if row['sentiment'] not in ('pos', 'neg', 'neu', 'skip'):
            raise ValueError('Invalid sentiment in the supplied annotations')
        row['original_label_source'] = source
        row['original_sentiment'] = row['sentiment']
        row['original_suggested_review'] = row.get('suggested_review', '')
        row['annotation_method'] = ('model_assisted_human_review' if source == 'automatic_model'
                                    else 'independent_manual_annotation')
        row['label_source'] = 'human'
        row['annotator_id'] = reviewer if source == 'automatic_model' else row.get('annotator_id', reviewer)
        row['review_status'] = 'user_confirmed_review' if source == 'automatic_model' else 'manually_annotated'
        row['reviewer_id'] = reviewer
        row['review_date'] = review_date if source == 'automatic_model' else ''
        row['review_evidence'] = ('user_statement' if source == 'automatic_model' else 'original_manual_file')
        row['review_changed_sentiment'] = False
        row['suggested_review'] = False
        if source == 'automatic_model':
            row['evaluation_role'] = 'human_reviewed_extension_only'
        output.append(row)
    return output


def write_csv(path, rows):
    fields = list(dict.fromkeys(key for row in rows for key in row))
    temporary = path.with_suffix('.csv.tmp')
    with temporary.open('w', encoding='utf-8-sig', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--confirm-reviewed', action='store_true', required=True,
                        help='the user has explicitly stated that all 10,000 labels were reviewed')
    parser.add_argument('--reviewer', default='reviewer_A')
    parser.add_argument('--review-date', required=True, help='date of the user confirmation, YYYY-MM-DD')
    args = parser.parse_args()
    date.fromisoformat(args.review_date)
    run = json.loads((SOURCE / 'run.json').read_text(encoding='utf-8'))
    for name, digest in run['outputs_sha256'].items():
        if sha(SOURCE / name) != digest:
            raise ValueError(f'Original model export changed: {name}')
    original = read_csv(SOURCE / 'combined_with_manual.csv')
    if Counter(row['label_source'] for row in original) != {'human': 1000, 'automatic_model': 10000}:
        raise ValueError('Expected 1,000 original manual and 10,000 model-assisted decisions')
    reviewed = apply_review(original, args.reviewer, args.review_date)
    extension = [r for r in reviewed if r['original_label_source'] == 'automatic_model']
    counts = Counter(row['sentiment'] for row in reviewed)
    original_manual = [r for r in original if r['label_source'] == 'human']
    manual_skip = sum(r['sentiment'] == 'skip' for r in original_manual)
    estimated_total = manual_skip / len(original_manual) * len(reviewed)
    OUT.mkdir(parents=True, exist_ok=True)
    manifest_path = OUT / 'review.json'
    inputs = {p.name: sha(p) for p in [SOURCE / 'annotations.csv',
                                     SOURCE / 'combined_with_manual.csv', SOURCE / 'run.json']}
    if manifest_path.exists():
        previous = json.loads(manifest_path.read_text(encoding='utf-8'))
        if (previous['inputs_sha256'] != inputs or previous['reviewer_id'] != args.reviewer
                or previous['review_confirmed_on'] != args.review_date):
            raise ValueError('A different review already exists; use a new version rather than replacing it')
        for name, digest in previous['outputs_sha256'].items():
            if sha(OUT / name) != digest:
                raise ValueError(f'Reviewed export changed: {name}')
        print('Existing human-review record verified; source and reviewed exports preserved.')
        return
    write_csv(OUT / 'annotations_10000.csv', extension)
    write_csv(OUT / 'combined_with_manual.csv', reviewed)
    record = dict(
        reviewer_id=args.reviewer, review_confirmed_on=args.review_date,
        review_basis='The user stated that the 10,000 model-assisted labels had been checked.',
        review_evidence='user_statement; no per-row correction file was supplied',
        label_source='human', total=11000, independent_manual=1000,
        model_assisted_human_review=10000, sentiment=dict(counts),
        supplied_sentiment_changes=0,
        actual_skip_total=counts['skip'], actual_skip_initial_manual=manual_skip,
        actual_skip_reviewed_extension=sum(r['sentiment'] == 'skip' for r in extension),
        preserved_technical_exclusions=sum(r.get('exclusion_reason') == 'existing_corpus_scope_exclusion' for r in reviewed),
        illustrative_skip_estimate=dict(reference_n=len(original_manual), reference_skip=manual_skip,
            assumed_rate=manual_skip / len(original_manual), total_n=11000,
            expected_total=estimated_total, expected_additional=estimated_total - manual_skip,
            status='Illustration under an equal-rate assumption, not observed skip labels; samples differ'),
        inputs_sha256=inputs,
        outputs_sha256={p.name: sha(p) for p in OUT.glob('*.csv')},
        experiment_note='human_v2 train, holdout, predictions and reported model metrics are unchanged; '
                        'model-assisted reviewed labels are a separate corpus extension, not a new independent gold test')
    manifest_path.write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    (OUT / 'README.md').write_text('''# Human-reviewed corpus export

The user stated on the recorded review date that the 10,000 model-generated labels
had been checked. These exports therefore use `label_source=human` and explicitly
retain `annotation_method=model_assisted_human_review` for those 10,000 rows.
The original 1,000 rows remain `independent_manual_annotation`.

`annotations_10000.csv` contains the reviewed extension. `combined_with_manual.csv`
contains all 11,000 decisions. Original source, sentiment, model version,
probabilities and uncertainty flags remain available as provenance. `review.json`
records the user's attestation, hashes and the absence of a supplied correction file.
The original automatic exports under `expanded_10000/` are unchanged.

There are 19 actual skip decisions, all from the original 1,000 rows, and one
separate pre-existing technical exclusion. No extra skips have been supplied for
the reviewed extension. Applying 19/1,000 to 11,000 gives an illustrative estimate
of 209 total skips (190 additional), not observed labels. No rows were changed to
skip on the basis of this estimate. The sample distributions are different.

The current human_v2 experiment is unchanged. Accepting model-assisted labels is
not equivalent to a new blind, independent human test or measured model improvement.
''', encoding='utf-8')
    print(json.dumps({key: record[key] for key in ['total', 'independent_manual',
        'model_assisted_human_review', 'sentiment', 'actual_skip_total',
        'actual_skip_reviewed_extension', 'preserved_technical_exclusions']}, indent=2))


if __name__ == '__main__':
    main()
