import pytest
from task_impl import monotone_curve
def test_violation_and_invalid():
    assert monotone_curve([1,2,3],[.1,.7,.2])==[(1,.7),(2,.7),(3,.2)]
    with pytest.raises(ValueError):monotone_curve([1,1],[.3,.4])
    with pytest.raises(ValueError):monotone_curve([-1],[.2])
