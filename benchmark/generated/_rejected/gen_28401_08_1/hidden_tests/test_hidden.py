import impl

def test_windows_absolute_path():
    assert impl.normalize_path('C:\\Users\\test') == '/C/Users/test'

def test_double_slash():
    assert impl.normalize_path('//home//user') == '/home/user'

def test_parent_dir():
    assert impl.normalize_path('/home/user/../other') == '/home/other'

def test_current_dir():
    assert impl.normalize_path('/home/./user') == '/home/user'

def test_multiple_backslashes():
    assert impl.normalize_path('D:\\\\temp\\file') == '/D/temp/file'

def test_root_path():
    assert impl.normalize_path('/') == '/'

def test_parent_at_start():
    assert impl.normalize_path('/../home') == '/home'