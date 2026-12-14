def reverse_string(s):
    if s is None:
        return None
    if s == '':
        return ''
    return s[::-1]