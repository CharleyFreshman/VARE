import unittest
from impl import merge_intervals

class TestHiddenMergeIntervals(unittest.TestCase):
    def test_multiple_overlaps(self):
        result = merge_intervals([[1, 5], [2, 6], [3, 7]])
        self.assertEqual(result, [[1, 7]])

    def test_complex_merge(self):
        result = merge_intervals([[1, 3], [5, 7], [2, 6]])
        self.assertEqual(result, [[1, 7]])

    def test_unsorted_input(self):
        result = merge_intervals([[5, 6], [1, 3], [2, 4]])
        self.assertEqual(result, [[1, 4], [5, 6]])

    def test_fully_contained(self):
        result = merge_intervals([[1, 10], [3, 5]])
        self.assertEqual(result, [[1, 10]])

    def test_negative_numbers(self):
        result = merge_intervals([[-5, -1], [-3, 0]])
        self.assertEqual(result, [[-5, 0]])
