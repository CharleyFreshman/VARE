import unittest
from impl import merge_intervals

class TestHidden(unittest.TestCase):
    def test_adjacent_intervals(self):
        intervals = [[1,2],[3,4]]
        expected = [[1,2],[3,4]]
        self.assertEqual(merge_intervals(intervals), expected)

    def test_overlapping_all(self):
        intervals = [[1,5],[2,3],[3,4]]
        expected = [[1,5]]
        self.assertEqual(merge_intervals(intervals), expected)

    def test_empty(self):
        self.assertEqual(merge_intervals([]), [])

    def test_single(self):
        self.assertEqual(merge_intervals([[5,10]]), [[5,10]])

    def test_reversed_order(self):
        intervals = [[10,12],[1,5],[6,9]]
        expected = [[1,5],[6,9],[10,12]]
        self.assertEqual(merge_intervals(intervals), expected)

if __name__ == '__main__':
    unittest.main()