def require_entry(policy, subject, resource, action, now):
    return policy.check_entry(subject, resource, action, now)


def filter_entries(policy, subject, resources, action, now):
    return policy.entries_allowed(subject, resources, action, now)
