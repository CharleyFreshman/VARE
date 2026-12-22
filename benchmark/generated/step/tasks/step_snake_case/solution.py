import re


def snake_case(s):
    t = re.sub(r'[\s\-_]+', '_', s)
    return t.strip('_').lower()
