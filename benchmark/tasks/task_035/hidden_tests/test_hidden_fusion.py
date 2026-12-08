import numpy as np
import pytest

from fusion import blend, diagnose, sinkhorn


def _probs():
    return np.array([[0.9, 0.1], [0.3, 0.7], [0.5, 0.5]])


def test_nan_rejected():
    bad = _probs()
    bad[0, 0] = np.nan
    with pytest.raises(ValueError):
        blend([bad], [1.0])
    with pytest.raises(ValueError):
        sinkhorn(bad, [0.5, 0.5])


def test_inf_and_negative_rejected():
    with pytest.raises(ValueError):
        blend([np.array([[np.inf, 0.0]])], [1.0])
    with pytest.raises(ValueError):
        sinkhorn(np.array([[-0.1, 1.1]]), [0.5, 0.5])


def test_shape_mismatch_rejected():
    with pytest.raises(ValueError):
        blend([np.full((2, 2), 0.5), np.full((2, 3), 1.0 / 3.0)], [1.0, 1.0])
    with pytest.raises(ValueError):
        sinkhorn(np.full((2, 3), 1.0 / 3.0), [0.5, 0.5])


def test_zero_prior_rejected():
    with pytest.raises(ValueError):
        sinkhorn(np.full((2, 2), 0.5), [0.0, 0.0])


def test_weight_errors_rejected():
    model = np.full((1, 2), 0.5)
    with pytest.raises(ValueError):
        blend([model, model], [1.0, -1.0])
    with pytest.raises(ValueError):
        blend([model], [1.0, 0.5])


def test_tiny_probs_stay_finite():
    out = sinkhorn(np.full((3, 2), 1e-12), [0.7, 0.3])
    assert np.all(np.isfinite(out))
    assert np.allclose(out.sum(axis=1), 1.0)
    assert np.allclose(out.mean(axis=0), [0.7, 0.3], atol=1e-3)


def test_repeatable():
    probs = _probs()
    first = sinkhorn(probs, [0.6, 0.4])
    second = sinkhorn(probs, [0.6, 0.4])
    assert np.array_equal(first, second)


def test_diagnose_report():
    report = diagnose(_probs())
    assert set(report) == {"n", "prior_before", "prior_after"}
    assert report["n"] == 3
    assert len(report["prior_before"]) == 2
    assert abs(sum(report["prior_before"]) - 1.0) < 1e-9
    assert abs(sum(report["prior_after"]) - 1.0) < 1e-9


def test_empty_matrix():
    zero = np.zeros((0, 2))
    assert blend([zero, zero], [1.0, 1.0]).shape == (0, 2)
    assert sinkhorn(zero, [0.5, 0.5]).shape == (0, 2)
    report = diagnose(zero)
    assert report["n"] == 0
    assert report["prior_before"] == [] and report["prior_after"] == []


def test_inputs_not_mutated():
    probs = _probs()
    other = np.array([[0.2, 0.8], [0.6, 0.4], [0.4, 0.6]])
    prior = np.array([0.6, 0.4])
    snapshots = [item.copy() for item in (probs, other, prior)]
    blend([probs, other], [0.5, 0.5])
    sinkhorn(probs, prior)
    diagnose(probs)
    for item, snapshot in zip((probs, other, prior), snapshots):
        assert np.array_equal(item, snapshot)
