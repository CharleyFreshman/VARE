def sliding_window_sum(arr, window_size, step):
    if window_size > len(arr):
        return []
    result = []
    for i in range(0, len(arr) - window_size + 1, step):
        result.append(sum(arr[i:i + window_size]))
    return result
