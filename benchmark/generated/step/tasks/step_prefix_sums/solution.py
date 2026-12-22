def prefix_sums(xs):
    return [sum(xs[:i + 1]) for i in range(len(xs))]
