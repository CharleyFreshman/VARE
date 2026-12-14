from impl import chunk_list


def test_chunks():
    assert chunk_list([1, 2, 3], 2) == [[1, 2], [3]]
