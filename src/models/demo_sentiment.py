"""Run the character TF-IDF + logistic-regression demonstration."""

import argparse
from pathlib import Path

from src.eval.folds import load_labeled
from src.features.representations import TfidfChar
from src.models.run_cv import CLASSIFIERS
from src.preprocess.textnorm import anonymize, collapse_repeats, utf8_stdout

TRAIN = Path(__file__).resolve().parents[2] / 'data/labeled/reviewed_v3/train.csv'


def main():
    utf8_stdout()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("comment", help="comment text, quoted in the shell")
    args = parser.parse_args()
    text = collapse_repeats(anonymize(args.comment))
    if not text:
        parser.error("the comment is empty")
    train = load_labeled(TRAIN)
    train_texts = [row["text"] for row in train]
    vectorizer = TfidfChar().fit(train_texts)
    classifier = CLASSIFIERS["logreg"]()
    classifier.fit(vectorizer.transform(train_texts),
                   [row["sentiment"] for row in train])
    prediction = classifier.predict(vectorizer.transform([text]))[0]
    print({"pos": "Positive", "neg": "Negative", "neu": "Neutral"}[prediction])


if __name__ == "__main__":
    main()
