import pytest
from unittest.mock import patch, MagicMock


class TestAuthController:
    def test_register_password_mismatch(self):
        from controllers.auth_controller import AuthController
        from utils.exceptions import ValidationError
        with pytest.raises(ValidationError, match="Passwords do not match"):
            AuthController.register(
                "Test User", "t@t.com", "pass123", "different", ""
            )

    def test_current_user_none_initially(self):
        import services.auth_service as svc
        svc._current_user = None
        from controllers.auth_controller import AuthController
        assert AuthController.current_user() is None

    def test_is_admin_false_for_regular_user(self):
        import services.auth_service as svc
        svc._current_user = {"id": 1, "role": "user", "email": "u@u.com"}
        from controllers.auth_controller import AuthController
        assert not AuthController.is_admin()
