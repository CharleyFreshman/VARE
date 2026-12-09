from task_impl import aggregate
import random

def test_self_loop():
    assert aggregate([('1','1')])=={'1':{'followers':1,'followees':1}}

def test_leading_zero_distinct():
    assert len(aggregate([('01','1')]))==2

def test_duplicate_reverse_not_deduped():
    a=aggregate([('1','2'),('2','1'),('1','2')]);assert a['1']=={'followers':1,'followees':1}

def test_random_invariant():
    rng=random.Random(4);e=[(str(rng.randrange(12)),str(rng.randrange(12))) for _ in range(300)];a=aggregate(e)
    assert sum(v['followers'] for v in a.values())==sum(v['followees'] for v in a.values())==len(set(e))

def test_generator():
    assert aggregate(iter([('x','y')]))['x']['followees']==1
