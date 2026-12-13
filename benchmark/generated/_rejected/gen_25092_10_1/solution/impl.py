def get_retry_delay(attempt, base=1, cap=100):
    """计算重试延迟时间
    
    使用指数退避：delay = base * 2^attempt
    并应用上限 cap
    """
    delay = base * (2 ** attempt)
    if delay > cap:
        return cap
    return delay