"""Predict sentiment and produce Dilnaz's code-switch screening label."""

import argparse
import json
from pathlib import Path

from partner.src.heuristic_annotate import annotate
from src.eval.folds import load_labeled
from src.features.representations import TfidfWord
from src.models.run_cv import CLASSIFIERS
from src.preprocess.textnorm import anonymize, collapse_repeats, utf8_stdout


ROOT = Path(__file__).resolve().parents[2]
TRAIN = ROOT / 'data/labeled/reviewed_v3/train.csv'


def predict(comment):
    text = collapse_repeats(anonymize(comment))
    if not text:
        raise ValueError('Comment is empty')
    rows = load_labeled(TRAIN)
    vectorizer = TfidfWord().fit([row['text'] for row in rows])
    classifier = CLASSIFIERS['logreg']().fit(
        vectorizer.transform([row['text'] for row in rows]),
        [row['sentiment'] for row in rows],
    )
    sentiment = str(classifier.predict(vectorizer.transform([text]))[0])
    detection = annotate(text)
    return {
        'sentiment': sentiment,
        'code_switch': detection['code_switch'],
        'code_switch_confidence': detection['annotation_confidence'],
        'code_switch_method': 'Dilnaz heuristic screening',
    }


def main():
    utf8_stdout()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('comment')
    args = parser.parse_args()
    print(json.dumps(predict(args.comment), ensure_ascii=False))


if __name__ == '__main__':
    main()
