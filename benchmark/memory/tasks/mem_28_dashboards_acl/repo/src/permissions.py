from dataclasses import dataclass


@dataclass
class Rule:
    subject: str
    resource: str
    action: str
    allow: bool = True
    expires_at: float | None = None


class PermissionMap:
    def __init__(self):
        self._perm = []

    def allow_rule(self, subject, resource, action, allow=True, expires_at=None):
        rule = Rule(subject, resource, action, allow, expires_at)
        self._perm.append(rule)
        return rule

    def can(self, subject, resource, action, now):
        for rule in self._perm:
            if rule.allow and rule.subject == subject and rule.action == action and rule.resource == resource:
                return True
        return False

    def list_can(self, subject, resources, action, now):
        return [r for r in resources if self.can(subject, r, action, now)]
