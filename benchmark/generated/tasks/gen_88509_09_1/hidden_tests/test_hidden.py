import unittest
from impl import round_amount

class TestHiddenCases(unittest.TestCase):
    def test_round_half_even_vs_half_up(self):
        self.assertEqual(round_amount(2.5), 3.0)
    
    def test_negative_half_up(self):
        self.assertEqual(round_amount(-2.5), -3.0)
    
    def test_small_decimals(self):
        self.assertEqual(round_amount(0.4), 0.0)
        self.assertEqual(round_amount(0.6), 1.0)
    
    def test_large_numbers(self):
        self.assertEqual(round_amount(12345.5), 12346.0)

if __name__ == '__main__':
    unittest.main()