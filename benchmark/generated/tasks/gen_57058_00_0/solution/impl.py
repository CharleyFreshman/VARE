def count_first_letters(text):
    counts = {}
    for word in text.split():
        if word:
            first = word[0]
            counts[first] = counts.get(first, 0) + 1
    return counts