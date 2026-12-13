from urllib.parse import quote, unquote

def encode_params(params):
    """将字典编码为URL查询参数字符串"""
    parts = []
    for key, value in params.items():
        encoded_key = quote(str(key), safe='')
        encoded_value = quote(str(value), safe='')
        parts.append(f'{encoded_key}={encoded_value}')
    return '&'.join(parts)

def decode_params(s):
    """将查询参数字符串解码为字典"""
    result = {}
    if not s:
        return result
    pairs = s.split('&')
    for pair in pairs:
        if '=' in pair:
            key, value = pair.split('=', 1)
            result[unquote(key)] = unquote(value)
    return result