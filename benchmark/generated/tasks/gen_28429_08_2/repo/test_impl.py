import impl

def test_simple_path():
    assert impl.normalize_path('/home/user') == '/home/user'

def test_current_dir():
    assert impl.normalize_path('/home/./user') == '/home/user'

def test_parent_dir():
    assert impl.normalize_path('/home/../user') == '/user'

def test_redundant_slashes():
    assert impl.normalize_path('//home//user//') == '/home/user'

def test_multiple_parent():
    assert impl.normalize_path('/a/b/c/../../d') == '/a/d'