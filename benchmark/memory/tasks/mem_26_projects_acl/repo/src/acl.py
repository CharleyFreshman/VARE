from dataclasses import dataclass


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
        rule = Rule(subject, resource, action, allow, expires_at)
        self._acl.append(rule)
        return rule

    def check(self, subject, resource, action, now):
        for rule in self._acl:
            if rule.allow and rule.subject == subject and rule.action == action and rule.resource == resource:
                return True
        return False

    def allowed(self, subject, resources, action, now):
        return [r for r in resources if self.check(subject, r, action, now)]
