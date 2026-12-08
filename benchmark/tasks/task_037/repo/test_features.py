import numpy as np
import pytest

from features import PCABankExtractor, conv_relu, learn_bank


def _toy(n=6, size=16, seed=1):
    return np.random.default_rng(seed).random((n, size, size))


def test_conv_relu_shape():
    out = conv_relu(_toy(3, 8), np.ones((2, 1, 3, 3)), 2)
    assert out.shape == (3, 2, 3, 3)
    assert (out >= 0).all()


def test_learn_bank_shape_and_norm():
    bank = learn_bank(_toy(), None, 4, k=3, patch_budget=64, rng=np.random.default_rng(0))
    assert bank.shape == (4, 1, 3, 3)
    assert np.allclose(np.linalg.norm(bank.reshape(4, -1), axis=1), 1.0)


def test_fit_transform_shape():
    ex = PCABankExtractor(n_filters=4, k=3, patch_budget=64, seed=0, layers=2)
    out = ex.fit(_toy()).transform(_toy())
    assert out.shape == (6, 4 * 3 * 3)


def test_transform_is_repeatable():
    ex = PCABankExtractor(n_filters=4, k=3, patch_budget=64, seed=0, layers=2)
    ex.fit(_toy())
    assert np.array_equal(ex.transform(_toy()), ex.transform(_toy()))


def test_transform_requires_fit():
    ex = PCABankExtractor(n_filters=2, k=3, patch_budget=16)
    with pytest.raises(RuntimeError):
        ex.transform(_toy())
