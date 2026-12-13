import unittest
from impl import round_money, calculate_total

class TestRoundMoney(unittest.TestCase):
    def test_basic_rounding(self):
        self.assertEqual(round_money(123.456), 123.46)
    
    def test_zero_amount(self):
        self.assertEqual(round_money(0), 0)
    
    def test_negative_amount(self):
        self.assertEqual(round_money(-123.456), -123.46)

class TestCalculateTotal(unittest.TestCase):
    def test_simple_total(self):
        result = calculate_total([10.0, 20.0, 30.0])
        self.assertEqual(result, 60.0)
    
    def test_total_with_tax(self):
        result = calculate_total([100.0, 50.0], tax_rate=0.1)
        self.assertEqual(result, 165.0)

if __name__ == '__main__':
    unittest.main()