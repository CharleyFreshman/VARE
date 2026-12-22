import re


def kebab_case(s):
    t = re.sub(r'([a-z0-9])([A-Z])', r'\1-\2', s)
    t = re.sub(r'[\s_]+', '-', t)
    t = re.sub(r'-+', '-', t)
    return t.strip('-').lower()
