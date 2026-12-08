from collections import defaultdict,Counter
def summarize(rows):
    """按model/scenario/read_cl/write_cl分组，输出每组trials、timeouts、violations、availability_failure_rate；TIMEOUT和UNAVAILABLE均算不可用。"""
    groups=defaultdict(list)
    for r in rows:
        key=tuple(str(r[k]).upper() for k in ('model','scenario','read_cl','write_cl'))
        groups[key].append(r)
    result={}
    for key,items in groups.items():
        c=Counter(x['outcome'] for x in items)
        result[key]={'trials':len(items),'timeouts':c['TIMEOUT'],'violations':c['VIOLATION'],
                     'availability_failure_rate':(c['TIMEOUT']+c['UNAVAILABLE'])/len(items)}
    return result
