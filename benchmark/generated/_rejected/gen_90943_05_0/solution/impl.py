def sliding_window_sum(nums, k, start=0):
    """计算从 start 开始，长度为 k 的子数组和"""
    if k <= 0:
        return 0
    if start < 0:
        start = 0
    if start >= len(nums):
        return 0
    if start + k > len(nums):
        return sum(nums[start:])
    return sum(nums[start:start + k])

def sliding_window_avg(nums, k, start=0):
    """计算从 start 开始，长度为 k 的子数组平均值"""
    if k <= 0:
        return 0.0
    if start < 0:
        start = 0
    if start >= len(nums):
        return 0.0
    if start + k > len(nums):
        return sum(nums[start:]) / max(1, len(nums) - start)
    return sum(nums[start:start + k]) / k