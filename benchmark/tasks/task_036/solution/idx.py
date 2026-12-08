import struct

import numpy as np

SUPPORTED_DTYPE = {0x08: np.uint8}
MAX_DIMS = 4


def _read_bytes(src):
    if isinstance(src, (bytes, bytearray, memoryview)):
        return bytes(src)
    with open(src, "rb") as f:
        return f.read()


def read_idx(src):
    data = _read_bytes(src)
    if len(data) < 4:
        raise ValueError(f"IDX 头不足 4 字节: {len(data)}")
    if data[0] != 0 or data[1] != 0:
        raise ValueError(f"IDX magic 前缀非法: {data[0]}, {data[1]}")
    dtype_code = data[2]
    if dtype_code not in SUPPORTED_DTYPE:
        raise ValueError(f"不支持的 IDX 数据类型: 0x{dtype_code:02x}")
    ndim = data[3]
    if not 1 <= ndim <= MAX_DIMS:
        raise ValueError(f"IDX 维度数非法: {ndim}")
    header_len = 4 + 4 * ndim
    if len(data) < header_len:
        raise ValueError(f"IDX 维度头被截断: 需要 {header_len} 字节, 实际 {len(data)}")
    dims = struct.unpack(">" + "I" * ndim, data[4:header_len])
    if any(dim <= 0 for dim in dims):
        raise ValueError(f"IDX 维度必须为正: {dims}")
    expected = 1
    for dim in dims:
        expected *= dim
    payload = data[header_len:]
    if len(payload) != expected:
        raise ValueError(f"IDX payload 长度 {len(payload)} 与维度乘积 {expected} 不符")
    return np.frombuffer(payload, dtype=SUPPORTED_DTYPE[dtype_code]).reshape(dims).copy()
