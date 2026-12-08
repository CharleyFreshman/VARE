import random


def _doc_key(row, index):
    return row.get("source_document_id") or index


def group_split(rows, test_size=0.25, seed=42):
    order = sorted(range(len(rows)), key=lambda i: _doc_key(rows[i], i))
    random.Random(seed).shuffle(order)
    n_val = max(1, round(len(rows) * test_size)) if rows else 0
    val_index = set(order[:n_val])
    train, val = [], []
    for index, row in enumerate(rows):
        (val if index in val_index else train).append(row)
    return train, val
