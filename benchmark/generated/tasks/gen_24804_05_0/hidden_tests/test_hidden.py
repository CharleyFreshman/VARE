import unittest
from impl import SlidingWindowStats

class TestHidden(unittest.TestCase):
    def test_empty_window_zero_size(self):
        stats = SlidingWindowStats(0)
        self.assertEqual(stats.mean(), 0.0)
        self.assertEqual(stats.variance(), 0.0)
        self.assertEqual(stats.total(), 0.0)

    def test_single_element_window(self):
        stats = SlidingWindowStats(1)
        stats.add(5)
        self.assertEqual(stats.mean(), 5.0)
        self.assertEqual(stats.variance(), 0.0)
        self.assertEqual(stats.total(), 5.0)

    def test_negative_values(self):
        stats = SlidingWindowStats(3)
        stats.add(-1)
        stats.add(-2)
        stats.add(-3)
        self.assertEqual(stats.mean(), -2.0)
        self.assertEqual(stats.total(), -6.0)

    def test_floating_point_precision(self):
        stats = SlidingWindowStats(2)
        stats.add(0.1)
        stats.add(0.2)
        self.assertAlmostEqual(stats.mean(), 0.15)
        self.assertAlmostEqual(stats.variance(), 0.0025)

    def test_large_window_size(self):
        stats = SlidingWindowStats(1000)
        for i in range(500):
            stats.add(i)
        self.assertEqual(len(stats.data), 500)
        self.assertEqual(stats.total(), sum(range(500)))

if __name__ == '__main__':
    unittest.main()