from orders import validate_order
from signup import validate_signup


def test_signup_ok():
    assert validate_signup({"email": "a@b.com", "password": "12345678"}) == {}


def test_email_without_dot_rejected():
    assert validate_signup({"email": "a@b", "password": "12345678"}) == {"email": "invalid"}


def test_order_quantity_zero():
    assert validate_order({"contact": "a@b.com", "quantity": 0}) == {"quantity": "invalid"}
