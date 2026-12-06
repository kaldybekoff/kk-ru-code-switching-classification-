"""Summarize sentiment errors by Dilnaz's preliminary code-switch screen."""

import csv
import json
from collections import defaultdict
from pathlib import Path

from partner.src.heuristic_annotate import annotate
from sklearn.metrics import accuracy_score, f1_score


ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'data/labeled/reviewed_v3'
OUT = ROOT / 'presentation/combined_analysis.json'
LABELS = ['neg', 'neu', 'pos']


def read(path):
    with path.open(encoding='utf-8-sig', newline='') as handle:
        return list(csv.DictReader(handle))


def main():
    holdout = {row['comment_id']: row for row in read(DATA / 'holdout.csv')}
    predictions = {
        row['comment_id']: row['pred']
        for row in read(DATA / 'predictions.csv')
        if row['representation'] == 'tfidf_word' and row['classifier'] == 'logreg'
    }
    if holdout.keys() != predictions.keys():
        raise ValueError('Holdout and predictions have different comment IDs')
    groups = defaultdict(list)
    for cid, row in holdout.items():
        screen = annotate(row['text'])['code_switch']
        groups[screen].append((row['sentiment'], predictions[cid]))
    results = []
    for screen, pairs in sorted(groups.items()):
        gold, pred = zip(*pairs)
        results.append({
            'code_switch_screen': screen,
            'n': len(pairs),
            'sentiment_accuracy': round(accuracy_score(gold, pred), 3),
            'sentiment_macro_f1': round(f1_score(gold, pred, labels=LABELS, average='macro', zero_division=0), 3),
        })
    summary = {
        'scope': '245-comment video-disjoint sentiment holdout',
        'sentiment_model': 'word TF-IDF + logistic regression',
        'code_switch_method': 'Dilnaz heuristic pre-annotation; not validated gold labels',
        'groups': results,
    }
    OUT.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == '__main__':
    main()
