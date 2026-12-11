"""BM25 打分：章节级与文献级检索共用。"""
import math
from collections import Counter


class BM25:
    def __init__(self, docs_tokens, k1=0.8, b=0.5):
        self.k1, self.b = k1, b
        self.N = len(docs_tokens)
        self.doc_len = [len(t) for t in docs_tokens]
        self.avgdl = sum(self.doc_len) / max(self.N, 1)
        self.tfs = [Counter(t) for t in docs_tokens]
        df = Counter()
        for tf in self.tfs:
            df.update(tf.keys())
        self.idf = {t: math.log(1 + (self.N - n + 0.5) / (n + 0.5)) for t, n in df.items()}

    def score_one(self, q, i):
        tf = self.tfs[i]
        norm = self.k1 * (1 - self.b + self.b * self.doc_len[i] / self.avgdl)
        s = 0.0
        for t in q:
            f = tf.get(t)
            if f:
                s += self.idf.get(t, 0.0) * f * (self.k1 + 1) / (f + norm)
        return s
