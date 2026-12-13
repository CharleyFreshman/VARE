def sliding_window_sum(nums, k):
    if not nums or k <= 0 or k > len(nums):
        return []
    result = []
    for i in range(len(nums) - k + 1):
        window_sum = sum(nums[i:i+k])
        result.append((window_sum, k))
    return result

def sliding_window_sum_dynamic(nums, window_sizes):
    if not nums or not window_sizes:
        return []
    results = []
    for size in window_sizes:
        sums = sliding_window_sum(nums, size)
        results.extend(sums)
    return results