import numpy as np


def _as_matrix(values, name):
    arr = np.asarray(values, dtype=float)
    if arr.ndim != 2:
        raise ValueError(f"{name} 需要二维矩阵")
    if not np.all(np.isfinite(arr)):
        raise ValueError(f"{name} 含非有限值")
    if np.any(arr < 0):
        raise ValueError(f"{name} 含负数")
    if arr.shape[0] and np.any(arr.sum(axis=1) <= 0):
        raise ValueError(f"{name} 存在行和不为正的行")
    return arr


def _as_prior(prior, columns):
    arr = np.asarray(prior, dtype=float)
    if arr.ndim != 1 or arr.shape[0] != columns:
        raise ValueError("先验长度与列数不一致")
    if not np.all(np.isfinite(arr)) or np.any(arr < 0) or arr.sum() <= 0:
        raise ValueError("先验必须是非负且和为正的有限向量")
    return arr / arr.sum()


def blend(model_probs, weights):
    if not model_probs:
        raise ValueError("model_probs 不能为空")
    mats = [_as_matrix(probs, "model_probs") for probs in model_probs]
    shape = mats[0].shape
    for mat in mats[1:]:
        if mat.shape != shape:
            raise ValueError("各模型概率矩阵形状不一致")
    w = np.atleast_1d(np.asarray(weights, dtype=float))
    if w.ndim != 1 or w.shape[0] != len(mats):
        raise ValueError("权重数量与模型数量不一致")
    if not np.all(np.isfinite(w)) or np.any(w < 0):
        raise ValueError("权重必须是非负有限值")
    total = np.zeros(shape, dtype=float)
    for mat, weight in zip(mats, w):
        total = total + mat * weight
    rows = total.sum(axis=1, keepdims=True)
    if np.any(rows <= 0):
        raise ValueError("加权结果存在行和不为正的行")
    return total / rows


def sinkhorn(probs, prior, iters=500, tol=1e-6):
    arr = _as_matrix(probs, "probs")
    target = _as_prior(prior, arr.shape[1])
    out = arr.copy()
    if out.shape[0] == 0:
        return out
    prev = None
    for _ in range(iters):
        col = np.maximum(out.mean(axis=0), 1e-12)
        if prev is not None and np.max(np.abs(col - prev)) < tol:
            break
        prev = col
        out = out * (target / col)
        out = out / np.maximum(out.sum(axis=1, keepdims=True), 1e-12)
    return out / np.maximum(out.sum(axis=1, keepdims=True), 1e-12)


def diagnose(probs):
    arr = _as_matrix(probs, "probs")
    n = int(arr.shape[0])
    if n == 0:
        return {"n": 0, "prior_before": [], "prior_after": []}
    before = (arr / arr.sum(axis=1, keepdims=True)).mean(axis=0)
    after = sinkhorn(arr, before).mean(axis=0)
    return {
        "n": n,
        "prior_before": [float(value) for value in before],
        "prior_after": [float(value) for value in after],
    }
