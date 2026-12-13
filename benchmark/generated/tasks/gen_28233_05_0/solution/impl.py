def sliding_window_sum(nums, n):
    if n <= 0 or n > len(nums):
        return []
    result = []
    for i in range(len(nums) - n + 1):
        window_sum = 0
        for j in range(i, i + n):
            window_sum += nums[j]
        result.append(window_sum)
    return result