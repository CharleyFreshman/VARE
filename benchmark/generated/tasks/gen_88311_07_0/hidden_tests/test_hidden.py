import impl

def test_cycle_two_nodes():
    tasks = ['X', 'Y']
    deps = {'X': ['Y'], 'Y': ['X']}
    result = impl.topological_sort(tasks, deps)
    assert result == []

def test_self_cycle():
    tasks = ['A', 'B']
    deps = {'A': ['A']}
    result = impl.topological_sort(tasks, deps)
    assert result == []

def test_complex_cycle():
    tasks = ['A', 'B', 'C', 'D']
    deps = {'A': ['B'], 'B': ['C'], 'C': ['A'], 'D': []}
    result = impl.topological_sort(tasks, deps)
    assert result == []

def test_disconnected_with_cycle():
    tasks = ['A', 'B', 'C', 'D']
    deps = {'A': ['B'], 'B': ['A'], 'C': ['D']}
    result = impl.topological_sort(tasks, deps)
    assert result == []

def test_valid_complex():
    tasks = ['A', 'B', 'C', 'D', 'E']
    deps = {'A': ['B', 'C'], 'B': ['D'], 'C': ['D'], 'D': ['E']}
    result = impl.topological_sort(tasks, deps)
    assert result.index('E') < result.index('D')
    assert result.index('D') < result.index('B')
    assert result.index('D') < result.index('C')
    assert result.index('B') < result.index('A')
    assert result.index('C') < result.index('A')