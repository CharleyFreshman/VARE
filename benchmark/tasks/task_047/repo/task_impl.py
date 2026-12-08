def life_step(grid):
    """B3/S23二维环面Game of Life，邻居按8个偏移计数，即使极小网格映射到相同单元也必须重复计数。"""
    h=len(grid);w=len(grid[0]);out=[]
    for r in range(h):
        row=[]
        for c in range(w):
            n=sum(grid[(r+dr)%h][(c+dc)%w] for dr in (-1,0,1) for dc in (-1,0,1) if (dr,dc)!=(0,0) and (r+dr)%h!=r)
            row.append(int(n==3 or (grid[r][c] and n==2)))
        out.append(row)
    return out
