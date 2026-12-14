import unittest
from impl import topological_sort

class TestTopologicalSort(unittest.TestCase):
    def test_simple_order(self):
        tasks = ['A', 'B', 'C']
        dependencies = [('B', 'A'), ('C', 'B')]
        result = topological_sort(tasks, dependencies)
        # 验证结果是合法的拓扑排序
        self.assertEqual(len(result), 3)
        self.assertIn('A', result)
        self.assertIn('B', result)
        self.assertIn('C', result)
        # 验证依赖被满足
        self.assertLess(result.index('A'), result.index('B'))
        self.assertLess(result.index('B'), result.index('C'))

if __name__ == '__main__':
    unittest.main()