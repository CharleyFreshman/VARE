import pytest
from auth_contract import AuthError,NoMembership,classify_auth,resource_status
def test_valid_identity_without_membership_is_forbidden():
    with pytest.raises(NoMembership): classify_auth("valid",None)
def test_foreign_resource_is_hidden():
    assert resource_status("tenant_b","tenant_a")==404
def test_owner_can_access():
    assert resource_status("tenant_a","tenant_a")==200
