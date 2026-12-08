from collections import defaultdict
from statistics import median
def speedups(rows):
    """按(W,H,steps,hardware)匹配串行基线；并行分组还需mode,ranks,threads,decomp,comm；使用kernel_seconds中位数，输出字典键到speedup。"""
    serial=defaultdict(list);parallel=defaultdict(list)
    for r in rows:
        base=tuple(r[k] for k in ('W','H','steps','hardware'))
        if r['mode']=='serial':serial[base].append(float(r['kernel_seconds']))
        else:parallel[base+tuple(r[k] for k in ('mode','ranks','threads','decomp','comm'))].append(float(r['kernel_seconds']))
    out={}
    for key,times in parallel.items():
        baseline=serial.get(key[:4])
        if baseline and median(times)>0:out[key]=median(baseline)/median(times)
    return out
