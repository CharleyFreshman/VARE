import pytest

from policy import AccessPolicy
from guard import filter_allowed, require


def test_deny_beats_allow_and_public_branch():
    p = AccessPolicy()
    p.add_grant("u1", "public/secret", "view")
    p.add_grant("u1", "public/secret", "view", allow=False)
    assert p.check("u1", "public/secret", "view", 1.0) is False
    assert p.check("u2", "public/open", "view", 1.0) is True
    assert p.check("u2", "public/open", "edit", 1.0) is False


def test_wildcard_suffix_and_literal_star():
    p = AccessPolicy()
    p.add_grant("u1", "team*", "edit")
    assert p.check("u1", "team-1", "edit", 0.0) is True
    assert p.check("u1", "other", "edit", 0.0) is False
    p.add_grant("u1", "a*b", "view")
    assert p.check("u1", "a*b", "view", 0.0) is True
    assert p.check("u1", "axb", "view", 0.0) is False


def test_expiry_boundary_and_trimming():
    p = AccessPolicy()
    p.add_grant(" u1 ", " res-1 ", " view ", expires_at=50.0)
    assert p.check("u1", "res-1", "view", 49.9) is True
    assert p.check(" u1 ", " res-1 ", " view ", 50.0) is False
    assert p.check("", "res-1", "view", 1.0) is False
    assert p.check("u1", "  ", "view", 1.0) is False
    with pytest.raises(ValueError):
        p.add_grant("u1", " ", "view")
    with pytest.raises(ValueError):
        p.add_grant("u1", "res", "")
    assert p.check("u1", "res-1", "view", 1.0) is True


def test_visible_dedup_sorted_and_blank_skipped():
    p = AccessPolicy()
    p.add_grant("u1", "b*", "view")
    p.add_grant("u1", "a*", "view")
    assert p.list_visible("u1", [" b1 ", "a1", "b1", "", None, "c1"], "view", 1.0) == ["a1", "b1"]


def test_guard_filter_and_require():
    p = AccessPolicy()
    p.add_grant("u1", "x*", "view")
    assert require(p, "u1", "x1", "view", 1.0) is True
    with pytest.raises(PermissionError):
        require(p, "u2", "x1", "view", 1.0)
    assert filter_allowed(p, "u1", ["x2", "y2"], "view", 1.0) == ["x2"]
