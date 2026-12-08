from datetime import timedelta
def purged_split(times,cutoff,horizon_minutes=30):
    """给定时间序列和cutoff，返回(train_indices,test_indices)。训练样本的未来标签窗口必须严格早于cutoff，测试从cutoff开始。"""
    delta=timedelta(minutes=horizon_minutes)
    train=[i for i,t in enumerate(times) if t+delta<cutoff]
    test=[i for i,t in enumerate(times) if t>=cutoff]
    return train,test
