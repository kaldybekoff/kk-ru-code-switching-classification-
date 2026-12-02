"""Ensure automated completion preserves manual labels and evaluation boundaries."""

import hashlib
import unittest
from copy import deepcopy

from src.annotate.finalize import MODEL, MODEL_REVISION, assemble


class AnnotationTests(unittest.TestCase):
    def setUp(self):
        self.sheets = {cid: dict(text=text, density='mono', base_lang='ru')
                       for cid, text in [('human', 'Manual reference'), ('auto', 'Automatic text')]}
        self.manifest = {cid: dict(video_id=cid, n_tokens='2', sample='natural') for cid in self.sheets}
        self.predictions = {cid: dict(model=MODEL, revision=MODEL_REVISION, label='neu',
                                     probabilities=dict(pos=.1, neg=.2, neu=.7),
                                     text_sha256=hashlib.sha256(row['text'].encode()).hexdigest())
                            for cid, row in self.sheets.items()}
        self.human = {'human': dict(text='Manual reference', sentiment='pos', label_source='human',
                                   annotator_id='reviewer_A')}

    def run_merge(self, **changes):
        options = dict(sheets=self.sheets, manifest=self.manifest, predictions=self.predictions,
                       human=self.human, training={'auto': {}}, previously_usable=self.sheets)
        return assemble(**{**options, **changes})

    def test_manual_label_wins_without_relabeling_automatic_rows(self):
        human, auto = self.run_merge()
        self.assertEqual((human['sentiment'], human['label_source'], human['model_sentiment']),
                         ('pos', 'human', 'neu'))
        self.assertEqual(human['evaluation_role'], 'human_holdout')
        self.assertEqual((auto['sentiment'], auto['label_source'], auto['evaluation_role']),
                         ('neu', 'automatic_model', 'frozen_training'))

    def test_manual_skip_is_never_replaced_by_model_prediction(self):
        human = deepcopy(self.human)
        human['human']['sentiment'] = 'skip'
        result = self.run_merge(human=human)[0]
        self.assertEqual((result['sentiment'], result['evaluation_role'], result['exclusion_reason']),
                         ('skip', 'excluded', 'human_skip'))

    def test_stale_prediction_or_incomplete_coverage_is_rejected(self):
        predictions = deepcopy(self.predictions)
        predictions['auto']['text_sha256'] = 'stale'
        with self.assertRaisesRegex(ValueError, 'text hash'):
            self.run_merge(predictions=predictions)
        with self.assertRaisesRegex(ValueError, 'exactly cover'):
            self.run_merge(predictions={'human': self.predictions['human']})

    def test_training_cannot_reuse_a_human_reference_video(self):
        manifest = deepcopy(self.manifest)
        manifest['auto']['video_id'] = 'human'
        with self.assertRaisesRegex(ValueError, 'intersect'):
            self.run_merge(manifest=manifest)

    def test_missing_language_is_allowed_only_for_excluded_rows(self):
        sheets = deepcopy(self.sheets)
        sheets['auto']['base_lang'] = ''
        with self.assertRaisesRegex(ValueError, 'Missing density/language'):
            self.run_merge(sheets=sheets)
        rows = self.run_merge(sheets=sheets, previously_usable={'human': {}})
        self.assertEqual(rows[1]['evaluation_role'], 'excluded')
