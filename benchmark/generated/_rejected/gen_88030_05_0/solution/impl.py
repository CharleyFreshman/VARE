from typing import List

def sliding_window_sum(nums: List[int], k: int) -> tuple:
    if not nums or k <= 0 or k > len(nums):
        return (0, 0)
    max_sum = float('-inf')
    max_idx = 0
    current_sum = sum(nums[:k])
    if current_sum > max_sum:
        max_sum = current_sum
        max_idx = 0
    for i in range(1, len(nums) - k + 1):
        current_sum += nums[i + k - 1] - nums[i - 1]
        if current_sum > max_sum:
            max_sum = current_sum
            max_idx = i
    return (max_sum, max_idx)