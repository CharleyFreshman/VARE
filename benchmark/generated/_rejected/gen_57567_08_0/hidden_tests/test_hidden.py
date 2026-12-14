import impl

def test_hidden_double_dot_at_start():
    assert impl.normalize_path('../a/b') == '../a/b'

def test_hidden_multiple_double_dot():
    assert impl.normalize_path('a/b/../../c') == 'c'

def test_hidden_trailing_slash():
    assert impl.normalize_path('a/b/c/') == 'a/b/c'

def test_hidden_empty_path():
    assert impl.normalize_path('') == ''

def test_hidden_only_double_dot():
    assert impl.normalize_path('..') == '..'