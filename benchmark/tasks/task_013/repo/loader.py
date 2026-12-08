def load_order(deps):
    return sorted(deps)


def load_plugins(deps):
    return [{"name": name, "state": "ready"} for name in load_order(deps)]
