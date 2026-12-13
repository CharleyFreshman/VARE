import urllib.parse

def encode_params(params):
    pairs = []
    for key, value in params.items():
        encoded_key = urllib.parse.quote_plus(key)
        encoded_value = urllib.parse.quote_plus(value)
        pairs.append(f'{encoded_key}={encoded_value}')
    return '&'.join(pairs)

def decode_params(encoded):
    if not encoded:
        return {}
    result = {}
    pairs = encoded.split('&')
    for pair in pairs:
        if '=' in pair:
            key, value = pair.split('=', 1)
            key = urllib.parse.unquote_plus(key)
            value = urllib.parse.unquote_plus(value)
            result[key] = value
        else:
            result[urllib.parse.unquote_plus(pair)] = ''
    return result