def merge(intervals):
    cleaned = []
    for item in intervals:
        if len(item) != 2:
            raise ValueError(f"非法区间: {item}")
        start, end = item
        if start > end:
            raise ValueError(f"非法区间: {item}")
        cleaned.append((start, end))
    cleaned.sort()
    result = []
    for start, end in cleaned:
        if result and start <= result[-1][1]:
            result[-1] = (result[-1][0], max(result[-1][1], end))
        else:
            result.append((start, end))
    return result
