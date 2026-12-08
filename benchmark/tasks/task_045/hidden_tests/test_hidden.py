import pytest
from task_impl import monotone_curve


def test_cascade_from_first_point():
    assert monotone_curve([1,2,3,4],[.1,.4,.2,.3])==[(1,.4),(2,.4),(3,.3),(4,.3)]


def test_single_violation_at_head():
    assert monotone_curve([0,1],[.2,.9])==[(0,.9),(1,.9)]


def test_unsorted_input_before_correction():
    assert monotone_curve([4,1,2],[.2,.9,.5])==[(1,.9),(2,.5),(4,.2)]


def test_idempotent():
    src=([1,2,3,4],[.1,.4,.2,.3])
    once=monotone_curve(*src)
    assert monotone_curve([t for t,_ in once],[p for _,p in once])==once


def test_monotone_property_and_bounds():
    ths=[7,3,9,1,5];prs=[.05,.95,.6,0.0,1.0]
    out=monotone_curve(ths,prs)
    assert [t for t,_ in out]==[1,3,5,7,9]
    assert all(a[1]>=b[1] for a,b in zip(out,out[1:]))
    assert all(0<=p<=1 for _,p in out)
    assert out[0][1]==max(prs)


def test_all_equal_flattened():
    assert monotone_curve([1,2,3],[.4,.4,.4])==[(1,.4),(2,.4),(3,.4)]


def test_invalid_inputs():
    with pytest.raises(ValueError):
        monotone_curve([1,2],[.1])
    with pytest.raises(ValueError):
        monotone_curve([1],[1.0001])
    with pytest.raises(ValueError):
        monotone_curve([1],[-0.1])
    with pytest.raises(ValueError):
        monotone_curve([3,-2],[.5,.5])
    with pytest.raises(ValueError):
        monotone_curve([2,2,1],[.1,.2,.3])


def test_empty_and_single():
    assert monotone_curve([],[])==[]
    assert monotone_curve([2.5],[1.0])==[(2.5,1.0)]
