from dataclasses import dataclass


@dataclass
class Rule:
    subject: str
    resource: str
    action: str
    allow: bool = True
    expires_at: float | None = None


class QueueAcl:
    def __init__(self):
        self._registered = []

    def register(self, subject, resource, action, allow=True, expires_at=None):
        rule = Rule(subject, resource, action, allow, expires_at)
        self._registered.append(rule)
        return rule

    def authorize(self, subject, resource, action, now):
        for rule in self._registered:
            if rule.allow and rule.subject == subject and rule.action == action and rule.resource == resource:
                return True
        return False

    def authorized(self, subject, resources, action, now):
        return [r for r in resources if self.authorize(subject, r, action, now)]
