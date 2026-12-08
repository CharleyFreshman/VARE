def check_email(value):
    if not isinstance(value, str) or not value or len(value) > 254:
        return False
    if value != value.strip() or any(ch.isspace() for ch in value):
        return False
    if value.count("@") != 1:
        return False
    local, domain = value.split("@")
    if not local:
        return False
    if not domain or domain.startswith(".") or domain.endswith(".") or "." not in domain:
        return False
    return all(domain.split("."))


def check_quantity(value, limit=100):
    if not isinstance(value, int) or isinstance(value, bool):
        return False
    return 1 <= value <= limit
