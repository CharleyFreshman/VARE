import unittest
from impl import round_amount, add_amounts, calculate_tax

class TestHiddenCases(unittest.TestCase):
    def test_floating_point_accumulation(self):
        # 多个小数相加的累计误差问题
        result = add_amounts(0.1, 0.2, 0.3)
        self.assertAlmostEqual(result, 0.6, places=2)

    def test_round_half_even_vs_half_up(self):
        # 确保使用四舍五入（ROUND_HALF_UP），而不是银行家舍入
        self.assertEqual(round_amount(2.5), 3.0)
        self.assertEqual(round_amount(3.5), 4.0)

    def test_negative_amounts(self):
        self.assertEqual(round_amount(-1.235), -1.24)
        result = add_amounts(-0.1, -0.2)
        self.assertAlmostEqual(result, -0.3, places=2)

    def test_high_precision_input(self):
        # 输入有更多小数位，需要正确四舍五入
        result = round_amount(1.23456789, 4)
        self.assertEqual(result, 1.2346)

    def test_tax_calculation_precision(self):
        # 税率计算中的精度问题
        result = calculate_tax(99.99, 0.075)
        self.assertAlmostEqual(result, 7.50, places=2)

if __name__ == '__main__':
    unittest.main()