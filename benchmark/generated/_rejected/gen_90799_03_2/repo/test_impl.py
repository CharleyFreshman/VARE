import pytest
from impl import parse_csv_with_inference


def test_integer_column_with_missing():
    csv_data = "id,value\n1,10\n2,20\n3,\n4,40"
    df = parse_csv_with_inference(csv_data)
    assert df['id'].dtype == 'int64'
    assert df['value'].dtype == 'int64'
    assert df['value'].iloc[2] is None or pd.isna(df['value'].iloc[2])