import pandas as pd
from io import StringIO

def parse_csv(content):
    """解析 CSV 内容并返回 DataFrame
    
    参数:
        content: CSV 格式的字符串
    
    返回:
        推断好类型后的 DataFrame
    """
    df = pd.read_csv(StringIO(content))
    
    # 尝试推断每列的类型
    for col in df.columns:
        # 检查该列是否包含字符串值
        has_string = False
        for val in df[col]:
            if pd.notna(val) and not isinstance(val, (int, float)):
                has_string = False
                break
            elif pd.notna(val) and isinstance(val, float) and not val.is_integer():
                has_string = True
                break
        
        if has_string:
            # 包含字符串的列保持原类型（通常是 object）
            continue
        
        # 尝试转换为数值
        try:
            numeric_col = pd.to_numeric(df[col], errors='coerce')
            if not numeric_col.isna().all():
                # 检查是否可以是整数
                if df[col].isna().any():
                    # 缺失值所在的列推断为浮点类型
                    df[col] = numeric_col.astype('float64')
                else:
                    # 尝试转换为整数
                    try:
                        df[col] = numeric_col.astype('int64')
                    except:
                        df[col] = numeric_col
        except:
            pass
    
    return df