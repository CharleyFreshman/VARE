def retry_backoff_time(attempt, base=2):
    """计算指数退避时间
    
    Args:
        attempt: 重试次数，从 0 开始
        base: 退避基数，默认 2
    
    Returns:
        退避时间
    """
    if attempt <= 0:
        return 0
    return base ** attempt
