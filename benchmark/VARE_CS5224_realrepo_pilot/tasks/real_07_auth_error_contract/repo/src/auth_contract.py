class AuthError(Exception): pass
class NoMembership(Exception): pass
def classify_auth(token, membership):
    if not token: raise AuthError("missing token")
    if not membership: raise AuthError("tenant membership missing")
    return {"tenant_id":membership}
def resource_status(owner_tenant, caller_tenant):
    if owner_tenant != caller_tenant:
        return 403
    return 200
