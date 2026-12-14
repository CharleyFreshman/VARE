import impl

def test_hidden_leading_double_dot():
    assert impl.normalize_path('../a/b') == '../a/b'

def test_hidden_trailing_slash():
    assert impl.normalize_path('a/b/') == 'a/b'

def test_hidden_multiple_double_dot():
    assert impl.normalize_path('a/b/c/../../d') == 'a/d'

def test_hidden_root_path():
    assert impl.normalize_path('/') == ''

def test_hidden_empty_path():
    assert impl.normalize_path('') == ''