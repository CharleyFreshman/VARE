import pytest
from auth_contract import AuthError,NoMembership,classify_auth,resource_status
def test_missing_token_is_unauthorized():
    with pytest.raises(AuthError): classify_auth(None,None)
