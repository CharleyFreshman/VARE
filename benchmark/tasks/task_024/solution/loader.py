import os

from settings import DEFAULTS

TRUE_VALUES = {"1", "true", "yes", "on"}
FALSE_VALUES = {"0", "false", "no", "off"}


def _coerce(raw, like):
    if isinstance(like, bool):
        value = raw.strip().lower()
        if value in TRUE_VALUES:
            return True
        if value in FALSE_VALUES:
            return False
        raise ValueError(f"无法解析布尔值: {raw}")
    if isinstance(like, int):
        return int(raw)
    if isinstance(like, float):
        return float(raw)
    return raw


def load(overrides=None, environ=None):
    env = os.environ if environ is None else environ
    config = dict(DEFAULTS)
    if overrides:
        config.update(overrides)
    for key, default in DEFAULTS.items():
        raw = env.get(f"APP_{key.upper()}")
        if raw is not None:
            config[key] = _coerce(raw, default)
    return config
