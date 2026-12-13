import pytest
from impl import topological_sort

def test_basic_sort():
    tasks = ['A', 'B', 'C']
    deps = {'A': ['B'], 'B': ['C']}
    result = topological_sort(tasks, deps)
    assert result == ['C', 'B', 'A']

def test_cycle_detection():
    tasks = ['A', 'B', 'C']
    deps = {'A': ['B'], 'B': ['C'], 'C': ['A']}
    with pytest.raises(ValueError) as exc_info:
        topological_sort(tasks, deps)
    assert 'cycle' in str(exc_info.value).lower()
