import unittest
from impl import IntervalTree

class TestIntervalTree(unittest.TestCase):
    def test_query_returns_all_overlapping_intervals(self):
        tree = IntervalTree()
        tree.insert(1, 5, 'a')
        tree.insert(2, 4, 'b')
        tree.insert(3, 6, 'c')
        tree.insert(7, 9, 'd')
        result = tree.query(3)
        self.assertIn('a', result)
        self.assertIn('b', result)
        self.assertIn('c', result)
        self.assertNotIn('d', result)

if __name__ == '__main__':
    unittest.main()