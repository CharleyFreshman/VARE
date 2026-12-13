import impl

def test_integer_column_type():
    csv_content = "num\n1\n2\n3"
    result = impl.parse_csv(csv_content)
    col_type = impl.infer_column_type(result["num"])
    assert col_type == int, f"Expected int, got {col_type}"

def test_float_column_type():
    csv_content = "num\n1.0\n2.5\n3.14"
    result = impl.parse_csv(csv_content)
    col_type = impl.infer_column_type(result["num"])
    assert col_type == float, f"Expected float, got {col_type}"