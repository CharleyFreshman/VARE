"""端到端：定位证据段 → 规则判定，输出标签与证据。"""
from pathlib import Path

from judge import rule_label
from locate import Locator
from parsing import load_corpus

CORPUS = Path(__file__).with_name("corpus.csv")


def verify(statement, corpus_path=None):
    units, doc_text, doc_pos = load_corpus(corpus_path or CORPUS)
    locator = Locator(units, doc_text, doc_pos)
    best, ctx = locator.locate(statement)
    return {
        "label": rule_label(statement, ctx),
        "doc_id": best[0],
        "section": best[1],
        "evidence": best[2],
        "candidates": [c[2] for c in ctx],
    }


if __name__ == "__main__":
    import json
    import sys

    print(json.dumps(verify(sys.argv[1]), ensure_ascii=False, indent=2))
