from models.base_model import BaseModel
from database.connection import execute_query


class LifecycleModel(BaseModel):
    TABLE = "product_lifecycle"

    @classmethod
    def add_entry(cls, product_id: int, status: str,
                  order_id: int = None, user_id: int = None,
                  note: str = "") -> int:
        return execute_query(
            """INSERT INTO product_lifecycle
               (product_id, order_id, user_id, status, note)
               VALUES (%s,%s,%s,%s,%s)""",
            (product_id, order_id, user_id, status, note),
        )

    @classmethod
    def get_by_product(cls, product_id: int) -> list[dict]:
        return execute_query(
            """SELECT pl.*, u.full_name
               FROM product_lifecycle pl
               LEFT JOIN users u ON u.id = pl.user_id
               WHERE pl.product_id = %s
               ORDER BY pl.changed_at DESC""",
            (product_id,), fetch=True,
        )

    @classmethod
    def get_by_user(cls, user_id: int) -> list[dict]:
        return execute_query(
            """SELECT pl.*, p.name AS product_name
               FROM product_lifecycle pl
               JOIN products p ON p.id = pl.product_id
               WHERE pl.user_id = %s
               ORDER BY pl.changed_at DESC""",
            (user_id,), fetch=True,
        )

    @classmethod
    def latest_status(cls, product_id: int) -> str:
        rows = execute_query(
            """SELECT status FROM product_lifecycle
               WHERE product_id=%s ORDER BY changed_at DESC LIMIT 1""",
            (product_id,), fetch=True,
        )
        return rows[0]["status"] if rows else "New"
