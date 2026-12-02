"""Label new comments using the model trained on the user's manual decisions.

The human_v2 holdout and its videos remain excluded. Generated labels are
automatic pseudo-labels and do not replace manual evaluation or its results.
"""

import argparse
import csv
import hashlib
import json
import os
import random
from collections import Counter
from importlib.metadata import version
from pathlib import Path

import numpy as np
from sklearn.metrics import accuracy_score, precision_recall_fscore_support

from src.eval.presentation import load_experiment
from src.features.representations import CLEAN, MANIFEST, FastTextDoc, TfidfChar
from src.models.run_cv import CLASSIFIERS
from src.preprocess.density import Density
from src.preprocess.textnorm import MIN_DENSITY_TOKENS, norm_key

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'data/labeled/expanded_10000'
LABELS = ('pos', 'neg', 'neu')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def select_candidates(rows, annotations, train_videos, test_videos, count, seed):
    if count < 1 or train_videos & test_videos:
        raise ValueError('Positive count and disjoint train/test videos are required')
    manual_texts = {norm_key(r['text']) for r in annotations.values()}
    seen, pool = set(), []
    for row in rows:
        cid = row['comment_id']
        if not cid or cid in seen:
            raise ValueError('Duplicate or empty IDs in the clean corpus')
        seen.add(cid)
        if (cid in annotations or row['video_id'] not in train_videos
                or norm_key(row['text']) in manual_texts):
            continue
        if not row['text'].strip():
            raise ValueError(f'Empty candidate text: {cid}')
        pool.append(row)
    if len(pool) < count:
        raise ValueError(f'Only {len(pool)} eligible new comments; requested {count}')
    # Stable under input row reordering. Sample without labels or model scores.
    pool.sort(key=lambda row: row['comment_id'])
    return random.Random(seed).sample(pool, count), len(pool)


def metrics(y, prediction):
    p, r, f, _ = precision_recall_fscore_support(y, prediction, labels=LABELS,
                                               average='macro', zero_division=0)
    return dict(n=len(y), accuracy=float(accuracy_score(y, prediction)),
                macro_precision=float(p), macro_recall=float(r), macro_f1=float(f))


