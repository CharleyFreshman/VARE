import impl

def test_single_row():
    csv_content = '''a,b,c\n1,2,3'''
    result = impl.parse_csv(csv_content)
    assert len(result) == 1
    assert result[0]['a'] == 1
    assert result[0]['b'] == 2
    assert result[0]['c'] == 3

def test_mixed_types():
    csv_content = '''id,value\n1,hello\n2,world'''
    result = impl.parse_csv(csv_content)
    assert result[0]['id'] == 1
    assert result[0]['value'] == 'hello'
    assert result[1]['id'] == 2
    assert result[1]['value'] == 'world'

def test_float_values():
    csv_content = '''x,y\n3.14,2.71'''
    result = impl.parse_csv(csv_content)
    assert result[0]['x'] == 3.14
    assert result[0]['y'] == 2.71