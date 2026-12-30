def require_decide(policy, subject, resource, action, now):
    if not policy.decide(subject, resource, action, now):
        raise PermissionError("access denied")
    return True


def decide_list(policy, subject, resources, action, now):
    return policy.decide_many(subject, resources, action, now)
