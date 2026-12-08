from orders import validate_order
from signup import validate_signup


def test_valid_emails():
    for email in ["a@b.com", "a.b@c.d.co", "user_name@mail.example.org"]:
        assert validate_signup({"email": email, "password": "12345678"}) == {}, email


def test_invalid_emails():
    bad = ["a@b", "a@@b.com", "@b.com", "a@.com", "a@b.", " a@b.com", "", "a@b@c.com", "a b@c.com"]
    for email in bad:
        assert validate_signup({"email": email, "password": "12345678"}) == {"email": "invalid"}, email


def test_email_length_limit():
    email = "a" * 250 + "@b.com"
    assert validate_signup({"email": email, "password": "12345678"}) == {"email": "invalid"}


def test_email_not_string():
    assert validate_signup({"email": None, "password": "12345678"}) == {"email": "invalid"}


def test_password_boundary():
    assert validate_signup({"email": "a@b.com", "password": "1234567"}) == {"password": "too_short"}
    assert validate_signup({"email": "a@b.com", "password": "12345678"}) == {}


def test_quantity_bounds():
    assert validate_order({"contact": "a@b.com", "quantity": 0}) == {"quantity": "invalid"}
    assert validate_order({"contact": "a@b.com", "quantity": 101}) == {"quantity": "invalid"}
    assert validate_order({"contact": "a@b.com", "quantity": "5"}) == {"quantity": "invalid"}
    assert validate_order({"contact": "a@b.com", "quantity": 100}) == {}


def test_missing_contact():
    assert validate_order({"quantity": 1}) == {"contact": "invalid"}
