import impl

def test_simple_path():
    assert impl.normalize_path('/a/b/c') == '/a/b/c'

def test_current_dir():
    assert impl.normalize_path('/a/./b') == '/a/b'

def test_parent_dir():
    assert impl.normalize_path('/a/b/../c') == '/a/c'

def test_multiple_parent():
    assert impl.normalize_path('/a/b/c/../../d') == '/a/d'

def test_root_path():
    assert impl.normalize_path('/') == '/'
