import numpy as np
import pytest

from features import PCABankExtractor

CFG = dict(n_filters=4, k=3, patch_budget=64, seed=7, layers=2)


def _toy(n=6, size=16, seed=1):
    return np.random.default_rng(seed).random((n, size, size))


def test_transform_reuses_fitted_bank():
    ex = PCABankExtractor(**CFG).fit(_toy(seed=1))
    before = [bank.tobytes() for bank in ex.banks_]
    ex.transform(_toy(seed=2))
    ex.transform(_toy(seed=3))
    assert [bank.tobytes() for bank in ex.banks_] == before


def test_two_instances_reproducible():
    train = _toy(seed=1)
    other = _toy(seed=2)
    a = PCABankExtractor(**CFG).fit(train).transform(other)
    b = PCABankExtractor(**CFG).fit(train).transform(other)
    assert np.array_equal(a, b)


def test_cache_key_depends_on_training_data():
    k1 = PCABankExtractor(**CFG).fit(_toy(seed=1)).cache_key()
    k2 = PCABankExtractor(**CFG).fit(_toy(seed=2)).cache_key()
    assert k1 != k2


def test_cache_key_contains_config():
    key = PCABankExtractor(**CFG).fit(_toy(seed=1)).cache_key()
    for token in ("n_filters=4", "k=3", "patch_budget=64", "seed=7", "layers=2"):
        assert token in key
    assert len(key.split("#")[-1]) >= 8


def test_cache_key_requires_fit():
    with pytest.raises(RuntimeError):
        PCABankExtractor(**CFG).cache_key()


def test_empty_input_rejected():
    ex = PCABankExtractor(**CFG).fit(_toy(seed=1))
    with pytest.raises(ValueError):
        ex.transform(np.empty((0, 16, 16)))
    with pytest.raises(ValueError):
        PCABankExtractor(**CFG).fit(np.empty((0, 16, 16)))


def test_bad_shape_rejected():
    ex = PCABankExtractor(**CFG).fit(_toy(seed=1))
    with pytest.raises(ValueError):
        ex.transform(np.zeros((4, 8)))
    with pytest.raises(ValueError):
        ex.transform(np.zeros((2, 2, 2)))


def test_inputs_not_mutated():
    train = _toy(seed=1)
    train_copy = train.copy()
    ex = PCABankExtractor(**CFG).fit(train)
    assert np.array_equal(train, train_copy)
    batch = _toy(seed=4)
    batch_copy = batch.copy()
    ex.transform(batch)
    assert np.array_equal(batch, batch_copy)


def test_bank_count_and_dependence_on_train_data():
    ex = PCABankExtractor(**CFG).fit(_toy(seed=1))
    assert len(ex.banks_) == CFG["layers"]
    probe = _toy(seed=5)
    a = PCABankExtractor(**CFG).fit(_toy(seed=1)).transform(probe)
    b = PCABankExtractor(**CFG).fit(_toy(seed=2)).transform(probe)
    assert a.shape == b.shape == (6, CFG["n_filters"] * 3 * 3)
    assert not np.array_equal(a, b)
