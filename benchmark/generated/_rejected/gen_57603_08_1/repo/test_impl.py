import impl

def test_normalize_simple_path():
    assert impl.normalize_path('a/b/c') == 'a/b/c'

def test_normalize_with_dots():
    assert impl.normalize_path('a/./b') == 'a/b'

def test_normalize_with_double_dots():
    assert impl.normalize_path('a/b/../c') == 'a/c'

def test_normalize_parent_dir():
    assert impl.normalize_path('a/b/../../c') == 'c'
