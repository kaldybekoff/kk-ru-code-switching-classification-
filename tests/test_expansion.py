"""Keep automatic corpus growth separate from manual data and held-out videos."""

import unittest

from src.annotate.expand import select_candidates


class ExpansionTests(unittest.TestCase):
    def setUp(self):
        self.manual = {'manual': {'text': 'Existing example'}}
        self.rows = [
            dict(comment_id='manual', video_id='train', text='Existing example'),
            dict(comment_id='copy', video_id='train', text='EXISTING EXAMPLE!!!'),
            dict(comment_id='heldout', video_id='test', text='Never train here'),
            *[dict(comment_id=f'new-{i}', video_id='train', text=f'Fresh comment {i}') for i in range(10)],
        ]

    def test_sample_excludes_manual_ids_equivalent_text_and_test_videos(self):
        selected, eligible = select_candidates(self.rows, self.manual, {'train'}, {'test'}, 5, 2026)
        self.assertEqual(eligible, 10)
        self.assertEqual(len({r['comment_id'] for r in selected}), 5)
        self.assertTrue(all(r['comment_id'].startswith('new-') and r['video_id'] == 'train'
                            for r in selected))

    def test_sampling_is_stable_when_input_order_changes(self):
        first, _ = select_candidates(self.rows, self.manual, {'train'}, {'test'}, 5, 2026)
        second, _ = select_candidates(list(reversed(self.rows)), self.manual, {'train'}, {'test'}, 5, 2026)
        self.assertEqual(first, second)

    def test_insufficient_pool_or_overlapping_videos_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Only 10'):
            select_candidates(self.rows, self.manual, {'train'}, {'test'}, 11, 2026)
        with self.assertRaisesRegex(ValueError, 'disjoint'):
            select_candidates(self.rows, self.manual, {'train'}, {'train'}, 1, 2026)

    def test_duplicate_corpus_ids_are_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            select_candidates(self.rows + [self.rows[0]], self.manual, {'train'}, {'test'}, 5, 2026)
