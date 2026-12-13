def encode_params(params):
    import urllib.parse
    return urllib.parse.urlencode(params)

def decode_params(encoded):
    import urllib.parse
    return dict(urllib.parse.parse_qsl(encoded, encoding='utf-8', errors='replace'))