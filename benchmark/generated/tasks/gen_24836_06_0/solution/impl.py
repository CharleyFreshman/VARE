def encode_params(params):
    import urllib.parse
    if not params:
        return ''
    parts = []
    for k, v in params.items():
        if v is None:
            continue
        parts.append(f'{urllib.parse.quote(str(k))}={urllib.parse.quote(str(v))}')
    return '&'.join(parts)

def decode_params(s):
    import urllib.parse
    if not s:
        return {}
    result = {}
    for pair in s.split('&'):
        if not pair:
            continue
        if '=' in pair:
            k, v = pair.split('=', 1)
            k = urllib.parse.unquote(k)
            v = urllib.parse.unquote(v)
            if v == '':
                result[k] = None
            else:
                result[k] = v
        else:
            result[urllib.parse.unquote(pair)] = None
    return result