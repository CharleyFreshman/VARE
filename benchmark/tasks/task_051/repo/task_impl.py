def parse_lines(lines):
    edges=[]
    total=0
    for line in lines:
        total+=1
        parts=line.split()
        if len(parts)>=2 and parts[0].isdigit() and parts[1].isdigit():
            edges.append((parts[0],parts[1]))
    return edges, {'total_lines':total,'valid_lines':len(edges),'invalid_lines':total-len(edges)}
