from services import auth_service
from utils.exceptions import AuthError, ValidationError


class AuthController:
    @staticmethod
    def login(email: str, password: str):
        return auth_service.login(email.strip(), password)

    @staticmethod
    def logout():
        auth_service.logout()

    @staticmethod
    def register(full_name: str, email: str, password: str,
                 confirm: str, phone: str = ""):
        if password != confirm:
            raise ValidationError("Passwords do not match.")
        return auth_service.register(full_name, email.strip(), password, phone)

    @staticmethod
    def current_user():
        return auth_service.get_current_user()

    @staticmethod
    def is_admin():
        return auth_service.is_admin()

    @staticmethod
    def refresh():
        auth_service.refresh_current_user()
