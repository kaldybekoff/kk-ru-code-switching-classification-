"""Protect completed human annotations and the new versioned experiment."""

import unittest
import hashlib
import json
import tempfile
from pathlib import Path
from copy import deepcopy
from unittest.mock import patch

from src.annotate.import_manual import combine, index
from src.eval import presentation


class ManualImportTests(unittest.TestCase):
    def setUp(self):
        self.project = {cid: dict(comment_id=cid, text=cid, sentiment='neu',
                                 density='mono', video_id=cid, exclusion_reason='')
                        for cid in ('first', 'remaining')}
        self.first = {'first': dict(text='first', sentiment='pos')}
        self.remaining = {'remaining': dict(text='remaining', sentiment='neg')}

    def test_import_uses_manual_labels_and_sources_for_both_batches(self):
        rows = combine(self.project, self.first, self.remaining)
        self.assertEqual([r['sentiment'] for r in rows], ['pos', 'neg'])
        self.assertEqual([r['label_source'] for r in rows], ['human', 'human'])
        self.assertEqual([r['manual_batch'] for r in rows], ['initial_100', 'remaining_900'])

    def test_incomplete_queue_or_changed_text_is_rejected(self):
        remaining = deepcopy(self.remaining)
        remaining['remaining']['sentiment'] = ''
        with self.assertRaisesRegex(ValueError, 'Missing or invalid'):
            combine(self.project, self.first, remaining)
        remaining['remaining'].update(sentiment='neg', text='edited')
        with self.assertRaisesRegex(ValueError, 'text differs'):
            combine(self.project, self.first, remaining)

    def test_skip_and_existing_scope_exclusion_are_preserved(self):
        self.remaining['remaining']['sentiment'] = 'skip'
        row = combine(self.project, self.first, self.remaining)[1]
        self.assertEqual((row['evaluation_role'], row['exclusion_reason']), ('excluded', 'human_skip'))
        self.remaining['remaining']['sentiment'] = 'neg'
        self.project['remaining']['exclusion_reason'] = 'existing_corpus_scope_exclusion'
        row = combine(self.project, self.first, self.remaining)[1]
        self.assertEqual(row['exclusion_reason'], 'existing_corpus_scope_exclusion')

    def test_duplicate_or_incomplete_id_coverage_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'exactly once'):
            combine(self.project, self.first, self.first)
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            index([dict(comment_id='x'), dict(comment_id='x')])

    def test_current_experiment_uses_all_manual_decisions_and_disjoint_videos(self):
        experiment = presentation.load_experiment('human_v2')
        self.assertEqual((len(experiment['annotations']), len(experiment['corpus']),
                          len(experiment['train']), len(experiment['test'])), (1000, 980, 735, 245))
        self.assertTrue(all(r['label_source'] == 'human' for r in experiment['annotations'].values()))
        self.assertFalse({r['video_id'] for r in experiment['train'].values()} &
                         {r['video_id'] for r in experiment['test'].values()})
        self.assertEqual(len(experiment['predictions']), 8)
        self.assertEqual(len(experiment['cv_y']), 735)

    def test_current_manual_inputs_match_the_completed_queue(self):
        directory = presentation.DATA / 'human_v2'
        metadata = json.loads((directory / 'experiment.json').read_text(encoding='utf-8'))
        queue = presentation.ROOT / 'data/interim/manual_900.csv'
        if not queue.exists():
            self.skipTest('The private working queue is local; its recorded hash remains in experiment.json')
        self.assertEqual(hashlib.sha256(queue.read_bytes()).hexdigest(),
                         metadata['manual_inputs']['remaining_900_sha256'])

    def test_frozen_manual_file_change_is_rejected_before_scoring(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp) / 'human_v2'
            directory.mkdir()
            source = presentation.DATA / 'human_v2'
            for path in source.glob('*'):
                if path.is_file():
                    (directory / path.name).write_bytes(path.read_bytes())
            path = directory / 'holdout.csv'
            path.write_bytes(path.read_bytes() + b'\n')
            with patch.object(presentation, 'DATA', Path(temp)):
                with self.assertRaisesRegex(ValueError, 'Frozen human experiment input changed'):
                    presentation.load_experiment('human_v2')
