from settings import DEFAULTS


def load(overrides=None, environ=None):
    config = dict(DEFAULTS)
    if overrides:
        config.update(overrides)
    return config
