from models.user_model import UserModel
from utils.exceptions import AuthError, ValidationError
from utils.logger import get_logger

logger = get_logger(__name__)

_current_user: dict | None = None


def get_current_user() -> dict | None:
    return _current_user


def login(email: str, password: str) -> dict:
    global _current_user
    user = UserModel.authenticate(email, password)
    _current_user = user
    logger.info(f"User logged in: {email}")
    return user


def logout() -> None:
    global _current_user
    if _current_user:
        logger.info(f"User logged out: {_current_user.get('email')}")
    _current_user = None


def register(full_name: str, email: str,
             password: str, phone: str = "") -> int:
    logger.debug(f"Registering user: name={full_name}, email={email}, phone={phone}")
    if not full_name.strip():
        logger.warning("Registration failed: Full name is empty")
        raise ValidationError("Full name is required.")
    uid = UserModel.create(full_name, email, password, phone)
    logger.info(f"New user registered: {email} (uid={uid})")
    return uid


def refresh_current_user() -> None:
    global _current_user
    if _current_user:
        from database.connection import execute_query
        rows = execute_query(
            "SELECT * FROM users WHERE id=%s", (_current_user["id"],), fetch=True
        )
        if rows:
            _current_user = rows[0]


def is_admin() -> bool:
    return bool(_current_user and _current_user.get("role") == "admin")
