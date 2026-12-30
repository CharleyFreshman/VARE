from dataclasses import dataclass


def _clean(text):
    return str(text).strip() if text is not None else ""


def _resource_match(pattern, resource):
    if pattern.endswith("*"):
        return resource.startswith(pattern[:-1])
    return pattern == resource


@dataclass
class Rule:
    subject: str
    resource: str
    action: str
    allow: bool = True
    expires_at: float | None = None


class AclBook:
    def __init__(self):
        self._acl = []

    def add_rule(self, subject, resource, action, allow=True, expires_at=None):
        subject = _clean(subject)
        resource = _clean(resource)
        action = _clean(action)
        if not subject or not resource or not action:
            raise ValueError("subject/resource/action 不能为空")
        rule = Rule(subject, resource, action, bool(allow), expires_at)
        self._acl.append(rule)
        return rule

    def _active(self, rule, subject, resource, action, now):
        if rule.subject != subject or rule.action != action:
            return False
        if not _resource_match(rule.resource, resource):
            return False
        if rule.expires_at is not None and now >= rule.expires_at:
            return False
        return True

    def check(self, subject, resource, action, now):
        subject = _clean(subject)
        resource = _clean(resource)
        action = _clean(action)
        if not subject or not resource or not action:
            return False
        matched = [r for r in self._acl if self._active(r, subject, resource, action, now)]
        if any(not r.allow for r in matched):
            return False
        if any(r.allow for r in matched):
            return True
        if action == "read" and resource.startswith("open/"):
            return True
        return False

    def allowed(self, subject, resources, action, now):
        found = set()
        for resource in resources:
            name = _clean(resource)
            if not name:
                continue
            if self.check(subject, name, action, now):
                found.add(name)
        return sorted(found)
