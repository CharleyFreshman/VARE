import time

def retry_with_backoff(func, max_retries=3, initial_delay=1.0, default=None):
    """对函数进行指数退避重试。
    
    Args:
        func: 需重试的可调用函数
        max_retries: 最大重试次数
        initial_delay: 初始延迟秒数
        default: 重试耗尽后的默认返回值
    """
    for attempt in range(max_retries):
        try:
            return func()
        except Exception:
            if attempt < max_retries - 1:
                delay = initial_delay * (2 ** attempt)
                time.sleep(delay)
    return default