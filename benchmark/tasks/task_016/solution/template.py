import re

PLACEHOLDER = re.compile(r"\{\{\s*([A-Za-z_]\w*)\s*(?::-([^}]*))?\}\}")


def render(text, values):
    def replace(match):
        name, default = match.group(1), match.group(2)
        if name in values:
            return str(values[name])
        if default is not None:
            return default
        raise KeyError(name)

    return PLACEHOLDER.sub(replace, text)
