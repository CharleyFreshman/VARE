import impl

def test_normalize_simple():
    assert impl.normalize_path('a/b/c') == 'a/b/c'

def test_normalize_with_dot():
    assert impl.normalize_path('a/./b') == 'a/b'

def test_normalize_with_double_dot():
    assert impl.normalize_path('a/b/../c') == 'a/c'

def test_normalize_complex():
    assert impl.normalize_path('a/./b/../c/./d') == 'a/c/d'