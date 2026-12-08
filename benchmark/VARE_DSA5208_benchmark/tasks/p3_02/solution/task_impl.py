def split(total,parts,index):
    """前total%parts个分块多分一个元素，返回(length,offset)。"""
    if parts<1 or not 0<=index<parts:raise ValueError('parts/index')
    base,extra=divmod(total,parts)
    return base+(index<extra),index*base+min(index,extra)
def blocks(height,width,proc_rows,proc_cols):
    """返回row-major rank顺序的(row_offset,col_offset,rows,cols)。"""
    out=[]
    for r in range(proc_rows):
        rh,ro=split(height,proc_rows,r)
        for c in range(proc_cols):
            cw,co=split(width,proc_cols,c)
            out.append((ro,co,rh,cw))
    return out
