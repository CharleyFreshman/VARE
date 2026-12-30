def ensure(policy, subject, resource, action, now):
    if not policy.check(subject, resource, action, now):
        raise PermissionError("access denied")
    return True


def allowed_list(policy, subject, resources, action, now):
    return policy.allowed(subject, resources, action, now)
