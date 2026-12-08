import random


def group_split(rows, test_size=0.25, seed=42):
    groups = {}
    for row in rows:
        doc = row.get("source_document_id")
        if doc is None or (isinstance(doc, str) and not doc.strip()):
            raise ValueError(f"缺少 source_document_id: {row.get('text')!r}")
        groups.setdefault(doc, []).append(row)
    if len(groups) < 2:
        raise ValueError("至少需要 2 个 source_document_id 分组")

    doc_ids = sorted(groups, key=str)
    random.Random(seed).shuffle(doc_ids)
    n_val = max(1, round(len(doc_ids) * test_size))
    n_val = min(n_val, len(doc_ids) - 1)
    val_docs = set(doc_ids[:n_val])

    train, val = [], []
    for row in rows:
        (val if row["source_document_id"] in val_docs else train).append(row)
    return train, val
