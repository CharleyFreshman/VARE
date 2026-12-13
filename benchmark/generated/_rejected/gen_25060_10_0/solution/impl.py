def get_retry_delay(attempt, base=2, cap=None):
    """计算第 attempt 次重试的等待时间（秒）。
    
    attempt: 重试次数，从 0 开始
    base: 退避基数，默认为 2
    cap: 最大延迟上限，默认无限制
    """
    if attempt <= 0:
        delay = 0
    else:
        delay = base ** (attempt - 1)
    if cap is not None:
        delay = min(delay, cap)
    return delay