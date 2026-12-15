from peers import choose_peer_group
def test_first_sufficient_cohort_is_selected():
    c=[("same_property_type_and_region",[1,2,3,4,5]),("same_region",list(range(8)))]
    assert choose_peer_group("x",c)["name"]=="same_property_type_and_region"
def test_small_cohort_falls_back():
    c=[("same_property_type_and_region",[1,2]),("same_region",[1,2,3,4,5])]
    assert choose_peer_group("x",c)["name"]=="same_region"
