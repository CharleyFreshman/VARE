import impl

def test_empty_csv():
    result = impl.parse_csv('')
    assert result == []

def test_single_row():
    csv_content = 'a,b,c\n1,2,3'
    result = impl.parse_csv(csv_content)
    assert result[0]['a'] == 1
    assert result[0]['b'] == 2
    assert result[0]['c'] == 3

def test_mixed_types():
    csv_content = 'x,y\n100,hello\n3.14,world'
    result = impl.parse_csv(csv_content)
    assert result[0]['x'] == 100
    assert result[1]['x'] == 3.14
    assert result[0]['y'] == 'hello'

def test_negative_numbers():
    csv_content = 'val\n-42\n-3.14'
    result = impl.parse_csv(csv_content)
    assert result[0]['val'] == -42
    assert result[1]['val'] == -3.14

def test_whitespace_handling():
    csv_content = 'a,b\n  1  ,  2  '
    result = impl.parse_csv(csv_content)
    assert result[0]['a'] == 1
    assert result[0]['b'] == 2