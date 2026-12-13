import unittest
from impl import parse_csv

class TestCSVParser(unittest.TestCase):
    def test_integer_type_preservation(self):
        """测试整数应该被正确识别为整数类型。"""
        content = "1,2,3\n4,5,6"
        result = parse_csv(content)
        self.assertEqual(result, [[1, 2, 3], [4, 5, 6]])
        self.assertIsInstance(result[0][0], int)
        self.assertIsInstance(result[0][1], int)
        self.assertIsInstance(result[0][2], int)

    def test_mixed_types(self):
        """测试混合整数和浮点数的列。"""
        content = "1,2.5,3\n4,5.0,6.7"
        result = parse_csv(content)
        self.assertEqual(result, [[1, 2.5, 3], [4, 5.0, 6.7]])
        self.assertIsInstance(result[0][0], int)
        self.assertIsInstance(result[0][1], float)
        self.assertIsInstance(result[0][2], int)

    def test_string_values(self):
        """测试字符串值应该被保留为字符串。"""
        content = "a,b,c\n1,2,3"
        result = parse_csv(content)
        self.assertEqual(result, [['a', 'b', 'c'], [1, 2, 3]])

if __name__ == '__main__':
    unittest.main()