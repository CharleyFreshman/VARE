import pytest
from auth_contract import AuthError,NoMembership,classify_auth,resource_status
def test_missing_token_is_unauthorized():
    with pytest.raises(AuthError): classify_auth(None,None)
def test_missing_membership_is_no_membership_error():
    with pytest.raises(NoMembership): classify_auth("valid",None)
def test_foreign_resource_returns_404():
    assert resource_status("tenant_b","tenant_a")==404
