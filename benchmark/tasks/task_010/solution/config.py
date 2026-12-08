DEFAULTS = {"debug": False, "retries": 3}


def load_config(user):
    merged = dict(DEFAULTS)
    merged.update(user)
    return merged
