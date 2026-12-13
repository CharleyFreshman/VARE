import unittest
from impl import merge_intervals

class TestHidden(unittest.TestCase):
    def test_adjacent_intervals(self):
        intervals = [[1,2],[2,3]]
        expected = [[1,3]]
        result = merge_intervals(intervals)
        self.assertEqual(result, expected)

    def test_nested_intervals(self):
        intervals = [[1,10],[2,5],[3,4]]
        expected = [[1,10]]
        result = merge_intervals(intervals)
        self.assertEqual(result, expected)

    def test_all_separate(self):
        intervals = [[1,2],[5,6],[10,11]]
        expected = [[1,2],[5,6],[10,11]]
        result = merge_intervals(intervals)
        self.assertEqual(result, expected)

    def test_empty_input(self):
        result = merge_intervals([])
        self.assertEqual(result, [])

    def test_single_interval(self):
        intervals = [[5,10]]
        expected = [[5,10]]
        result = merge_intervals(intervals)
        self.assertEqual(result, expected)

    def test_multiple_merges(self):
        intervals = [[1,4],[4,5],[5,7],[8,9],[9,10]]
        expected = [[1,7],[8,10]]
        result = merge_intervals(intervals)
        self.assertEqual(result, expected)
