import impl

def test_negative_numbers():
    csv_content = '''x,y
-1,2.5
-3,4.0'''
    data = impl.parse_csv(csv_content)
    data = impl.infer_types(data)
    assert isinstance(data[0]['x'], int)
    assert data[0]['x'] == -1
    assert isinstance(data[0]['y'], float)
    assert data[0]['y'] == 2.5

def test_empty_values():
    csv_content = '''a,b
1,
,2'''
    data = impl.parse_csv(csv_content)
    data = impl.infer_types(data)
    assert data[0]['a'] == '1'
    assert data[0]['b'] == ''
    assert data[1]['a'] == ''
    assert data[1]['b'] == '2'

def test_all_floats():
    csv_content = '''val
1.0
2.5
3.14'''
    data = impl.parse_csv(csv_content)
    data = impl.infer_types(data)
    for row in data:
        assert isinstance(row['val'], float)