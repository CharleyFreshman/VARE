import impl

def test_normalize_unix_path():
    assert impl.normalize_path('/a/b/c') == '/a/b/c'

def test_normalize_windows_path():
    assert impl.normalize_path('a\\b\\c') == '/a/b/c'

def test_normalize_empty_string():
    assert impl.normalize_path('') == ''

def test_normalize_dot_and_double_dot():
    assert impl.normalize_path('/a/./b/../c') == '/a/c'

def test_normalize_multiple_separators():
    assert impl.normalize_path('//a///b//c') == '/a/b/c'
