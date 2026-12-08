def normalize(deps):
    """把依赖声明统一成列表，None 视为没有依赖。"""
    return list(deps or [])


def known(deps):
    return sorted(deps)
