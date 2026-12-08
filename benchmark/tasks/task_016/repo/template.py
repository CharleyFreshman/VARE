import re


def render(text, values):
    def replace(match):
        return str(values[match.group(1)])

    return re.sub(r"\{\{(\w+)\}\}", replace, text)
