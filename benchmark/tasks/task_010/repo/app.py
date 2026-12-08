from config import load_config


def retry_count(user=None):
    return load_config(user or {})["retries"]
