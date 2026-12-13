import pytest
from impl import topological_sort


def test_no_cycle_complex():
    deps = [('A', 'B'), ('A', 'C'), ('B', 'D'), ('C', 'D')]
    result = topological_sort(deps)
    assert result.index('D') < result.index('B')
    assert result.index('D') < result.index('C')
    assert result.index('B') < result.index('A')
    assert result.index('C') < result.index('A')


def test_cycle_with_extra_node():
    deps = [('A', 'B'), ('B', 'C'), ('C', 'A'), ('D', 'A')]
    assert topological_sort(deps) == []


def test_disconnected_components():
    deps = [('A', 'B'), ('C', 'D')]
    result = topological_sort(deps)
    assert result.index('B') < result.index('A')
    assert result.index('D') < result.index('C')


def test_self_cycle():
    assert topological_sort([('A', 'A')]) == []


def test_single_node_no_deps():
    assert topological_sort([]) == []


def test_multiple_valid_orders():
    deps = [('A', 'B'), ('A', 'C')]
    result = topological_sort(deps)
    assert result.index('B') < result.index('A')
    assert result.index('C') < result.index('A')