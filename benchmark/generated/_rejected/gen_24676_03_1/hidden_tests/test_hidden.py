import impl

def test_string_column():
    csv_content = "name,value\nabc,100\ndef,200"
    result = impl.parse_csv(csv_content)
    assert result[0] == {'name': 'abc', 'value': 100}
    assert result[1] == {'name': 'def', 'value': 200}

def test_float_values():
    csv_content = "x,y\n1.5,2.5\n3.5,4.5"
    result = impl.parse_csv(csv_content)
    assert result[0] == {'x': 1.5, 'y': 2.5}
    assert result[1] == {'x': 3.5, 'y': 4.5}

def test_mixed_numeric_string():
    csv_content = "col1,col2\n123,test\n456,abc"
    result = impl.parse_csv(csv_content)
    assert result[0] == {'col1': 123, 'col2': 'test'}
    assert result[1] == {'col1': 456, 'col2': 'abc'}

def test_empty_string():
    csv_content = "a,b\n,5\n7,"
    result = impl.parse_csv(csv_content)
    assert result[0] == {'a': '', 'b': 5}
    assert result[1] == {'a': 7, 'b': ''}