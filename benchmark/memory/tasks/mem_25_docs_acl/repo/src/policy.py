from dataclasses import dataclass


@dataclass
class Rule:
    subject: str
    resource: str
    action: str
    allow: bool = True
    expires_at: float | None = None


class AccessPolicy:
    def __init__(self):
        self._rules = []

    def add_grant(self, subject, resource, action, allow=True, expires_at=None):
        rule = Rule(subject, resource, action, allow, expires_at)
        self._rules.append(rule)
        return rule

    def check(self, subject, resource, action, now):
        for rule in self._rules:
            if rule.allow and rule.subject == subject and rule.action == action and rule.resource == resource:
                return True
        return False

    def list_visible(self, subject, resources, action, now):
        return [r for r in resources if self.check(subject, r, action, now)]
