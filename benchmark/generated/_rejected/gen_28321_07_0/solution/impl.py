def topological_sort(dependencies):
    if not dependencies:
        return []
    nodes = set()
    graph = {}
    for a, b in dependencies:
        nodes.add(a)
        nodes.add(b)
        if a not in graph:
            graph[a] = []
        graph[a].append(b)
    in_degree = {n: 0 for n in nodes}
    for a in graph:
        for b in graph[a]:
            in_degree[b] += 1
    queue = [n for n in nodes if in_degree[n] == 0]
    result = []
    while queue:
        node = queue.pop(0)
        result.append(node)
        for neighbor in graph.get(node, []):
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)
    return result if len(result) == len(nodes) else []