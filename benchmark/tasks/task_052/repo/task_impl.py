def aggregate(edges):
    out={}
    for a,b in edges:
        out.setdefault(a,{'followers':0,'followees':0})
        out.setdefault(b,{'followers':0,'followees':0})
        out[a]['followers']+=1
        out[b]['followees']+=1
    return out
