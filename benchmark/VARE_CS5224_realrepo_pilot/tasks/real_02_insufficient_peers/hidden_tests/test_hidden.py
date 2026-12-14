from peers import peer_result
def test_insufficient_peers_are_not_reported_as_no_gap():
    r=peer_result([10,20,30,40],5)
    assert r=={"benchmark":None,"gap_type":None,"is_flagged":None}
def test_empty_cohort_is_unavailable():
    assert peer_result([],5)["gap_type"] is None
