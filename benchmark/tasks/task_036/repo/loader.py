import os

from idx import read_idx

TRAIN_IMAGES = "train-images-idx3-ubyte"
TRAIN_LABELS = "train-labels-idx1-ubyte"
TEST_IMAGES = "t10k-images-idx3-ubyte"
TEST_LABELS = "t10k-labels-idx1-ubyte"


def load_mnist(data_dir):
    def _read(name):
        return read_idx(os.path.join(data_dir, name))

    xtr = _read(TRAIN_IMAGES)
    ytr = _read(TRAIN_LABELS)
    xte = _read(TEST_IMAGES)
    yte = _read(TEST_LABELS)
    return xtr, ytr, xte, yte
