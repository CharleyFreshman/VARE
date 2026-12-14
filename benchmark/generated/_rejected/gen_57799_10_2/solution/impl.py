def calculate_backoff(n):
    """计算第 n 次重试的等待时间（秒）"""
    return 2 ** n
