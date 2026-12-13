import time

def retry_with_backoff(func, max_retries=3, base_delay=1.0):
    """对函数进行指数退避重试
    
    Args:
        func: 待重试的函数
        max_retries: 最大重试次数
        base_delay: 基础延迟时间
    
    Returns:
        'success' 或 'failed'
    """
    for attempt in range(max_retries):
        try:
            func()
            return 'success'
        except Exception:
            if attempt < max_retries - 1:
                delay = base_delay * (2 ** attempt)
                time.sleep(delay)
    return 'failed'