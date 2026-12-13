import impl

def test_normalize_simple():
    assert impl.normalize_path('a/b/c') == 'a/b/c'

def test_normalize_multiple_slashes():
    assert impl.normalize_path('a//b///c') == 'a/b/c'

def test_normalize_leading_slash():
    assert impl.normalize_path('/a/b/c') == '/a/b/c'

def test_normalize_dot_segments():
    assert impl.normalize_path('a/./b/../c') == 'a/c'

def test_empty_path():
    assert impl.normalize_path('') == ''