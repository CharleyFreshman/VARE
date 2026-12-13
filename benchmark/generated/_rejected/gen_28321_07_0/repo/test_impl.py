import pytest
from impl import topological_sort


def test_empty_input():
    assert topological_sort([]) == []

def test_simple_dependency():
    result = topological_sort([('A', 'B')])
    assert result == ['B', 'A']

def test_chain_dependency():
    result = topological_sort([('A', 'B'), ('B', 'C')])
    assert result == ['C', 'B', 'A']

def test_cycle_two_nodes():
    assert topological_sort([('A', 'B'), ('B', 'A')]) == []

def test_cycle_three_nodes():
    assert topological_sort([('A', 'B'), ('B', 'C'), ('C', 'A')]) == []