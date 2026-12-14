def valid_email(s):
    name, _, domain = s.partition('@')
    return bool(name) and '.' in domain and not domain.startswith('.')
