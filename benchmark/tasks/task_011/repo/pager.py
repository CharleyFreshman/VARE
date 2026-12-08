def page_slice(items, page, size):
    start = page * size
    return list(items[start:start + size])


def page_count(items, size):
    return (len(items) + size - 1) // size
