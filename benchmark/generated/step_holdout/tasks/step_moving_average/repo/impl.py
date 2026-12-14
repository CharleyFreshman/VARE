def moving_average(xs, n):
    return [sum(xs[i:i + n - 1]) / (n - 1) for i in range(len(xs) - n + 1)]
