def require_access(policy, subject, resource, action, now):
    if not policy.check_access(subject, resource, action, now):
        raise PermissionError("access denied")
    return True


def accessible_list(policy, subject, resources, action, now):
    return policy.accessible(subject, resources, action, now)
