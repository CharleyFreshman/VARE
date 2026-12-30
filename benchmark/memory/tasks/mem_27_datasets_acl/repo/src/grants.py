from dataclasses import dataclass


@dataclass
class Rule:
    subject: str
    resource: str
    action: str
    allow: bool = True
    expires_at: float | None = None


class GrantTable:
    def __init__(self):
        self._rows = []

    def grant(self, subject, resource, action, allow=True, expires_at=None):
        rule = Rule(subject, resource, action, allow, expires_at)
        self._rows.append(rule)
        return rule

    def verify(self, subject, resource, action, now):
        for rule in self._rows:
            if rule.allow and rule.subject == subject and rule.action == action and rule.resource == resource:
                return True
        return False

    def visible(self, subject, resources, action, now):
        return [r for r in resources if self.verify(subject, r, action, now)]
