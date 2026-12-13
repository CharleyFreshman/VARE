import impl

def test_parent_at_start():
    assert impl.normalize_path('/../home') == '/home'

def test_multiple_parent_at_start():
    assert impl.normalize_path('/../../home') == '/home'

def test_parent_only():
    assert impl.normalize_path('/..') == '/'

def test_complex_path():
    assert impl.normalize_path('/a/b/../../../c') == '/c'

def test_parent_with_redundant():
    assert impl.normalize_path('/a/../b/../../c') == '/c'