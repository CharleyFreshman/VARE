def require_entry(policy, subject, resource, action, now):
    if not policy.check_entry(subject, resource, action, now):
        raise PermissionError("access denied")
    return True


def filter_entries(policy, subject, resources, action, now):
    return policy.entries_allowed(subject, resources, action, now)
