import impl

def test_normalize_unix_path():
    assert impl.normalize_path('/home/user/docs') == '/home/user/docs'

def test_normalize_windows_path():
    assert impl.normalize_path('C:\\Users\\test') == '/C/Users/test'

def test_normalize_relative_path():
    assert impl.normalize_path('./src/../lib') == '/lib'

def test_normalize_empty():
    assert impl.normalize_path('') == '/'

def test_normalize_trailing_slash():
    assert impl.normalize_path('/home/user/') == '/home/user'