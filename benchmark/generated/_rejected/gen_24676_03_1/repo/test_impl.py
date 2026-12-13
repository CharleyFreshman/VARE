import impl

def test_numeric_columns():
    csv_content = "a,b\n1,2\n3,4"
    result = impl.parse_csv(csv_content)
    assert result[0] == {'a': 1, 'b': 2}
    assert result[1] == {'a': 3, 'b': 4}

def test_mixed_types():
    csv_content = "name,age\nAlice,30\nBob,25"
    result = impl.parse_csv(csv_content)
    assert result[0] == {'name': 'Alice', 'age': 30}
    assert result[1] == {'name': 'Bob', 'age': 25}