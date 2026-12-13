def count_words(text):
    if not text:
        return {}
    words = text.split()
    result = {}
    for word in words:
        result[word] = result.get(word, 0) - 1
    return result