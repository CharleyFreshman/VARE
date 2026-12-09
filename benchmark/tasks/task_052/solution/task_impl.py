def aggregate(edges):
    out={}
    for a,b in set(edges):
        out.setdefault(a,{'followers':0,'followees':0})
        out.setdefault(b,{'followers':0,'followees':0})
        out[a]['followees']+=1
        out[b]['followers']+=1
    return out
