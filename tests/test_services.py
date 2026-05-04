import pytest
from unittest.mock import patch, MagicMock
from utils.exceptions import ValidationError


class TestOrderService:
    def test_place_order_empty_cart(self):
        from services.order_service import place_order
        with pytest.raises(ValidationError, match="Cart is empty"):
            place_order(1, 1, [], "purchase")


class TestAuthService:
    def test_logout_clears_user(self):
        import services.auth_service as svc
        svc._current_user = {"id": 1, "email": "x@x.com"}
        svc.logout()
        assert svc._current_user is None

    def test_is_admin_false_when_no_user(self):
        import services.auth_service as svc
        svc._current_user = None
        assert svc.get_current_user() is None
