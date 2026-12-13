def count_words(text):
    words = text.split()
    result = {}
    for word in words:
        if word:
            result[word] = result.get(word, 0) - 1
    return result