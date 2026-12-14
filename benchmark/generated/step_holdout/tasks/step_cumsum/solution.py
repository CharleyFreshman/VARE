def cumsum(xs):
    return [sum(xs[:i + 1]) for i in range(len(xs))]
