import struct

import numpy as np
import pytest

from idx import read_idx
from loader import load_mnist


def _idx(dims, payload, dtype_code=0x08, magic=b"\x00\x00", ndim=None):
    if ndim is None:
        ndim = len(dims)
    head = magic + bytes([dtype_code, ndim])
    head += struct.pack(">" + "I" * len(dims), *dims)
    return head + bytes(payload)


def test_magic_prefix_must_be_zero():
    with pytest.raises(ValueError):
        read_idx(_idx((2,), b"\x01\x02", magic=b"\x00\x01"))


def test_zero_dimension_rejected():
    with pytest.raises(ValueError):
        read_idx(_idx((2, 0, 2), b""))


def test_truncated_payload_rejected():
    with pytest.raises(ValueError):
        read_idx(_idx((2, 2, 2), range(6)))


def test_extra_payload_rejected():
    with pytest.raises(ValueError):
        read_idx(_idx((2, 2, 2), range(10)))


def test_unsupported_dtype_rejected():
    with pytest.raises(ValueError):
        read_idx(_idx((2,), b"\x00\x01", dtype_code=0x09))


def test_dimension_header_truncated():
    data = b"\x00\x00" + bytes([0x08, 3]) + struct.pack(">II", 2, 2) + bytes(8)
    with pytest.raises(ValueError):
        read_idx(data)


def test_ndim_out_of_range_rejected():
    with pytest.raises(ValueError):
        read_idx(b"\x00\x00" + bytes([0x08, 5]) + bytes(20))


def test_missing_file_raises_filenotfound(tmp_path):
    with pytest.raises(FileNotFoundError):
        read_idx(str(tmp_path / "nope-idx"))
    with pytest.raises(FileNotFoundError):
        load_mnist(str(tmp_path))


def test_matrix_shape_from_bytes_input():
    arr = read_idx(_idx((2, 3), [1, 2, 3, 4, 5, 6]))
    assert arr.shape == (2, 3)
    assert arr.dtype == np.uint8
    assert arr[1].tolist() == [4, 5, 6]


def test_path_input_and_values(tmp_path):
    p = tmp_path / "img-idx"
    p.write_bytes(_idx((3, 2, 2), range(12)))
    arr = read_idx(p)
    assert arr.shape == (3, 2, 2)
    assert arr[2, 1].tolist() == [10, 11]
