import impl

def test_basic_sort():
    tasks = [('A', ['B']), ('B', ['C']), ('C', [])]
    result = impl.topological_sort(tasks)
    assert result == ['C', 'B', 'A']

def test_cycle_detection():
    tasks = [('A', ['B']), ('B', ['A'])]
    result = impl.topological_sort(tasks)
    assert result == 'Cycle detected'