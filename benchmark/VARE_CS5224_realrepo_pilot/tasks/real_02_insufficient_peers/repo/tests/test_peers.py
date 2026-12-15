from peers import peer_result
def test_sufficient_peers_still_benchmarked():
    assert peer_result([1,2,3,4,5])["benchmark"] is not None
def test_insufficient_cohort_reports_unavailable():
    assert peer_result([10,20,30,40],5)["gap_type"] is None
