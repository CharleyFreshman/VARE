def sliding_window_sum(nums, k):
    if not nums or k <= 0:
        return (0, 0)
    n = len(nums)
    if k > n:
        return (sum(nums), n)
    current_sum = sum(nums[:k])
    max_sum = current_sum
    for i in range(k, n):
        current_sum += nums[i] - nums[i - k]
        if current_sum > max_sum:
            max_sum = current_sum
    return (max_sum, k)