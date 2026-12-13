import impl

def test_trailing_slash():
    assert impl.normalize_path('a/b/c/') == 'a/b/c'

def test_leading_trailing_slashes():
    assert impl.normalize_path('/a/b/c/') == '/a/b/c'

def test_only_slashes():
    assert impl.normalize_path('///') == '/'

def test_parent_dir_root():
    assert impl.normalize_path('/../a') == '/a'

def test_complex_path():
    assert impl.normalize_path('a/b/../c/./d//e') == 'a/c/d/e'

def test_current_dir_only():
    assert impl.normalize_path('.') == ''

def test_parent_dir_only():
    assert impl.normalize_path('..') == '..'