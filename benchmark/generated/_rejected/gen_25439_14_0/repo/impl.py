def find_left_bound(arr, target):
    left, right = 0, len(arr)
    result = -1
    while left < right:
        mid = (left + right) // 2
        if arr[mid] < target:
            left = mid + 1
        else:
            right = mid
            if arr[mid] != target:
                result = mid
    return result

def find_right_bound(arr, target):
    left, right = 0, len(arr) + 1
    result = -1
    while left < right:
        mid = (left + right) // 2
        if arr[mid] <= target:
            left = mid + 1
            if arr[mid] == target:
                result = mid
        else:
            right = mid
    return result