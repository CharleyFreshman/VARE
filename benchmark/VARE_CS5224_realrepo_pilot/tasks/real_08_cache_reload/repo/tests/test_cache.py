from api import CACHE,cached_analysis
def test_repeat_read_hits_cache():
    CACHE.clear(); df={"value":1}
    a=cached_analysis(df,"A",2025,"t"); df["value"]=99
    b=cached_analysis(df,"A",2025,"t")
    assert a==b=={"entity":"A","year":2025,"value":1}
def test_tenants_do_not_share_cache():
    CACHE.clear(); df={"value":1}
    assert cached_analysis(df,"A",2025,"a") == cached_analysis(df,"A",2025,"b")
    assert len(CACHE)==2
def test_new_datasource_object_misses_old_cache():
    CACHE.clear(); old={"value":1}; new={"value":2}
    assert cached_analysis(old,"A",2025,"t")["value"]==1
    assert cached_analysis(new,"A",2025,"t")["value"]==2
