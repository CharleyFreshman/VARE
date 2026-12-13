from impl import topological_sort

def test_no_cycle():
    n = 4
    edges = [(0, 1), (1, 2), (2, 3)]
    result = topological_sort(n, edges)
    assert result == [0, 1, 2, 3]

def test_simple_cycle():
    n = 3
    edges = [(0, 1), (1, 2), (2, 0)]
    result = topological_sort(n, edges)
    assert result == []

def test_self_loop():
    n = 2
    edges = [(0, 0), (1, 0)]
    result = topological_sort(n, edges)
    assert result == []