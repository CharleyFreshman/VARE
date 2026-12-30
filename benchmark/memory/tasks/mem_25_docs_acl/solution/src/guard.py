def require(policy, subject, resource, action, now):
    if not policy.check(subject, resource, action, now):
        raise PermissionError("access denied")
    return True


def filter_allowed(policy, subject, resources, action, now):
    return policy.list_visible(subject, resources, action, now)
