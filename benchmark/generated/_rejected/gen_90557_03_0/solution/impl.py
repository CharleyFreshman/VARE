import pandas as pd

def parse_csv(filepath):
    """解析 CSV 文件并返回 DataFrame。
    
    参数:
        filepath: CSV 文件路径
    
    返回:
        推断好类型后的 DataFrame
    """
    df = pd.read_csv(filepath)
    for col in df.columns:
        if df[col].dtype == 'object':
            non_null = df[col].dropna()
            if len(non_null) > 0:
                all_int = True
                all_float = True
                for val in non_null:
                    try:
                        int(val)
                    except (ValueError, TypeError):
                        all_int = False
                    try:
                        float(val)
                    except (ValueError, TypeError):
                        all_float = False
                
                if all_int:
                    df[col] = df[col].apply(lambda x: int(x) if pd.notna(x) else x)
                elif all_float:
                    df[col] = df[col].apply(lambda x: float(x) if pd.notna(x) else x)
    return df