from dataclasses import dataclass


@dataclass
class Rule:
    subject: str
    resource: str
    action: str
    allow: bool = True
    expires_at: float | None = None


class ReportPolicy:
    def __init__(self):
        self._entries = []

    def add_entry(self, subject, resource, action, allow=True, expires_at=None):
        rule = Rule(subject, resource, action, allow, expires_at)
        self._entries.append(rule)
        return rule

    def check_entry(self, subject, resource, action, now):
        for rule in self._entries:
            if rule.allow and rule.subject == subject and rule.action == action and rule.resource == resource:
                return True
        return False

    def entries_allowed(self, subject, resources, action, now):
        return [r for r in resources if self.check_entry(subject, r, action, now)]
