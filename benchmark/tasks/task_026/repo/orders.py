from validators import check_email


def validate_order(order):
    errors = {}
    if not check_email(order.get("contact", "")):
        errors["contact"] = "invalid"
    if order.get("quantity", 0) < 1:
        errors["quantity"] = "invalid"
    return errors
