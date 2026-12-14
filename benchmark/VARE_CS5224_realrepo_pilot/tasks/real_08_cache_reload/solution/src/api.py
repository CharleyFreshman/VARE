
from collections import OrderedDict
CACHE=OrderedDict()
def analyse(df,entity,year):
    return {"entity":entity,"year":year,"value":df["value"]}
def cached_analysis(df,entity,year,tenant):
    # BUG: cache identity ignores the datasource object/version.
    key=(id(df),tenant,entity,year)
    if key in CACHE: return CACHE[key]
    result=analyse(df,entity,year); CACHE[key]=result
    return result
