import struct

import numpy as np


def _read_bytes(src):
    if isinstance(src, (bytes, bytearray, memoryview)):
        return bytes(src)
    with open(src, "rb") as f:
        return f.read()


def read_idx(src):
    data = _read_bytes(src)
    ndim = data[3]
    dims = struct.unpack(">" + "I" * ndim, data[4:4 + 4 * ndim])
    payload = np.frombuffer(data[4 + 4 * ndim:], dtype=np.uint8)
    if ndim == 1:
        return payload[:dims[0]].reshape(dims[0])
    return payload.reshape(dims[0], -1)
