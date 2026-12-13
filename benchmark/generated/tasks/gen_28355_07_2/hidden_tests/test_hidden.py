from impl import topological_sort


def test_empty_graph():
    assert topological_sort({}) == []


def test_single_node_no_deps():
    assert topological_sort({'a': []}) == ['a']


def test_disconnected_components():
    deps = {'a': [], 'b': [], 'c': []}
    result = topological_sort(deps)
    assert set(result) == {'a', 'b', 'c'}


def test_self_cycle():
    deps = {'a': ['a']}
    assert topological_sort(deps) == []


def test_longer_cycle():
    deps = {'a': ['d'], 'b': ['a'], 'c': ['b'], 'd': ['c']}
    assert topological_sort(deps) == []


def test_multiple_independent_cycles():
    deps = {'a': ['b'], 'b': ['a'], 'c': ['d'], 'd': ['c']}
    assert topological_sort(deps) == []


def test_diamond_dependency():
    deps = {'a': ['b', 'c'], 'b': ['d'], 'c': ['d'], 'd': []}
    result = topological_sort(deps)
    assert result.index('d') < result.index('b')
    assert result.index('d') < result.index('c')
    assert result.index('b') < result.index('a')
    assert result.index('c') < result.index('a')