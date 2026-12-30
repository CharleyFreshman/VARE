def assert_allowed(policy, subject, resource, action, now):
    return policy.verify(subject, resource, action, now)


def visible_list(policy, subject, resources, action, now):
    return policy.visible(subject, resources, action, now)
