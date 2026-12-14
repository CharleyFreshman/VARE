from urllib.parse import quote, unquote

def encode_params(params):
    result = []
    for key, value in params.items():
        encoded_key = quote(key, safe='')
        encoded_value = quote(value, safe='')
        result.append(f'{encoded_key}={encoded_value}')
    return '&'.join(result)

def decode_params(query_string):
    params = {}
    pairs = query_string.split('&')
    for pair in pairs:
        if '=' in pair:
            key, value = pair.split('=', 1)
            params[key] = unquote(value)
    return params