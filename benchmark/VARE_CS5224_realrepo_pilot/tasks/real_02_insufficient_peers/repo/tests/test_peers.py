from peers import peer_result
def test_sufficient_peers_still_benchmarked():
    assert peer_result([1,2,3,4,5])["benchmark"] is not None
