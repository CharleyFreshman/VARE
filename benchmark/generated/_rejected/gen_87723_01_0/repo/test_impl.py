import unittest
from impl import merge_intervals

class TestMergeIntervals(unittest.TestCase):
    def test_basic_merge(self):
        intervals = [[1,3],[2,6],[8,10],[15,18]]
        expected = [[1,6],[8,10],[15,18]]
        result = merge_intervals(intervals)
        self.assertEqual(result, expected)

if __name__ == '__main__':
    unittest.main()