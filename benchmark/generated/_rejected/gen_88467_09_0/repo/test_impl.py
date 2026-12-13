import unittest
from impl import round_amount, add_amounts, calculate_tax

class TestAmountCalculation(unittest.TestCase):
    def test_round_amount_basic(self):
        self.assertEqual(round_amount(1.234), 1.23)
        self.assertEqual(round_amount(1.235), 1.24)

    def test_add_amounts_precision(self):
        # 0.1 + 0.2 应该等于 0.3，而不是 0.30000000000000004
        result = add_amounts(0.1, 0.2)
        self.assertAlmostEqual(result, 0.3, places=2)

    def test_calculate_tax(self):
        result = calculate_tax(100, 0.05)
        self.assertEqual(result, 5.0)

if __name__ == '__main__':
    unittest.main()