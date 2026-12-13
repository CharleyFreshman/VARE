from impl import topological_sort

def test_complex_cycle():
    n = 5
    edges = [(0, 1), (1, 2), (2, 0), (3, 4), (4, 3)]
    result = topological_sort(n, edges)
    assert result == []

def test_disconnected_with_cycle():
    n = 4
    edges = [(0, 1), (2, 3), (3, 2)]
    result = topological_sort(n, edges)
    assert result == []

def test_disconnected_no_cycle():
    n = 4
    edges = [(0, 1), (2, 3)]
    result = topological_sort(n, edges)
    assert len(result) == 4
    assert result[:2] == [0, 1] or result[1:] == [0, 1]
    assert result[:2] == [2, 3] or result[1:] == [2, 3]

def test_empty_graph():
    n = 0
    edges = []
    result = topological_sort(n, edges)
    assert result == []

def test_single_node_no_edge():
    n = 1
    edges = []
    result = topological_sort(n, edges)
    assert result == [0]

def test_multiple_valid_orders():
    n = 3
    edges = [(0, 1), (0, 2)]
    result = topological_sort(n, edges)
    assert result[0] == 0
    assert set(result) == {0, 1, 2}