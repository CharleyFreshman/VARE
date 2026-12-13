def get_retry_delay(attempt, base=1, cap=None):
    """计算重试延迟时间
    
    Args:
        attempt: 重试次数（从1开始）
        base: 基础延迟时间
        cap: 最大延迟上限（None表示不限制）
    
    Returns:
        延迟时间
    """
    delay = base * (2 ** (attempt - 1))
    if cap is not None and delay > cap:
        delay = cap
    return delay