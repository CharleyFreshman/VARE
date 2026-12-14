import unittest
from impl import topological_sort

class TestHidden(unittest.TestCase):
    def test_cycle_detection(self):
        tasks = ['A', 'B']
        dependencies = [('A', 'B'), ('B', 'A')]
        result = topological_sort(tasks, dependencies)
        self.assertEqual(result, [])

    def test_disconnected_graph(self):
        tasks = ['A', 'B', 'C']
        dependencies = []
        result = topological_sort(tasks, dependencies)
        self.assertEqual(len(result), 3)
        self.assertIn('A', result)
        self.assertIn('B', result)
        self.assertIn('C', result)

    def test_multiple_dependencies(self):
        tasks = ['A', 'B', 'C', 'D']
        dependencies = [('D', 'A'), ('D', 'B'), ('C', 'D')]
        result = topological_sort(tasks, dependencies)
        self.assertEqual(len(result), 4)
        self.assertLess(result.index('A'), result.index('D'))
        self.assertLess(result.index('B'), result.index('D'))
        self.assertLess(result.index('D'), result.index('C'))

    def test_empty_tasks(self):
        tasks = []
        dependencies = []
        result = topological_sort(tasks, dependencies)
        self.assertEqual(result, [])
