def topological_sort(tasks):
    """对任务依赖进行拓扑排序
    tasks: 列表，每个元素是 (task, dependencies) 的元组
    返回: 排序后的任务列表，或字符串 'Cycle detected' 表示检测到循环
    """
    graph = {}
    in_degree = {}
    for task, deps in tasks:
        if task not in graph:
            graph[task] = []
            in_degree[task] = 0
        for dep in deps:
            if dep not in graph:
                graph[dep] = []
                in_degree[dep] = 0
            graph[dep].append(task)
            in_degree[task] += 1
    queue = [node for node in in_degree if in_degree[node] != 0]
    result = []
    while queue:
        node = queue.pop(0)
        result.append(node)
        for neighbor in graph[node]:
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)
    if len(result) != len(graph):
        return 'Cycle detected'
    return result