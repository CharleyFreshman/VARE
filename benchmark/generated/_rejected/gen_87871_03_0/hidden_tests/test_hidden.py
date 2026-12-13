import unittest
from impl import parse_csv

class TestHiddenCases(unittest.TestCase):
    def test_negative_integers(self):
        """测试负整数的正确识别。"""
        content = "-1,-2,-3\n-4,-5,-6"
        result = parse_csv(content)
        self.assertEqual(result, [[-1, -2, -3], [-4, -5, -6]])
        self.assertIsInstance(result[0][0], int)

    def test_scientific_notation(self):
        """测试科学计数法应该是浮点数。"""
        content = "1e2,2.5e-1,3"
        result = parse_csv(content)
        self.assertEqual(result, [[100.0, 0.25, 3]])
        self.assertIsInstance(result[0][0], float)
        self.assertIsInstance(result[0][1], float)
        self.assertIsInstance(result[0][2], int)

    def test_empty_cells(self):
        """测试包含空单元格的 CSV。"""
        content = "1,,3\n4,5,"
        result = parse_csv(content)
        self.assertEqual(result, [[1, '', 3], [4, 5, '']])

    def test_whitespace_handling(self):
        """测试带前导/尾随空格的数值。"""
        content = " 1 , 2.5 , 3 "
        result = parse_csv(content)
        self.assertEqual(result, [[1, 2.5, 3]])

    def test_all_floats(self):
        """测试所有值都是浮点数。"""
        content = "1.0,2.5,3.14159"
        result = parse_csv(content)
        self.assertEqual(result, [[1.0, 2.5, 3.14159]])
        self.assertIsInstance(result[0][0], float)

    def test_integer_with_trailing_decimal(self):
        """测试像 '3.' 这样的值应该是整数。"""
        content = "3.,4.,5."
        result = parse_csv(content)
        self.assertEqual(result, [[3, 4, 5]])
        self.assertIsInstance(result[0][0], int)

    def test_large_integers(self):
        """测试大整数不被错误转换为浮点。"""
        content = "123456789,987654321"
        result = parse_csv(content)
        self.assertEqual(result, [[123456789, 987654321]])
        self.assertIsInstance(result[0][0], int)

if __name__ == '__main__':
    unittest.main()