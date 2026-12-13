import impl

def test_hidden_multiple_dots():
    assert impl.normalize_path('a/./b/../c/./d') == 'a/c/d'

def test_hidden_leading_dot():
    assert impl.normalize_path('./a/b') == 'a/b'

def test_hidden_trailing_double_dot():
    assert impl.normalize_path('a/b/..') == 'a'

def test_hidden_absolute_path():
    assert impl.normalize_path('/a/./b/../c') == '/a/c'

def test_hidden_windows_absolute():
    assert impl.normalize_path('C:\\Users\\test\\..\\file') == 'C:/Users/file'

def test_hidden_empty_result():
    assert impl.normalize_path('a/..') == ''

def test_hidden_consecutive_slashes():
    assert impl.normalize_path('a//b///c') == 'a/b/c'