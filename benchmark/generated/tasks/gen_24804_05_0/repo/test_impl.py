import unittest
from impl import SlidingWindowStats

class TestSlidingWindow(unittest.TestCase):
    def test_basic_statistics(self):
        stats = SlidingWindowStats(3)
        stats.add(1)
        stats.add(2)
        stats.add(3)
        self.assertEqual(stats.mean(), 2.0)
        self.assertEqual(stats.variance(), 2/3)
        self.assertEqual(stats.total(), 6.0)

    def test_window_overflow(self):
        stats = SlidingWindowStats(2)
        stats.add(1)
        stats.add(2)
        stats.add(3)
        self.assertEqual(stats.mean(), 2.5)
        self.assertEqual(stats.total(), 5.0)

    def test_zero_window_size(self):
        stats = SlidingWindowStats(0)
        stats.add(1)
        stats.add(2)
        self.assertEqual(stats.mean(), 0.0)
        self.assertEqual(stats.variance(), 0.0)
        self.assertEqual(stats.total(), 0.0)

if __name__ == '__main__':
    unittest.main()