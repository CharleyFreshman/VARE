def encode_params(params):
    import urllib.parse
    result = {}
    for k, v in params.items():
        if isinstance(v, str):
            result[k] = urllib.parse.quote(v, safe='')
        else:
            result[k] = v
    return result

def decode_params(encoded):
    import urllib.parse
    result = {}
    for k, v in encoded.items():
        if isinstance(v, str):
            result[k] = urllib.parse.unquote(v)
        else:
            result[k] = v
    return result