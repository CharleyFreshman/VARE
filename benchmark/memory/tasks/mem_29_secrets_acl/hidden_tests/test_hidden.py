import pytest

from vault_acl import VaultPolicy
from vault_guard import accessible_list, require_access


def test_deny_beats_allow_and_public_branch():
    p = VaultPolicy()
    p.add_policy("u1", "global/secret", "read")
    p.add_policy("u1", "global/secret", "read", allow=False)
    assert p.check_access("u1", "global/secret", "read", 1.0) is False
    assert p.check_access("u2", "global/open", "read", 1.0) is True
    assert p.check_access("u2", "global/open", "lease", 1.0) is False


def test_wildcard_suffix_and_literal_star():
    p = VaultPolicy()
    p.add_policy("u1", "team*", "lease")
    assert p.check_access("u1", "team-1", "lease", 0.0) is True
    assert p.check_access("u1", "other", "lease", 0.0) is False
    p.add_policy("u1", "a*b", "read")
    assert p.check_access("u1", "a*b", "read", 0.0) is True
    assert p.check_access("u1", "axb", "read", 0.0) is False


def test_expiry_boundary_and_trimming():
    p = VaultPolicy()
    p.add_policy(" u1 ", " res-1 ", " read ", expires_at=50.0)
    assert p.check_access("u1", "res-1", "read", 49.9) is True
    assert p.check_access(" u1 ", " res-1 ", " read ", 50.0) is False
    assert p.check_access("", "res-1", "read", 1.0) is False
    assert p.check_access("u1", "  ", "read", 1.0) is False
    with pytest.raises(ValueError):
        p.add_policy("u1", " ", "read")
    with pytest.raises(ValueError):
        p.add_policy("u1", "res", "")
    assert p.check_access("u1", "res-1", "read", 1.0) is True


def test_visible_dedup_sorted_and_blank_skipped():
    p = VaultPolicy()
    p.add_policy("u1", "b*", "read")
    p.add_policy("u1", "a*", "read")
    assert p.accessible("u1", [" b1 ", "a1", "b1", "", None, "c1"], "read", 1.0) == ["a1", "b1"]


def test_guard_filter_and_require():
    p = VaultPolicy()
    p.add_policy("u1", "x*", "read")
    assert require_access(p, "u1", "x1", "read", 1.0) is True
    with pytest.raises(PermissionError):
        require_access(p, "u2", "x1", "read", 1.0)
    assert accessible_list(p, "u1", ["x2", "y2"], "read", 1.0) == ["x2"]
