from models.base_model import BaseModel
from database.connection import execute_query


class ReviewModel(BaseModel):
    TABLE = "reviews"

    @classmethod
    def create(cls, user_id: int, rating: int, comment: str,
               product_id: int | None = None) -> int:
        rating = max(0, min(5, int(rating)))
        return execute_query(
            """INSERT INTO reviews (user_id, product_id, rating, comment)
               VALUES (%s, %s, %s, %s)""",
            (user_id, product_id, rating, comment.strip()),
        )

    @classmethod
    def get_by_user(cls, user_id: int) -> list[dict]:
        return execute_query(
            "SELECT r.*, p.name AS product_name"
            " FROM reviews r"
            " LEFT JOIN products p ON p.id = r.product_id"
            " WHERE r.user_id=%s"
            " ORDER BY r.created_at DESC",
            (user_id,), fetch=True,
        )

    @classmethod
    def get_by_product(cls, product_id: int) -> list[dict]:
        return execute_query(
            "SELECT r.*, u.full_name"
            " FROM reviews r"
            " JOIN users u ON u.id = r.user_id"
            " WHERE r.product_id=%s"
            " ORDER BY r.created_at DESC",
            (product_id,), fetch=True,
        )

    @classmethod
    def get_average_rating(cls, product_id: int) -> float | None:
        rows = execute_query(
            "SELECT AVG(rating) AS avg_rating"
            " FROM reviews"
            " WHERE product_id=%s",
            (product_id,), fetch=True,
        )
        return float(rows[0]["avg_rating"]) if rows and rows[0].get("avg_rating") is not None else None

    @classmethod
    def get_recent(cls, limit: int = 10) -> list[dict]:
        return execute_query(
            "SELECT r.*, u.full_name FROM reviews r"
            " JOIN users u ON u.id = r.user_id"
            " ORDER BY r.created_at DESC LIMIT %s",
            (limit,), fetch=True,
        )
