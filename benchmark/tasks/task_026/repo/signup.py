from validators import check_email


def validate_signup(payload):
    errors = {}
    if not check_email(payload.get("email", "")):
        errors["email"] = "invalid"
    if len(payload.get("password", "")) < 8:
        errors["password"] = "too_short"
    return errors
