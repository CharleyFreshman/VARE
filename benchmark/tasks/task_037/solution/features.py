import hashlib

import numpy as np


def _as_nchw(x):
    arr = np.asarray(x, dtype=np.float64)
    if arr.ndim == 3:
        arr = arr[:, None]
    if arr.ndim != 4:
        raise ValueError("输入必须是 (N,H,W) 或 (N,C,H,W)")
    if arr.size == 0:
        raise ValueError("输入不能为空")
    return arr


def conv_relu(x, bank, stride):
    arr = _as_nchw(x)
    kernel = np.asarray(bank, dtype=np.float64)
    if kernel.ndim != 4:
        raise ValueError("bank 必须是 (F,C,k,k)")
    if stride <= 0:
        raise ValueError("stride 必须为正")
    c = arr.shape[1]
    f, kc, kh, kw = kernel.shape
    if kc != c:
        raise ValueError(f"通道数不匹配: {kc} != {c}")
    if arr.shape[2] < kh or arr.shape[3] < kw:
        raise ValueError("输入尺寸小于卷积核")
    win = np.lib.stride_tricks.sliding_window_view(arr, (kh, kw), axis=(2, 3))
    win = win[:, :, ::stride, ::stride]
    out = np.einsum("nchwkl,fckl->nfhw", win, kernel)
    return np.maximum(out, 0.0)


def learn_bank(x, prev, n_filters, k=5, patch_budget=500, rng=None):
    arr = _as_nchw(x)
    if n_filters <= 0:
        raise ValueError("n_filters 必须为正")
    if k <= 0:
        raise ValueError("k 必须为正")
    c = arr.shape[1]
    if arr.shape[2] < k or arr.shape[3] < k:
        raise ValueError("图像尺寸小于卷积核")
    if n_filters > c * k * k:
        raise ValueError("n_filters 超过 patch 维度")
    rng = rng if isinstance(rng, np.random.Generator) else np.random.default_rng(rng)
    win = np.lib.stride_tricks.sliding_window_view(arr, (k, k), axis=(2, 3))
    win = win.transpose(0, 2, 3, 1, 4, 5)
    patches = win.reshape(-1, c * k * k)
    budget = min(int(patch_budget), patches.shape[0])
    if budget < patches.shape[0]:
        patches = patches[rng.choice(patches.shape[0], size=budget, replace=False)]
    patches = patches - patches.mean(axis=0, keepdims=True)
    _, s, vt = np.linalg.svd(patches, full_matrices=False)
    comps = vt[:n_filters]
    scale = np.sqrt(np.maximum(s[:n_filters] ** 2 / max(patches.shape[0] - 1, 1), 1e-12))
    comps = comps / scale[:, None]
    comps = comps / np.maximum(np.linalg.norm(comps, axis=1, keepdims=True), 1e-12)
    return comps.reshape(n_filters, c, k, k).copy()


def _digest(arr):
    buf = np.ascontiguousarray(np.asarray(arr, dtype=np.float64))
    hasher = hashlib.sha256()
    hasher.update(repr(buf.shape).encode())
    hasher.update(buf.tobytes())
    return hasher.hexdigest()[:16]


class PCABankExtractor:
    stride = 2

    def __init__(self, n_filters=8, k=5, patch_budget=500, seed=0, layers=2):
        self.n_filters = n_filters
        self.k = k
        self.patch_budget = patch_budget
        self.seed = seed
        self.layers = layers
        self.banks_ = None
        self._digest = None

    def fit(self, x_train):
        arr = _as_nchw(x_train)
        rng = np.random.default_rng(self.seed)
        banks = []
        cur = arr.copy()
        for _ in range(self.layers):
            bank = learn_bank(cur, None, self.n_filters, self.k, self.patch_budget, rng)
            banks.append(bank)
            cur = conv_relu(cur, bank, self.stride)
        self.banks_ = banks
        self._digest = _digest(arr)
        return self

    def transform(self, x):
        if self.banks_ is None:
            raise RuntimeError("必须先 fit 再 transform")
        cur = _as_nchw(x).copy()
        for bank in self.banks_:
            cur = conv_relu(cur, bank, self.stride)
        return cur.reshape(cur.shape[0], -1)

    def cache_key(self):
        if self.banks_ is None:
            raise RuntimeError("必须先 fit 再取 cache_key")
        cfg = (f"n_filters={self.n_filters};k={self.k};patch_budget={self.patch_budget};"
               f"seed={self.seed};layers={self.layers}")
        return f"pcabank[{cfg}]#{self._digest}"
