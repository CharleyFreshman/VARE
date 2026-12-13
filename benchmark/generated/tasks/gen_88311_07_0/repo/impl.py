from typing import List, Dict, Set

def topological_sort(tasks: List[str], dependencies: Dict[str, List[str]]) -> List[str]:
    """对任务列表进行拓扑排序。
    
    Args:
        tasks: 任务名称列表
        dependencies: 依赖字典，key为任务名，value为该任务依赖的任务列表
    
    Returns:
        拓扑排序后的任务列表，若存在循环依赖返回空列表
    """
    result = []
    in_degree = {task: 0 for task in tasks}
    
    for task, deps in dependencies.items():
        for dep in deps:
            if dep in in_degree:
                in_degree[task] += 1
    
    queue = [task for task in tasks if in_degree[task] != 0]
    
    while queue:
        current = queue.pop(0)
        result.append(current)
        
        for task in tasks:
            if current in dependencies.get(task, []):
                in_degree[task] -= 1
                if in_degree[task] == 0:
                    queue.append(task)
    
    if len(result) != len(tasks):
        return []
    
    return result