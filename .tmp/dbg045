import pytest
from task_impl import monotone_curve


def test_sorted():
    assert monotone_curve([2,1],[.2,.8])==[(1,.8),(2,.2)]


def test_first_point_must_be_corrected():
    assert monotone_curve([1,2,3],[.1,.7,.2])==[(1,.7),(2,.7),(3,.2)]


def test_two_point_violation():
    assert monotone_curve([5,10],[.25,.75])==[(5,.75),(10,.75)]


def test_boundary_and_errors():
    assert monotone_curve([],[])==[]
    assert monotone_curve([3],[.5])==[(3,.5)]
    for args in (([1],[.2,.3]),([-1],[.2]),([1],[1.2]),([1,1],[.3,.4])):
        with pytest.raises(ValueError):
            monotone_curve(*args)
