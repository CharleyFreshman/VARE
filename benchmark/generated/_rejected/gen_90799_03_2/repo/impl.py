import pandas as pd
from io import StringIO

def parse_csv_with_inference(csv_string):
    """解析 CSV 字符串并自动推断列类型"""
    df = pd.read_csv(StringIO(csv_string))
    for col in df.columns:
        non_null_values = df[col].dropna()
        if len(non_null_values) > 0:
            all_numeric = False
            all_int = True
            for v in non_null_values:
                if isinstance(v, str):
                    try:
                        num = float(v)
                        if '.' in v or 'e' in v.lower():
                            all_int = False
                    except ValueError:
                        all_numeric = False
                        all_int = False
                elif isinstance(v, (int, float)):
                    if isinstance(v, float) and not v.is_integer():
                        all_int = False
                else:
                    all_numeric = False
                    all_int = False
            if all_numeric:
                if all_int:
                    df[col] = pd.to_numeric(df[col], errors='coerce').astype('int64')
                else:
                    df[col] = pd.to_numeric(df[col], errors='coerce')
    return df