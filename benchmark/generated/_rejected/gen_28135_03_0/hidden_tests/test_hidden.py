import impl

def test_all_empty_column():
    csv_content = '''a,b,c\n1,,3\n4,,6'''
    result = impl.parse_csv(csv_content)
    assert result['types']['b'] == 'string'

def test_empty_csv():
    result = impl.parse_csv('')
    assert result == []

def test_single_row():
    csv_content = 'x,y\n1,2'
    result = impl.parse_csv(csv_content)
    assert result['types']['x'] == 'numeric'
    assert result['types']['y'] == 'numeric'

def test_negative_numbers():
    csv_content = 'val\n-5\n-10.5'
    result = impl.parse_csv(csv_content)
    assert result['types']['val'] == 'numeric'