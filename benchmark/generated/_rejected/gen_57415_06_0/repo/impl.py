def encode_params(params):
    import urllib.parse
    return '&'.join(f'{urllib.parse.quote(str(k))}={urllib.parse.quote(str(v))}' for k, v in params.items())

def decode_params(query_string):
    import urllib.parse
    return dict(urllib.parse.parse_qsl(query_string, keep_blank_values=True))