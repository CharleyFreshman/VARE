from dataclasses import dataclass


@dataclass
class Rule:
    subject: str
    resource: str
    action: str
    allow: bool = True
    expires_at: float | None = None


class BillingAcl:
    def __init__(self):
        self._records = []

    def append(self, subject, resource, action, allow=True, expires_at=None):
        rule = Rule(subject, resource, action, allow, expires_at)
        self._records.append(rule)
        return rule

    def decide(self, subject, resource, action, now):
        for rule in self._records:
            if rule.allow and rule.subject == subject and rule.action == action and rule.resource == resource:
                return True
        return False

    def decide_many(self, subject, resources, action, now):
        return [r for r in resources if self.decide(subject, r, action, now)]
