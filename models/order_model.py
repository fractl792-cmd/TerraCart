from models.base_model import BaseModel
from database.connection import execute_query


class OrderModel(BaseModel):
    TABLE = "orders"

    @classmethod
    def create_order(cls, user_id: int, address_id: int,
                     order_type: str = "purchase",
                     total_amount: float = 0,
                     payment_method: str = "Cash on Delivery",
                     note: str = "") -> int:
        return execute_query(
            """INSERT INTO orders
               (user_id,address_id,order_type,total_amount,payment_method,note)
               VALUES (%s,%s,%s,%s,%s,%s)""",
            (user_id, address_id, order_type, total_amount, payment_method, note),
        )

    @classmethod
    def add_item(cls, order_id: int, product_id: int,
                 quantity: int, unit_price: float) -> None:
        execute_query(
            """INSERT INTO order_items (order_id,product_id,quantity,unit_price)
               VALUES (%s,%s,%s,%s)""",
            (order_id, product_id, quantity, unit_price),
        )

    @classmethod
    def update_status(cls, order_id: int, status: str) -> None:
        execute_query(
            "UPDATE orders SET status=%s WHERE id=%s", (status, order_id)
        )

    @classmethod
    def get_user_orders(cls, user_id: int) -> list[dict]:
        return execute_query(
            """SELECT o.*,
                      a.address_line, a.city, a.label AS addr_label
               FROM orders o
               JOIN addresses a ON a.id = o.address_id
               WHERE o.user_id = %s
               ORDER BY o.created_at DESC""",
            (user_id,), fetch=True,
        )

    @classmethod
    def get_user_orders_by_type(cls, user_id: int, order_type: str,
                                status: str | None = None) -> list[dict]:
        query = (
            """SELECT o.*,
                      a.address_line, a.city, a.label AS addr_label
               FROM orders o
               JOIN addresses a ON a.id = o.address_id
               WHERE o.user_id = %s AND o.order_type = %s"""
        )
        params = (user_id, order_type)
        if status:
            query += "\n               AND o.status = %s"
            params = (user_id, order_type, status)
        query += "\n               ORDER BY o.created_at DESC"
        return execute_query(query, params, fetch=True)

    @classmethod
    def get_order_items(cls, order_id: int) -> list[dict]:
        return execute_query(
            """SELECT oi.*, p.name, p.image_url, p.category,
                      p.is_repairable, p.is_recyclable
               FROM order_items oi
               JOIN products p ON p.id = oi.product_id
               WHERE oi.order_id = %s""",
            (order_id,), fetch=True,
        )

    @classmethod
    def get_user_purchase_items(cls, user_id: int, status: str) -> list[dict]:
        return execute_query(
            """SELECT oi.*, p.name, p.image_url, p.category,
                      p.is_repairable, p.is_recyclable
               FROM order_items oi
               JOIN orders o ON o.id = oi.order_id
               JOIN products p ON p.id = oi.product_id
               WHERE o.user_id = %s AND o.order_type = 'purchase' AND o.status = %s
               ORDER BY o.created_at DESC""",
            (user_id, status), fetch=True,
        )

    @classmethod
    def get_user_products_by_status(cls, user_id: int,
                                    status: str) -> list[dict]:
        return execute_query(
            """SELECT oi.*, p.name, p.image_url, p.category,
                      o.id AS order_id, o.status, o.created_at
               FROM order_items oi
               JOIN orders o ON o.id = oi.order_id
               JOIN products p ON p.id = oi.product_id
               WHERE o.user_id = %s AND o.status = %s
               ORDER BY o.created_at DESC""",
            (user_id, status), fetch=True,
        )

    @classmethod
    def get_all_orders(cls) -> list[dict]:
        return execute_query(
            """SELECT o.*,
                      u.full_name, u.email,
                      a.address_line, a.city
               FROM orders o
               JOIN users    u ON u.id = o.user_id
               JOIN addresses a ON a.id = o.address_id
               ORDER BY o.created_at DESC""",
            fetch=True,
        )

    @classmethod
    def admin_stats(cls) -> dict:
        rows = execute_query(
            """SELECT
                 COUNT(*) AS total,
                 SUM(status='Pending')   AS pending,
                 SUM(status='Accepted')  AS accepted,
                 SUM(status='Delivered') AS delivered,
                 SUM(status='Cancelled') AS cancelled,
                 COALESCE(SUM(total_amount),0) AS revenue
               FROM orders""",
            fetch=True,
        )
        return rows[0] if rows else {}
