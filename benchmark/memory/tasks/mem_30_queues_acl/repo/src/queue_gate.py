def require_auth(policy, subject, resource, action, now):
    return policy.authorize(subject, resource, action, now)


def authorized_list(policy, subject, resources, action, now):
    return policy.authorized(subject, resources, action, now)
