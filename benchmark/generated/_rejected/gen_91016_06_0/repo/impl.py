from urllib.parse import quote, unquote

def encode_params(params):
    """将字典编码为查询字符串。"""
    items = []
    for key, value in params.items():
        encoded_key = quote(str(key), safe='~')
        encoded_value = quote(str(value), safe='~')
        items.append(f'{encoded_key}={encoded_value}')
    return '&'.join(items)

def decode_params(query_string):
    """将查询字符串解码为字典。"""
    result = {}
    if not query_string:
        return result
    pairs = query_string.split('&')
    for pair in pairs:
        if '=' in pair:
            key, value = pair.split('=', 1)
            result[unquote(key.replace('+', ' '), encoding='utf-8')] = unquote(value.replace('+', ' '), encoding='utf-8')
        else:
            result[unquote(pair.replace('+', ' '), encoding='utf-8')] = True
    return result