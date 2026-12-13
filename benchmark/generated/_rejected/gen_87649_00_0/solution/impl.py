import re

def count_words(text):
    if text is None:
        return None
    if not text.strip():
        return {}
    words = re.findall(r"[a-zA-Z0-9]+", text)
    counts = {}
    for word in words:
        if word in counts:
            counts[word] += 1
        else:
            counts[word] = 1
    return counts