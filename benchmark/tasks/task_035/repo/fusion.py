import numpy as np


def blend(model_probs, weights):
    total = None
    for probs, weight in zip(model_probs, weights):
        scaled = np.asarray(probs, dtype=float) * weight
        total = scaled if total is None else total + scaled
    return total


def sinkhorn(probs, prior, iters=500, tol=1e-6):
    out = np.asarray(probs, dtype=float)
    prior = np.asarray(prior, dtype=float)
    for _ in range(iters):
        col = out.mean(axis=0)
        out = out * (prior / col)
        out = out / out.sum(axis=1, keepdims=True)
    return out
