import impl

def test_no_cycle():
    tasks = ['A', 'B', 'C']
    deps = {'A': ['B'], 'B': ['C']}
    result = impl.topological_sort(tasks, deps)
    assert result == ['C', 'B', 'A'], f"Expected ['C', 'B', 'A'], got {result}"

def test_with_cycle():
    tasks = ['A', 'B', 'C']
    deps = {'A': ['B'], 'B': ['C'], 'C': ['A']}
    result = impl.topological_sort(tasks, deps)
    assert result == [], f"Expected empty list for cycle, got {result}"