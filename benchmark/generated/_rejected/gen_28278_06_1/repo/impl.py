def encode_params(params):
    result = []
    for key, value in params.items():
        if value is None:
            result.append(f'{key}=')
        elif value is False:
            result.append(f'{key}=false')
        elif value is True:
            result.append(f'{key}=true')
        else:
            result.append(f'{key}={value}')
    return '&'.join(result)

def decode_params(query_string):
    if not query_string:
        return {}
    result = {}
    for pair in query_string.split('&'):
        if '=' in pair:
            key, value = pair.split('=', 1)
            if key in result:
                if isinstance(result[key], list):
                    result[key].append(value)
                else:
                    result[key] = [result[key], value]
            else:
                result[key] = value if value else ''
        else:
            if pair in result:
                if isinstance(result[key], list):
                    result[pair].append(None)
                else:
                    result[pair] = [result[pair], None]
            else:
                result[pair] = None
    return result