def write_csv(path, rows, fields=None):
    temporary = path.with_suffix('.csv.tmp')
    with temporary.open('w', encoding='utf-8-sig', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=fields or list(rows[0]), extrasaction='ignore')
        writer.writeheader()
        writer.writerows(rows)
    temporary.replace(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--count', type=int, default=10000)
    parser.add_argument('--seed', type=int, default=2026)
    parser.add_argument('--out-dir', type=Path, default=OUT)
    args = parser.parse_args()
    if os.environ.get('PYTHONHASHSEED') != '2026':
        parser.error("Set PYTHONHASHSEED=2026 before launching Python to reproduce fastText")
    if args.count < 1:
        parser.error('--count must be positive')
    experiment = load_experiment('human_v2')
    train = list(experiment['train'].values())
    train_videos = {r['video_id'] for r in train}
    test_videos = set(experiment['videos'])
    with CLEAN.open(encoding='utf-8') as handle:
        clean = [json.loads(line) for line in handle if line.strip()]
    selected, eligible_n = select_candidates(clean, experiment['annotations'], train_videos,
                                             test_videos, args.count, args.seed)
    # Every saved artifact is bound to the full set of source files and code.
    paths = [*experiment['paths'], CLEAN, MANIFEST, Path(__file__),
             ROOT / 'src/features/representations.py', ROOT / 'src/models/run_cv.py']
    inputs = {p.relative_to(ROOT).as_posix(): sha(p) for p in paths}
    if (args.out_dir / 'run.json').exists():
        previous = json.loads((args.out_dir / 'run.json').read_text(encoding='utf-8'))
        if previous['inputs_sha256'] != inputs or previous['count'] != args.count or previous['seed'] != args.seed:
            raise ValueError('An expansion already exists with other inputs; use a new --out-dir')
        for name, digest in previous['outputs_sha256'].items():
            if sha(args.out_dir / name) != digest:
                raise ValueError(f'Existing expansion artifact changed: {name}')
        print(f'Existing {args.count} annotations verified; files preserved.', flush=True)
        return
    print(f'{eligible_n} eligible new comments on training videos; selected {len(selected)}.', flush=True)
    print('Training fastText + logistic regression on 735 manual targets...', flush=True)
    representation = FastTextDoc(training_videos=train_videos).fit()
    train_texts = [r['text'] for r in train]
    train_labels = [r['sentiment'] for r in train]
    model = CLASSIFIERS['logreg']().fit(representation.transform(train_texts), train_labels)
    test_texts = [experiment['test'][cid]['text'] for cid in experiment['ids']]
    test_features = representation.transform(test_texts)
    test_prediction = model.predict(test_features)
    if not np.array_equal(test_prediction, experiment['predictions']['fasttext', 'logreg']):
        raise ValueError('The refitted fastText model differs from the frozen human_v2 holdout predictions')
    validation = metrics(experiment['y'], test_prediction)
    print(f"Frozen holdout reproduced exactly: macro-F1={validation['macro_f1']:.3f}, "
          f"accuracy={validation['accuracy']:.3f}", flush=True)
    # A second representation is a diagnostic for disagreement, not a replacement label.
    diagnostic = TfidfChar().fit(train_texts)
    diagnostic_model = CLASSIFIERS['logreg']().fit(diagnostic.transform(train_texts), train_labels)
    diagnostic_test = diagnostic_model.predict(diagnostic.transform(test_texts))
    if not np.array_equal(diagnostic_test, experiment['predictions']['tfidf_char', 'logreg']):
        raise ValueError('The diagnostic TF-IDF model differs from its frozen holdout predictions')
    test_probabilities = model.predict_proba(test_features)
    confidence_checks = []
    for threshold in (.5, .6, .7, .8, .9):
        mask = test_probabilities.max(axis=1) >= threshold
        confidence_checks.append(dict(threshold=threshold, n=int(mask.sum()),
            accuracy=float(np.mean(test_prediction[mask] == experiment['y'][mask])) if mask.any() else None))
    model_id = 'human_v2_fasttext_logreg_' + inputs['data/labeled/human_v2/train.csv'][:12]
    density = Density.load()
    output = []
    for start in range(0, len(selected), 500):
        batch = selected[start:start + 500]
        texts = [r['text'] for r in batch]
        x = representation.transform(texts)
        predictions = model.predict(x)
        probabilities = model.predict_proba(x)
        alternates = diagnostic_model.predict(diagnostic.transform(texts))
        for row, prediction, probability, alternate in zip(batch, predictions, probabilities, alternates):
            ordered = sorted(probability, reverse=True)
            measured = density.measure(row['text'])
            probs = dict(zip(model.classes_, probability))
            low = ordered[0] < .6 or ordered[0] - ordered[1] < .15
            agree = prediction == alternate
            output.append(dict(comment_id=row['comment_id'], text=row['text'], sentiment=prediction,
                video_id=row['video_id'], n_tokens=int(row['n_tokens']),
                density=measured['density'], base_lang=measured['base_lang'],
                density_eligible=measured['counted'] >= MIN_DENSITY_TOKENS,
                kk_tokens=measured['kk'], ru_tokens=measured['ru'],
                label_source='automatic_model', annotator_id='', annotation_model=model_id,
                training_version='human_v2', evaluation_role='automatic_extension_only',
                exclusion_reason='', include_in_current_experiment=False,
                confidence=float(ordered[0]), probability_margin=float(ordered[0] - ordered[1]),
                **{f'prob_{label}': float(probs[label]) for label in LABELS},
                diagnostic_tfidf_label=alternate, models_agree=bool(agree),
                low_model_confidence=bool(low), suggested_review=bool(low or not agree or measured['counted'] == 0),
                text_sha256=hashlib.sha256(row['text'].encode('utf-8')).hexdigest()))
        print(f'Annotated {len(output)}/{len(selected)}', flush=True)
    if len({r['comment_id'] for r in output}) != args.count:
        raise ValueError('Incomplete or duplicate expanded annotations')
    args.out_dir.mkdir(parents=True, exist_ok=True)
    write_csv(args.out_dir / 'annotations.csv', output)
    manual = []
    for row in experiment['annotations'].values():
        manual.append(dict(row, annotation_model='', training_version='human_v2',
                           include_in_current_experiment=row['comment_id'] in experiment['corpus'],
                           text_sha256=hashlib.sha256(row['text'].encode('utf-8')).hexdigest()))
    fields = list(output[0]) + [key for key in manual[0] if key not in output[0]]
    write_csv(args.out_dir / 'combined_with_manual.csv', [*manual, *output], fields)
    # Copy only uncertainty metadata to avoid introducing a second editable annotation source.
    uncertain = [dict(comment_id=r['comment_id'], confidence=r['confidence'],
                      models_agree=r['models_agree'], low_model_confidence=r['low_model_confidence'])
                 for r in output if r['suggested_review']]
    if uncertain:
        write_csv(args.out_dir / 'review_priorities.csv', uncertain)
    run = dict(count=args.count, seed=args.seed, model_id=model_id,
        trained_manual_n=len(train), excluded_manual_ids=len(experiment['annotations']),
        eligible_pool_n=eligible_n, selected_videos=len({r['video_id'] for r in output}),
        excluded_test_videos=len(test_videos), holdout=validation,
        confidence_checks=confidence_checks, uncalibrated_probabilities=True,
        sentiment=dict(Counter(r['sentiment'] for r in output)),
        density=dict(Counter(r['density'] for r in output)),
        density_eligible_n=sum(r['density_eligible'] for r in output),
        model_agreement_n=sum(r['models_agree'] for r in output),
        low_confidence_n=sum(r['low_model_confidence'] for r in output),
        suggested_review_n=len(uncertain), inputs_sha256=inputs,
        outputs_sha256={p.name: sha(p) for p in args.out_dir.glob('*.csv')},
        packages={p: version(p) for p in ('numpy', 'scipy', 'scikit-learn', 'gensim')},
        selection='Uniform seeded sample, training videos only; excludes manual IDs and equivalent texts',
        purpose='Automatic pseudo-label extension, not human gold and not a new performance evaluation',
        representation='gensim FastText, dim=100, epochs=10, workers=1, seed=2026, training-video texts only',
        classifier='LogisticRegression(C=1, class_weight=balanced, max_iter=2000, random_state=2026)')
    (args.out_dir / 'run.json').write_text(json.dumps(run, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    # The original experiment is immutable throughout the expansion.
    for name, digest in inputs.items():
        if sha(ROOT / name) != digest:
            raise ValueError(f'Source changed during automatic annotation: {name}')
    print(json.dumps({key: run[key] for key in ('count', 'sentiment', 'model_agreement_n',
                                               'low_confidence_n', 'suggested_review_n')}, indent=2), flush=True)


if __name__ == '__main__':
    main()
