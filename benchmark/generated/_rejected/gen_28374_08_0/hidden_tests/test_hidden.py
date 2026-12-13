import impl

def test_only_separators():
    assert impl.normalize_path('///') == '/'

def test_only_windows_separators():
    assert impl.normalize_path('\\\\') == '/'

def test_backslash_in_filename():
    assert impl.normalize_path('file\\name') == '/file/name'

def test_windows_absolute_path():
    assert impl.normalize_path('C:\\Users\\test') == '/C/Users/test'

def test_mixed_separators():
    assert impl.normalize_path('a/b\\c/d') == '/a/b/c/d'

def test_leading_dot():
    assert impl.normalize_path('./a/b') == '/a/b'

def test_trailing_separators():
    assert impl.normalize_path('/a/b//') == '/a/b'

def test_double_dot_at_start():
    assert impl.normalize_path('../a/b') == '/a/b'

def test_double_dot_root():
    assert impl.normalize_path('/../a') == '/a'
