import impl

def test_empty_string_not_none():
    result = impl.parse_csv("a,b\n1,\n")
    assert result[0]['b'] == ''
    assert result[0]['b'] is not None

def test_empty_string_not_zero():
    result = impl.parse_csv("x,y\n,5
")
    assert result[0]['x'] == ''
    assert isinstance(result[0]['x'], str)

def test_bool_column_with_empty():
    result = impl.parse_csv("flag\ntrue\nfalse\n")
    assert result[0]['flag'] == True
    assert result[1]['flag'] == False

def test_float_column_with_empty():
    result = impl.parse_csv("num\n1.5\n\n")
    assert result[0]['num'] == 1.5
    assert result[1]['num'] == 0.0

def test_int_column_with_empty():
    result = impl.parse_csv("id\n42\n\n")
    assert result[0]['id'] == 42
    assert result[1]['id'] == 0