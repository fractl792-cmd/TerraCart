import re
from utils.exceptions import ValidationError


def validate_email(email: str) -> str:
    email = email.strip().lower()
    if not re.match(r"^[\w.+-]+@[\w-]+\.[a-z]{2,}$", email):
        raise ValidationError("Invalid email address.")
    return email


def validate_phone(phone: str) -> str:
    phone = re.sub(r"\s+", "", phone)
    # Allow country codes (00, +), local codes (0), and 7-15 digit numbers
    if not re.match(r"^(\+|00)?[0-9]{7,20}$", phone):
        raise ValidationError("Invalid phone number. Please use 7-20 digits with optional + or 00 prefix.")
    return phone


def validate_password(password: str) -> str:
    if len(password) < 6:
        raise ValidationError("Password must be at least 6 characters.")
    return password


def validate_price(price) -> float:
    try:
        p = float(price)
        if p < 0:
            raise ValueError
        return p
    except (TypeError, ValueError):
        raise ValidationError("Price must be a non-negative number.")


def validate_stock(stock) -> int:
    try:
        s = int(stock)
        if s < 0:
            raise ValueError
        return s
    except (TypeError, ValueError):
        raise ValidationError("Stock must be a non-negative integer.")
