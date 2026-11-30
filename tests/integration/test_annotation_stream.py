"""Streaming annotation reader (moved from test_hpc_campaign.py, archived on 26 November 2026)."""
import io
import unittest

from annotation_stream import iter_annotations


class AnnotationStreamTests(unittest.TestCase):
    def test_streaming_annotations_and_truncated_input(self):
        self.assertEqual(list(iter_annotations(io.StringIO('{"video_annotations":[{"x":1},{"x":2}]}'))),[{'x':1},{'x':2}])
        with self.assertRaises(ValueError):list(iter_annotations(io.StringIO('{"video_annotations":[{"x":')))


if __name__=='__main__':unittest.main()
