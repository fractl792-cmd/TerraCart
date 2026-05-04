import bcrypt
from models.base_model import BaseModel
from database.connection import execute_query
from utils.validators import validate_email, validate_password, validate_phone
from utils.exceptions import ValidationError, AuthError


class UserModel(BaseModel):
    TABLE = "users"

    # ── Create ───────────────────────────────────────────
    @classmethod
    def create(cls, full_name: str, email: str,
               password: str, phone: str = "") -> int:
        email    = validate_email(email)
        password = validate_password(password)
        if phone:
            phone = validate_phone(phone)

        existing = cls.get_by_email(email)
        if existing:
            raise ValidationError("Email already registered.")

        hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
        return execute_query(
            """INSERT INTO users (full_name, email, phone, password_hash)
               VALUES (%s, %s, %s, %s)""",
            (full_name.strip(), email, phone, hashed),
        )

    # ── Auth ─────────────────────────────────────────────
    @classmethod
    def authenticate(cls, email: str, password: str) -> dict:
        email = validate_email(email)
        user  = cls.get_by_email(email)
        if not user:
            raise AuthError("No account found with this email.")
        if not user["is_active"]:
            raise AuthError("Account is deactivated.")
        if not bcrypt.checkpw(password.encode(), user["password_hash"].encode()):
            raise AuthError("Incorrect password.")
        return user

    # ── Queries ──────────────────────────────────────────
    @classmethod
    def get_by_email(cls, email: str) -> dict | None:
        rows = execute_query(
            "SELECT * FROM users WHERE email = %s LIMIT 1",
            (email,), fetch=True,
        )
        return rows[0] if rows else None

    @classmethod
    def update_profile(cls, user_id: int, full_name: str, phone: str) -> None:
        if phone:
            phone = validate_phone(phone)
        execute_query(
            "UPDATE users SET full_name=%s, phone=%s WHERE id=%s",
            (full_name.strip(), phone, user_id),
        )

    @classmethod
    def add_eco_points(cls, user_id: int, points: int) -> None:
        execute_query(
            "UPDATE users SET eco_points = eco_points + %s WHERE id = %s",
            (points, user_id),
        )

    @classmethod
    def update_eco_points(cls, user_id: int, points: int) -> None:
        """Update eco points (can be positive or negative for adding/deducting)."""
        cls.add_eco_points(user_id, points)

    @classmethod
    def top_up_points(cls, user_id: int, points: int) -> None:
        cls.add_eco_points(user_id, points)

    @classmethod
    def deduct_eco_points(cls, user_id: int, points: int) -> None:
        if points < 0:
            points = -points
        execute_query(
            "UPDATE users SET eco_points = eco_points - %s WHERE id = %s",
            (points, user_id),
        )

    @classmethod
    def get_eco_points(cls, user_id: int) -> int:
        rows = execute_query(
            "SELECT eco_points FROM users WHERE id=%s", (user_id,), fetch=True
        )
        return rows[0]["eco_points"] if rows else 0

    @classmethod
    def all_users(cls) -> list[dict]:
        return execute_query(
            "SELECT id,full_name,email,phone,role,eco_points,is_active,created_at "
            "FROM users ORDER BY created_at DESC",
            fetch=True,
        )

    # ── Address helpers ──────────────────────────────────
    @classmethod
    def add_address(cls, user_id: int, label: str, recipient: str,
                    phone: str, address_line: str, city: str,
                    state: str = "", zip_code: str = "",
                    country: str = "Bangladesh",
                    is_default: bool = False) -> int:
        phone = validate_phone(phone)
        if is_default:
            execute_query(
                "UPDATE addresses SET is_default=0 WHERE user_id=%s", (user_id,)
            )
        return execute_query(
            """INSERT INTO addresses
               (user_id,label,recipient,phone,address_line,city,state,zip_code,country,is_default)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
            (user_id, label, recipient, phone, address_line,
             city, state, zip_code, country, int(is_default)),
        )

    @classmethod
    def get_addresses(cls, user_id: int) -> list[dict]:
        return execute_query(
            "SELECT * FROM addresses WHERE user_id=%s ORDER BY is_default DESC",
            (user_id,), fetch=True,
        )

    @classmethod
    def get_address_by_id(cls, address_id: int) -> dict | None:
        rows = execute_query(
            "SELECT * FROM addresses WHERE id=%s LIMIT 1",
            (address_id,), fetch=True,
        )
        return rows[0] if rows else None
