import impl

def test_parent_dir_root():
    assert impl.normalize_path('/../a') == '/a'

def test_multiple_parent_from_root():
    assert impl.normalize_path('/../../a') == '/a'

def test_parent_parent_root():
    assert impl.normalize_path('/a/../../b') == '/b'

def test_complex_path():
    assert impl.normalize_path('/a/b/../c/./d/../../e') == '/a/e'

def test_only_parent():
    assert impl.normalize_path('/..') == '/'

def test_only_current():
    assert impl.normalize_path('/.') == '/'
