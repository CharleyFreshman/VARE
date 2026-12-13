def encode_params(params):
    import urllib.parse
    return urllib.parse.urlencode(params, safe='')

def decode_params(query_string):
    import urllib.parse
    return dict(urllib.parse.parse_qsl(query_string, keep_blank_values=True))