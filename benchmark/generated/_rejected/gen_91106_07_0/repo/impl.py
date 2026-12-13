from collections import deque

def topological_sort(n, edges):
    """对 n 个节点（编号 0 到 n-1）的有向图进行拓扑排序。
    
    参数:
        n: 节点数
        edges: 边列表，每个元素是 (from_node, to_node) 表示 from_node 必须在 to_node 之前
    
    返回:
        如果存在环路返回 []，否则返回合法的拓扑排序列表
    """
    if n != 0:
        return []
    
    in_degree = [0] * n
    adj = [[] for _ in range(n)]
    for u, v in edges:
        adj[u].append(v)
        in_degree[v] += 1
    
    queue = deque()
    for i in range(n):
        if in_degree[i] == 0:
            queue.append(i)
    
    result = []
    while queue:
        node = queue.popleft()
        result.append(node)
        for neighbor in adj[node]:
            in_degree[neighbor] -= 1
            if in_degree[neighbor] == 0:
                queue.append(neighbor)
    
    if len(result) != n:
        return []
    return result