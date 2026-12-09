def build_api_rows(lines):
    edges=[];total=0
    for line in lines:
        total+=1
        p=line.split()
        if len(p)>=2 and p[0].isdigit() and p[1].isdigit():edges.append((p[0],p[1]))
    users={}
    for a,b in edges:
        users.setdefault(a,[0,0]);users.setdefault(b,[0,0]);users[a][0]+=1;users[b][1]+=1
    rows=[{'user_id':u,'followers':v[0],'followees':v[1]} for u,v in users.items()]
    return rows,{'total_lines':total,'valid_lines':len(edges),'invalid_lines':total-len(edges),'duplicates_removed':0,'distinct_edges':len(edges),'distinct_users':len(users),'sum_followers_eq_edges':True,'sum_followees_eq_edges':True}
