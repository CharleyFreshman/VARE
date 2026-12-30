from dataclasses import dataclass


@dataclass
class Rule:
    subject: str
    resource: str
    action: str
    allow: bool = True
    expires_at: float | None = None


class VaultPolicy:
    def __init__(self):
        self._policies = []

    def add_policy(self, subject, resource, action, allow=True, expires_at=None):
        rule = Rule(subject, resource, action, allow, expires_at)
        self._policies.append(rule)
        return rule

    def check_access(self, subject, resource, action, now):
        for rule in self._policies:
            if rule.allow and rule.subject == subject and rule.action == action and rule.resource == resource:
                return True
        return False

    def accessible(self, subject, resources, action, now):
        return [r for r in resources if self.check_access(subject, r, action, now)]
