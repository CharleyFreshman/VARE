import impl

def test_empty_csv():
    assert impl.parse_csv('') == []

def test_single_row():
    result = impl.parse_csv('a,b,c\n1,2,3')
    assert result == [{'a': '1', 'b': '2', 'c': '3'}]

def test_mixed_types():
    result = impl.parse_csv('x,y\n42,hello\n3.14,world')
    assert result[0]['x'] == 42
    assert result[1]['x'] == 3.14

def test_boolean_variants():
    result = impl.parse_csv('flag\ntrue\nfalse\nTRUE\nFALSE\ntrue')
    assert result[0]['flag'] == True
    assert result[1]['flag'] == False
    assert result[2]['flag'] == True
    assert result[3]['flag'] == False

def test_integer_strings():
    result = impl.parse_csv('num\n0\n-5\n100')
    assert result[0]['num'] == 0
    assert result[1]['num'] == -5
    assert result[2]['num'] == 100