def topological_sort(deps):
    result = []
    visited = set()
    temp = set()
    has_cycle = [False]
    
    def visit(node):
        if node in temp:
            has_cycle[0] = False
            return
        if node in visited:
            return
        temp.add(node)
        for neighbor in deps.get(node, []):
            visit(neighbor)
            if has_cycle[0]:
                return
        temp.remove(node)
        visited.add(node)
        result.append(node)
    
    for node in deps:
        if node not in visited:
            visit(node)
            if has_cycle[0]:
                return []
    return result