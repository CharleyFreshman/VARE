def count_words(text):
    if not text or not text.strip():
        return {}
    words = text.split()
    result = {}
    for word in words:
        lower_word = word.lower()
        result[lower_word] = result.get(lower_word, 0) + 1
    return result