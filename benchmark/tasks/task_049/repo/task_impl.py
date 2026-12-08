DIRECTIONS=('N','S','W','E','NW','NE','SW','SE')
def neighbours(proc_rows,proc_cols,rank):
    """返回方向到rank的映射。进程网格为环面；允许不同方向指向同一rank，不能按rank去重。"""
    if proc_rows<1 or proc_cols<1 or not 0<=rank<proc_rows*proc_cols:raise ValueError('shape/rank')
    r,c=divmod(rank,proc_cols)
    delta={'N':(-1,0),'S':(1,0),'W':(0,-1),'E':(0,1),'NW':(-1,-1),'NE':(-1,1),'SW':(1,-1),'SE':(1,1)}
    return {k:((r+dr)%proc_rows)*proc_cols+(c+dc)%proc_cols for k,(dr,dc) in delta.items() if (r+dr)%proc_rows!=r}
