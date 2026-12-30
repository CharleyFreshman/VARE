def require_auth(policy, subject, resource, action, now):
    if not policy.authorize(subject, resource, action, now):
        raise PermissionError("access denied")
    return True


def authorized_list(policy, subject, resources, action, now):
    return policy.authorized(subject, resources, action, now)
