def require_perm(policy, subject, resource, action, now):
    if not policy.can(subject, resource, action, now):
        raise PermissionError("access denied")
    return True


def filter_can(policy, subject, resources, action, now):
    return policy.list_can(subject, resources, action, now)
