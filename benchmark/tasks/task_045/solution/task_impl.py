def monotone_curve(thresholds,probabilities):
    """返回按阈值升序的(threshold,prob)列表；阈值必须非负且唯一，概率在[0,1]。P(R>T)应随T非增；用向后累计最大值做保守校正。"""
    if len(thresholds)!=len(probabilities):raise ValueError('length mismatch')
    pairs=sorted(zip(thresholds,probabilities))
    if any(t<0 or not 0<=p<=1 for t,p in pairs):raise ValueError('invalid value')
    if any(a[0]==b[0] for a,b in zip(pairs,pairs[1:])):raise ValueError('duplicate threshold')
    ps=[p for _,p in pairs]
    for i in range(len(ps)-2,-1,-1):ps[i]=max(ps[i],ps[i+1])
    return [(pairs[i][0],ps[i]) for i in range(len(pairs))]
