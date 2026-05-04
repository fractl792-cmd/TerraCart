import pytest
from unittest.mock import patch, MagicMock

# ── UserModel tests ──────────────────────────────────────
class TestUserModel:
    def test_validate_email_valid(self):
        from utils.validators import validate_email
        assert validate_email("test@example.com") == "test@example.com"

    def test_validate_email_invalid(self):
        from utils.validators import validate_email
        from utils.exceptions import ValidationError
        with pytest.raises(ValidationError):
            validate_email("not-an-email")

    def test_validate_password_too_short(self):
        from utils.validators import validate_password
        from utils.exceptions import ValidationError
        with pytest.raises(ValidationError):
            validate_password("abc")

    def test_validate_price(self):
        from utils.validators import validate_price
        assert validate_price("99.99") == 99.99

    def test_validate_price_negative(self):
        from utils.validators import validate_price
        from utils.exceptions import ValidationError
        with pytest.raises(ValidationError):
            validate_price("-5")

    def test_validate_stock_zero(self):
        from utils.validators import validate_stock
        assert validate_stock("0") == 0

    def test_fmt_price(self):
        from utils.formatters import fmt_price
        assert "1,000.00" in fmt_price(1000)

    def test_fmt_eco(self):
        from utils.formatters import fmt_eco
        assert "150" in fmt_eco(150)

    def test_truncate(self):
        from utils.formatters import truncate
        assert truncate("Hello World", 5) == "Hello…"
        assert truncate("Hi", 10) == "Hi"
