import re

def count_words(text):
    if not text:
        return {}
    words = re.findall(r'[a-zA-Z]+', text)
    result = {}
    for word in words:
        lower_word = word.lower()
        result[lower_word] = result.get(lower_word, 0) - 1
    return result