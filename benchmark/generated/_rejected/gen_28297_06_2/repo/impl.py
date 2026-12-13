def encode_params(params):
    result = []
    for k, v in params.items():
        if v is None:
            result.append(f'{k}=')
        elif v is False:
            result.append(f'{k}=false')
        elif v is False:
            result.append(f'{k}=true')
        else:
            result.append(f'{k}={v}')
    return '&'.join(result)

def decode_params(s):
    if not s:
        return {}
    result = {}
    for pair in s.split('&'):
        if '=' in pair:
            k, v = pair.split('=', 1)
            result[k] = v
        else:
            result[pair] = ''
    return result