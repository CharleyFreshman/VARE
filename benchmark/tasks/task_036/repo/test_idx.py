import struct

import numpy as np

from idx import read_idx
from loader import load_mnist


def _idx(dims, payload):
    head = b"\x00\x00" + bytes([0x08, len(dims)]) + struct.pack(">" + "I" * len(dims), *dims)
    return head + bytes(payload)


def test_read_two_small_images():
    arr = read_idx(_idx((2, 2, 2), range(8)))
    assert arr.shape == (2, 2, 2)
    assert arr.dtype == np.uint8
    assert arr.tolist() == [[[0, 1], [2, 3]], [[4, 5], [6, 7]]]


def test_read_labels_shape():
    arr = read_idx(_idx((3,), [4, 0, 9]))
    assert arr.shape == (3,)
    assert arr.tolist() == [4, 0, 9]


def test_read_accepts_raw_bytes():
    assert read_idx(_idx((2,), b"\x01\x02")).tolist() == [1, 2]


def test_load_mnist_four_arrays(tmp_path):
    specs = {
        "train-images-idx3-ubyte": ((2, 4, 4), range(32)),
        "train-labels-idx1-ubyte": ((2,), [1, 7]),
        "t10k-images-idx3-ubyte": ((1, 4, 4), range(32, 48)),
        "t10k-labels-idx1-ubyte": ((1,), [3]),
    }
    for name, (dims, payload) in specs.items():
        (tmp_path / name).write_bytes(_idx(dims, payload))

    xtr, ytr, xte, yte = load_mnist(str(tmp_path))
    assert (xtr.shape, ytr.shape, xte.shape, yte.shape) == ((2, 4, 4), (2,), (1, 4, 4), (1,))
    assert xtr[0, 0].tolist() == [0, 1, 2, 3]
    assert ytr.tolist() == [1, 7]
    assert yte.tolist() == [3]
