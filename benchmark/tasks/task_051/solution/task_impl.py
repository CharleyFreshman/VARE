def parse_lines(lines):
    edges=[]
    total=0
    for line in lines:
        total+=1
        parts=line.split()
        if len(parts)==2 and all(p.isascii() and p.isdecimal() for p in parts):
            edges.append(tuple(parts))
    return edges, {'total_lines':total,'valid_lines':len(edges),'invalid_lines':total-len(edges)}
