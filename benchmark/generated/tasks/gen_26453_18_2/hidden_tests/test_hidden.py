import impl

def test_infer_type_various_booleans():
    assert impl.infer_type('True') == bool
    assert impl.infer_type('False') == bool
    assert impl.infer_type('true') == bool
    assert impl.infer_type('false') == bool
    assert impl.infer_type('TRUE') == bool
    assert impl.infer_type('FALSE') == bool

def test_infer_type_empty_string():
    assert impl.infer_type('') == type(None)

def test_infer_type_integer():
    assert impl.infer_type('42') == int

def test_infer_type_float():
    assert impl.infer_type('3.14') == float

def test_infer_type_string():
    assert impl.infer_type('hello') == str

def test_parse_csv_mixed_types():
    content = 'name,age,active\nAlice,30,True\nBob,25,false' 
    result = impl.parse_csv(content)
    assert result[1][0] == str
    assert result[1][1] == int
    assert result[1][2] == bool
    assert result[2][0] == str
    assert result[2][1] == int
    assert result[2][2] == bool