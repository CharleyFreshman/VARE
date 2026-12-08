def merge(intervals):
    result = []
    for item in intervals:
        if result and item[0] <= result[-1][1]:
            result[-1] = (result[-1][0], max(result[-1][1], item[1]))
        else:
            result.append(tuple(item))
    return result
