def prefix_sums(xs):
    return [sum(xs[:i]) for i in range(len(xs))]
