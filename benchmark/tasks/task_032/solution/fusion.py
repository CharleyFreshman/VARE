def rrf_fuse(lanes, weights=None, k=60, top_k=5):
    lanes = [list(lane) for lane in lanes]
    if weights is None:
        weights = [1.0] * len(lanes)
    weights = list(weights)
    if len(weights) != len(lanes):
        raise ValueError("weights 长度必须与 lanes 一致")
    if any(w < 0 for w in weights):
        raise ValueError("weights 不能为负")
    if k < 0:
        raise ValueError("k 必须非负")
    if top_k <= 0:
        raise ValueError("top_k 必须为正整数")
    scores = {}
    first = {}
    for li, lane in enumerate(lanes):
        seen = set()
        for rank, key in enumerate(lane, 1):
            key = tuple(key)
            if key in seen:
                continue
            seen.add(key)
            if key not in first:
                first[key] = len(first)
            scores[key] = scores.get(key, 0.0) + weights[li] / (k + rank)
    order = sorted(scores.items(), key=lambda kv: (-kv[1], first[kv[0]]))
    return [{"review_id": key[0], "section_name": key[1], "score": score, "rank": i}
            for i, (key, score) in enumerate(order[:top_k], 1)]


class HybridRetriever:
    def __init__(self, bm25, dense, weights=(1.0, 1.0), k=60, top_k=5, mode="hybrid"):
        self.bm25 = bm25
        self.dense = dense
        self.weights = tuple(weights)
        self.k = k
        self.top_k = top_k
        self.mode = mode

    def search(self, statement):
        lanes = [list(self.bm25(statement))]
        weights = [self.weights[0]]
        if self.mode != "bm25":
            try:
                lanes.append(list(self.dense(statement)))
                weights.append(self.weights[1])
            except Exception:
                pass
        return rrf_fuse(lanes, weights=weights, k=self.k, top_k=self.top_k)
