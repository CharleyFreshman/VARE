def calculate_backoff(attempt, base=1):
    return base * (2 ** (attempt - 1))

def test_backoff_sequence():
    assert calculate_backoff(1) == 1
    assert calculate_backoff(2) == 2
    assert calculate_backoff(3) == 4
    assert calculate_backoff(4) == 8
    print('All tests passed!')

if __name__ == '__main__':
    test_backoff_sequence()