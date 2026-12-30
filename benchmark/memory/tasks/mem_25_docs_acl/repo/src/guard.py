def require(policy, subject, resource, action, now):
    return policy.check(subject, resource, action, now)


def filter_allowed(policy, subject, resources, action, now):
    return policy.list_visible(subject, resources, action, now)
