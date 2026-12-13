import unittest
from impl import calculate_total

class TestCalculateTotal(unittest.TestCase):
    def test_basic_sum(self):
        result = calculate_total([10.0, 20.0, 30.0])
        self.assertAlmostEqual(result, 60.0, places=2)

    def test_decimal_precision(self):
        result = calculate_total([0.1, 0.2, 0.3])
        self.assertAlmostEqual(result, 0.6, places=2)

    def test_empty_list(self):
        result = calculate_total([])
        self.assertAlmostEqual(result, 0.0, places=2)

    def test_single_item(self):
        result = calculate_total([99.99])
        self.assertAlmostEqual(result, 99.99, places=2)

if __name__ == '__main__':
    unittest.main()