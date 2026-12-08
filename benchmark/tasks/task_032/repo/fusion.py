def rrf_fuse(lanes, weights=None, k=60, top_k=5):
    if not lanes:
        return []
    if weights is None:
        weights = [1.0] * len(lanes)
    agg = {}
    for li, lane in enumerate(lanes):
        n = len(lane)
        for rank, key in enumerate(lane, 1):
            name = key[1]
            agg[name] = agg.get(name, 0.0) + weights[li] * (n - rank + 1)
    order = sorted(agg.items(), key=lambda kv: -kv[1])[:top_k]
    return [{"review_id": None, "section_name": name, "score": score, "rank": i}
            for i, (name, score) in enumerate(order, 1)]


class HybridRetriever:
    def __init__(self, bm25, dense, weights=(1.0, 1.0), k=60, top_k=5, mode="hybrid"):
        self.bm25 = bm25
        self.dense = dense
        self.weights = tuple(weights)
        self.k = k
        self.top_k = top_k
        self.mode = mode

    def search(self, statement):
        lanes = [list(self.bm25(statement)), list(self.dense(statement))]
        return rrf_fuse(lanes, weights=list(self.weights), k=self.k, top_k=self.top_k)
