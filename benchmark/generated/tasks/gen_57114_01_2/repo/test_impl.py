import unittest
from impl import merge_intervals

class TestMergeIntervals(unittest.TestCase):
    def test_merge_overlapping(self):
        result = merge_intervals([[1, 3], [2, 4]])
        self.assertEqual(result, [[1, 4]])

    def test_merge_adjacent(self):
        result = merge_intervals([[1, 3], [3, 5]])
        self.assertEqual(result, [[1, 5]])

    def test_no_overlap(self):
        result = merge_intervals([[1, 2], [5, 7]])
        self.assertEqual(result, [[1, 2], [5, 7]])

    def test_empty_input(self):
        result = merge_intervals([])
        self.assertEqual(result, [])

if __name__ == '__main__':
    unittest.main()