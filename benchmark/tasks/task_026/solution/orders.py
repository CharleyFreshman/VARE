from validators import check_email, check_quantity


def validate_order(order):
    errors = {}
    if not check_email(order.get("contact", "")):
        errors["contact"] = "invalid"
    if not check_quantity(order.get("quantity")):
        errors["quantity"] = "invalid"
    return errors
