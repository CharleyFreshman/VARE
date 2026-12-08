from split import group_split


def _rows():
    rows = []
    for group in ("doc_a", "doc_b", "doc_c"):
        for variant in range(2):
            rows.append(
                {
                    "label": 1 if group == "doc_a" else 0,
                    "source_document_id": group,
                    "text": f"{group} variant {variant}",
                }
            )
    return rows


def test_no_group_leakage():
    train, val = group_split(_rows(), test_size=0.25, seed=42)
    train_docs = {row["source_document_id"] for row in train}
    val_docs = {row["source_document_id"] for row in val}
    assert train_docs and val_docs
    assert not (train_docs & val_docs)


def test_samples_conserved():
    rows = _rows()
    train, val = group_split(rows, test_size=0.25, seed=42)
    assert len(train) + len(val) == len(rows)
    assert {row["text"] for row in train + val} == {row["text"] for row in rows}


def test_same_seed_reproducible():
    rows = _rows()
    first_train, first_val = group_split(rows, test_size=0.25, seed=7)
    second_train, second_val = group_split(rows, test_size=0.25, seed=7)
    assert [row["text"] for row in first_train] == [row["text"] for row in second_train]
    assert [row["text"] for row in first_val] == [row["text"] for row in second_val]
