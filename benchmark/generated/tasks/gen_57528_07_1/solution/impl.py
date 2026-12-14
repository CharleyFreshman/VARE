from collections import deque

def topological_sort(tasks, dependencies):
    """对任务进行拓扑排序，返回合法的执行顺序。
    
    参数:
        tasks: 任务列表
        dependencies: 依赖关系列表，每个元素是 (task, prerequisite) 的元组，表示 task 必须在 prerequisite 之后执行
    
    返回:
        合法的执行顺序列表，如果不存在这样的顺序则返回空列表
    """
    if not tasks:
        return []
    
    # 构建邻接表和入度计数
    graph = {task: [] for task in tasks}
    in_degree = {task: 0 for task in tasks}
    
    for task, prereq in dependencies:
        if task in graph and prereq in graph:
            graph[prereq].append(task)
            in_degree[task] += 1
    
    # 使用 Kahn 算法进行拓扑排序
    queue = deque([task for task in tasks if in_degree[task] == 0])
    result = []
    
    while queue:
        current = queue.popleft()
        result.append(current)
        for neighbor in graph[current]:
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)
    
    # 检查是否所有任务都被处理
    if len(result) != len(tasks):
        return []
    
    return result