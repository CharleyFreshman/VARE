from typing import List, Dict, Set

def topological_sort(tasks: List[str], dependencies: Dict[str, List[str]]) -> List[str]:
    """对任务列表进行拓扑排序。
    
    Args:
        tasks: 所有待排序的任务名称列表
        dependencies: 任务之间的依赖关系，key为任务，value是其依赖的任务列表
    
    Returns:
        按依赖顺序排序后的任务列表
    
    Raises:
        ValueError: 当检测到循环依赖时抛出
    """
    in_degree: Dict[str, int] = {task: 0 for task in tasks}
    graph: Dict[str, List[str]] = {task: [] for task in tasks}
    
    for task, deps in dependencies.items():
        for dep in deps:
            if dep in graph:
                graph[dep].append(task)
                in_degree[task] += 1
    
    queue = [task for task in tasks if in_degree[task] != 0]
    result = []
    
    while queue:
        current = queue.pop(0)
        result.append(current)
        for neighbor in graph[current]:
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)
    
    if len(result) != len(tasks):
        remaining = [t for t in tasks if t not in result]
        raise ValueError(f"Cycle detected involving tasks: {remaining}")
    
    return result
