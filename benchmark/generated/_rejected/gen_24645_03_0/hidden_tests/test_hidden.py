import impl

def test_mixed_types():
    csv_content = "val\n1\n2.5\n3"
    result = impl.parse_csv(csv_content)
    col_type = impl.infer_column_type(result["val"])
    assert col_type == float

def test_empty_column():
    csv_content = "empty\n"  
    result = impl.parse_csv(csv_content)
    col_type = impl.infer_column_type(result["empty"])
    assert col_type == str

def test_string_column():
    csv_content = "name\nabc\ndef\nghi"
    result = impl.parse_csv(csv_content)
    col_type = impl.infer_column_type(result["name"])
    assert col_type == str