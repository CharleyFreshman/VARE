import math
import re
from collections import Counter

TOKEN_RE = re.compile(r"[a-z0-9]+")
DOC_W = 0.2
CTX = 3


def tokenize(text):
    return TOKEN_RE.findall(text.lower())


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


class Locator:
    def __init__(self, docs):
        self.docs = docs
        self.units = [(d["review_id"], s["name"], s["text"])
                      for d in docs for s in d.get("sections", [])]
        self.by_doc = []
        start = 0
        for d in docs:
            n = len(d.get("sections", []))
            self.by_doc.append(list(range(start, start + n)))
            start += n
        self.secbm = BM25([tokenize(u[2]) for u in self.units])
        self.docbm = BM25([tokenize(f"{d.get('title', '')} {d.get('abstract', '')}") for d in docs])

    def _scores(self, statement):
        q = set(tokenize(statement))
        return q, [self.secbm.score_one(q, i) for i in range(self.secbm.N)]

    def _doc_scores(self, q, sec):
        return [(max(sec[i] for i in idxs) + DOC_W * self.docbm.score_one(q, p)) if idxs else -1.0
                for p, idxs in enumerate(self.by_doc)]

    def locate(self, statement):
        q, sec = self._scores(statement)
        doc = self._doc_scores(q, sec)
        p = max(range(len(doc)), key=doc.__getitem__)
        inner = max(self.by_doc[p], key=sec.__getitem__)
        order = sorted(range(len(sec)), key=sec.__getitem__, reverse=True)[:CTX]
        return self.units[inner], [self.units[i] for i in order]

    def rank(self, statement, top_k=5):
        if top_k <= 0:
            raise ValueError("top_k 必须为正整数")
        if not self.docs:
            raise ValueError("文献语料为空")
        q, sec = self._scores(statement)
        docs = []
        for p, idxs in enumerate(self.by_doc):
            if not idxs:
                continue
            best = max(idxs, key=sec.__getitem__)
            docs.append((p, best, sec[best] + DOC_W * self.docbm.score_one(q, p)))
        order = sorted(range(len(docs)), key=lambda i: -docs[i][2])[:top_k]
        out = []
        for rank, i in enumerate(order, 1):
            _, best, score = docs[i]
            rid, name, _ = self.units[best]
            out.append({"review_id": rid, "section_name": name,
                        "section_score": sec[best], "document_score": score, "rank": rank})
        return out
