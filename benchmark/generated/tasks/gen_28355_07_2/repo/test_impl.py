import pytest
from impl import topological_sort


def test_basic_sort():
    deps = {'a': ['b'], 'b': ['c'], 'c': []}
    result = topological_sort(deps)
    assert result == ['c', 'b', 'a']


def test_cycle_returns_empty():
    deps = {'a': ['b'], 'b': ['a']}
    result = topological_sort(deps)
    assert result == []


def test_complex_cycle():
    deps = {'a': ['b'], 'b': ['c'], 'c': ['a']}
    result = topological_sort(deps)
    assert result == []