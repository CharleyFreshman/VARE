import time


def retry(times=3, backoff=0.0, exceptions=(Exception,), sleep=time.sleep):
    def decorator(func):
        def wrapper(*args, **kwargs):
            delay = backoff
            for attempt in range(1, times + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions:
                    if attempt == times:
                        raise
                    if delay:
                        sleep(delay)
                        delay *= 2
            return func(*args, **kwargs)

        return wrapper

    return decorator
