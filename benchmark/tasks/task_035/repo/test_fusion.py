import numpy as np

from fusion import blend, sinkhorn


def test_blend_normalizes_rows():
    a = np.array([[0.7, 0.3], [0.2, 0.8]])
    b = np.array([[0.4, 0.6], [0.9, 0.1]])
    out = blend([a, b], [1.0, 3.0])
    assert out.shape == a.shape
    assert np.allclose(out.sum(axis=1), 1.0)
    assert np.allclose(out, (a + 3.0 * b) / 4.0)


def test_blend_named_weights():
    a = np.array([[0.6, 0.4]])
    b = np.array([[0.1, 0.9]])
    out = blend([a, b], [0.45, 0.55])
    assert np.allclose(out, 0.45 * a + 0.55 * b, atol=1e-9)


def test_sinkhorn_uniform_stays_uniform():
    probs = np.full((4, 3), 1.0 / 3.0)
    out = sinkhorn(probs, np.array([1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0]))
    assert out.shape == probs.shape
    assert np.all(np.isfinite(out))
    assert np.allclose(out.sum(axis=1), 1.0)
    assert np.allclose(out, 1.0 / 3.0)


def test_sinkhorn_zero_column_stays_finite():
    probs = np.array([[0.0, 1.0], [0.0, 1.0]])
    out = sinkhorn(probs, np.array([0.1, 0.9]))
    assert np.all(np.isfinite(out))
    assert np.allclose(out.sum(axis=1), 1.0)


def test_sinkhorn_skewed_prior_moves_mass():
    probs = np.full((2, 2), 0.5)
    out = sinkhorn(probs, np.array([0.8, 0.2]))
    col_mean = out.mean(axis=0)
    assert col_mean[0] > col_mean[1]
    assert np.allclose(out.sum(axis=1), 1.0)
