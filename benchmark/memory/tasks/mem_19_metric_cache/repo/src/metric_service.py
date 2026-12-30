def compute_metric(metric_store, project, feed_id, epoch, rows, now, compute):
    cached = metric_store.get(project, feed_id, epoch, now)
    if cached is not None:
        return cached
    value = compute(rows)
    metric_store.put(project, feed_id, epoch, value, now)
    return value
