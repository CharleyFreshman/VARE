import impl

def test_complex_cycle():
    tasks = [('A', ['B']), ('B', ['C']), ('C', ['A'])]
    result = impl.topological_sort(tasks)
    assert result == 'Cycle detected'

def test_self_cycle():
    tasks = [('A', ['A'])]
    result = impl.topological_sort(tasks)
    assert result == 'Cycle detected'

def test_no_dependencies():
    tasks = [('A', []), ('B', []), ('C', [])]
    result = impl.topological_sort(tasks)
    assert set(result) == {'A', 'B', 'C'}

def test_empty_tasks():
    tasks = []
    result = impl.topological_sort(tasks)
    assert result == []