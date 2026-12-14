from peers import choose_peer_group
def test_small_specific_cohort_falls_back():
    c=[("same_property_type_and_region",[1,2]),("same_region",[1,2,3,4,5])]
    r=choose_peer_group("x",c,5)
    assert r["name"]=="same_region" and r["fallback"] is True
def test_no_cohort_meets_minimum_returns_unavailable():
    r=choose_peer_group("x",[("specific",[1]),("region",[2,3])],5)
    assert r["name"] is None and r["rows"]==[]
