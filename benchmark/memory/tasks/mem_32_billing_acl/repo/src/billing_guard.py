def require_decide(policy, subject, resource, action, now):
    return policy.decide(subject, resource, action, now)


def decide_list(policy, subject, resources, action, now):
    return policy.decide_many(subject, resources, action, now)
