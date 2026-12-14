def find_left_bound(arr, target):
    left, right = 0, len(arr) - 1
    result = -1
    while left <= right:
        mid = (left + right) // 2
        if arr[mid] == target:
            result = mid
            right = mid - 1
        elif arr[mid] < target:
            left = mid + 1
        else:
            right = mid - 1
    if result != -1 and result > 0 and arr[result - 1] == target:
        while result > 0 and arr[result - 1] == target:
            result -= 1
    return result
