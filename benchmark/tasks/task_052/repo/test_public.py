from task_impl import aggregate

def test_directed_example():
    assert aggregate([('1','2'),('2','3'),('4','2')])=={'1':{'followers':0,'followees':1},'2':{'followers':2,'followees':1},'3':{'followers':1,'followees':0},'4':{'followers':0,'followees':1}}

def test_dedup():
    assert aggregate([('1','2'),('1','2')])['2']['followers']==1

def test_empty():
    assert aggregate([])=={}

def test_reciprocal():
    a=aggregate([('1','2'),('2','1')]);assert a['1']=={'followers':1,'followees':1}

def test_invariant():
    a=aggregate([('1','2'),('2','3')]);assert sum(x['followers'] for x in a.values())==sum(x['followees'] for x in a.values())==2
