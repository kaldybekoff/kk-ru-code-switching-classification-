"""Protect label provenance and the paired presentation comparison."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np

from src.eval import presentation
from src.eval.sprint5 import CLFS, REPS, paired_tests


class PresentationTests(unittest.TestCase):
    def test_manual_test_and_metrics_match_published_artifacts(self):
        experiment = presentation.load_legacy_experiment()
        self.assertEqual((len(experiment['y']), len(set(experiment['videos']))), (96, 74))
        best = max(presentation.metric_rows(experiment), key=lambda row: row['macro_f1'])
        self.assertEqual((best['representation'], best['classifier']), ('tfidf_char', 'logreg'))
        self.assertAlmostEqual(best['macro_f1'], .5639565113249324)
        self.assertEqual(best['accuracy'], 57 / 96)

    def test_manual_annotation_changes_invalidate_saved_holdout(self):
        with tempfile.TemporaryDirectory() as temp:
            human = Path(temp)
            original = presentation.HUMAN
            for name in ['annotations.csv', 'holdout.csv', 'predictions.csv']:
                (human / name).write_bytes((original / name).read_bytes())
            text = (human / 'annotations.csv').read_text(encoding='utf-8-sig')
            (human / 'annotations.csv').write_text(text.replace(',pos,', ',neg,', 1), encoding='utf-8-sig')
            with patch.object(presentation, 'HUMAN', human):
                with self.assertRaisesRegex(ValueError, 'annotation differs'):
                    presentation.load_legacy_experiment()

    def test_structured_tests_preserve_family_and_identical_predictions(self):
        y = np.array(['pos', 'neg', 'neu', 'pos', 'neg', 'neu'])
        videos = np.array(['a', 'a', 'b', 'c', 'c', 'd'])
        predictions = {(rep, clf): y.copy() for rep in REPS for clf in CLFS}
        tests = paired_tests(y, videos, predictions, draws=100, seed=2026)
        self.assertEqual(len(tests), 16)
        self.assertTrue(all((r['delta'], r['ci_low'], r['ci_high'], r['p_holm'])
                            == (0, 0, 0, 1) for r in tests))
