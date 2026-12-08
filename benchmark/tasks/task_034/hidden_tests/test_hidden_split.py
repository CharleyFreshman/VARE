import copy

import pytest

from split import group_split


def _make(doc, variant, label=1):
    return {"label": label, "source_document_id": doc, "text": f"{doc}#{variant}"}


def test_repeated_document_id_stays_together():
    rows = [
        _make("d1", 0),
        _make("d1", 1),
        _make("d1", 2),
        _make("d2", 0),
        _make("d2", 1),
        _make("d3", 0),
        _make("d3", 1),
    ]
    train, val = group_split(rows)
    train_docs = {row["source_document_id"] for row in train}
    val_docs = {row["source_document_id"] for row in val}
    assert not (train_docs & val_docs)
    assert len(train) + len(val) == len(rows)


def test_imbalanced_labels_split_ok():
    rows = [_make(f"attack{i}", 0, label=1) for i in range(6)]
    rows += [_make(f"benign{i}", 0, label=0) for i in range(12)]
    train, val = group_split(rows, test_size=0.5, seed=1)
    train_docs = {row["source_document_id"] for row in train}
    val_docs = {row["source_document_id"] for row in val}
    assert not (train_docs & val_docs)
    assert len(train) + len(val) == 18


def test_single_group_raises():
    with pytest.raises(ValueError):
        group_split([_make("only", 0), _make("only", 1)])


def test_missing_document_id_raises():
    with pytest.raises(ValueError):
        group_split([_make("d1", 0), {"label": 0, "text": "x"}, _make("d2", 0)])
    with pytest.raises(ValueError):
        group_split([_make("d1", 0), {"label": 0, "source_document_id": "", "text": "x"}])


def test_empty_raises():
    with pytest.raises(ValueError):
        group_split([])


def test_same_seed_identical():
    rows = [_make(f"doc{i}", variant) for i in range(5) for variant in range(3)]
    assert group_split(rows, seed=99) == group_split(rows, seed=99)


def test_different_seed_still_clean():
    rows = [_make(f"doc{i}", variant) for i in range(10) for variant in range(2)]
    for seed in (0, 1, 7):
        train, val = group_split(rows, test_size=0.3, seed=seed)
        train_docs = {row["source_document_id"] for row in train}
        val_docs = {row["source_document_id"] for row in val}
        assert not (train_docs & val_docs)
        assert len(train_docs) + len(val_docs) == 10
        assert len(val_docs) == 3


def test_validation_group_count():
    rows = [_make(f"doc{i}", 0) for i in range(8)]
    train, val = group_split(rows, test_size=0.25, seed=3)
    assert len({row["source_document_id"] for row in val}) == 2
    assert len({row["source_document_id"] for row in train}) == 6


def test_rows_not_mutated():
    rows = [_make(f"doc{i}", variant) for i in range(4) for variant in range(2)]
    snapshot = copy.deepcopy(rows)
    group_split(rows, test_size=0.5, seed=5)
    assert rows == snapshot
