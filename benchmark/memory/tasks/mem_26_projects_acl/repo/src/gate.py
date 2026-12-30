def ensure(policy, subject, resource, action, now):
    return policy.check(subject, resource, action, now)


def allowed_list(policy, subject, resources, action, now):
    return policy.allowed(subject, resources, action, now)
