def build_api_rows(lines):
    edges=[];total=0
    for line in lines:
        total+=1
        p=line.split()
        if len(p)==2 and all(x.isascii() and x.isdecimal() for x in p):edges.append(tuple(p))
    unique=set(edges);users={}
    for a,b in unique:
        users.setdefault(a,[0,0]);users.setdefault(b,[0,0]);users[a][1]+=1;users[b][0]+=1
    rows=[{'user_id':u,'followers':users[u][0],'followees':users[u][1]} for u in sorted(users)]
    sf=sum(x['followers'] for x in rows);se=sum(x['followees'] for x in rows)
    return rows,{'total_lines':total,'valid_lines':len(edges),'invalid_lines':total-len(edges),'duplicates_removed':len(edges)-len(unique),'distinct_edges':len(unique),'distinct_users':len(users),'sum_followers_eq_edges':sf==len(unique),'sum_followees_eq_edges':se==len(unique)}
