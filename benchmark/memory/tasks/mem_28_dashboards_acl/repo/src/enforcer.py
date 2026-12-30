def require_perm(policy, subject, resource, action, now):
    return policy.can(subject, resource, action, now)


def filter_can(policy, subject, resources, action, now):
    return policy.list_can(subject, resources, action, now)
