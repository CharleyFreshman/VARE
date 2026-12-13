import pytest
from impl import topological_sort

def test_self_cycle():
    tasks = ['A', 'B']
    deps = {'A': ['A']}
    with pytest.raises(ValueError):
        topological_sort(tasks, deps)

def test_partial_cycle():
    tasks = ['A', 'B', 'C', 'D']
    deps = {'A': ['B'], 'B': ['C'], 'C': ['A'], 'D': []}
    with pytest.raises(ValueError):
        topological_sort(tasks, deps)

def test_no_cycle_complete():
    tasks = ['A', 'B', 'C', 'D']
    deps = {'A': ['B', 'C'], 'D': ['A']}
    result = topological_sort(tasks, deps)
    assert result.index('B') < result.index('A')
    assert result.index('C') < result.index('A')
    assert result.index('A') < result.index('D')
