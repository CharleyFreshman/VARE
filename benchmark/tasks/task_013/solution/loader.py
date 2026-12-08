from registry import normalize


def load_order(deps):
    graph = {name: list(normalize(dep)) for name, dep in deps.items()}
    for name, requires in graph.items():
        for req in requires:
            if req not in graph:
                raise KeyError(f"缺少依赖: {req}（被 {name} 依赖）")
    order = []
    state = {}

    def visit(name, stack):
        mark = state.get(name)
        if mark == "done":
            return
        if mark == "visiting":
            raise ValueError(f"循环依赖: {' -> '.join(stack + [name])}")
        state[name] = "visiting"
        for req in sorted(graph[name]):
            visit(req, stack + [name])
        state[name] = "done"
        order.append(name)

    for name in sorted(graph):
        visit(name, [])
    return order


def load_plugins(deps):
    return [{"name": name, "state": "ready"} for name in load_order(deps)]
