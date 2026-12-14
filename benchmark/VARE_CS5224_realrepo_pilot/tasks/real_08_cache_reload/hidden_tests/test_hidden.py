
from api import CACHE,cached_analysis
def test_new_datasource_object_misses_old_cache():
    CACHE.clear()
    old={"value":1}; new={"value":2}
    assert cached_analysis(old,"A",2025,"t")["value"]==1
    assert cached_analysis(new,"A",2025,"t")["value"]==2
    assert len(CACHE)==2
