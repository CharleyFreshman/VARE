def require_access(policy, subject, resource, action, now):
    return policy.check_access(subject, resource, action, now)


def accessible_list(policy, subject, resources, action, now):
    return policy.accessible(subject, resources, action, now)
