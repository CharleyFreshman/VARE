import impl

def test_parse_csv_with_booleans():
    content = 'name,active\nAlice,True\nBob,False'
    result = impl.parse_csv(content)
    assert result[1][1] == bool
    assert result[2][1] == bool