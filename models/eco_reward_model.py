from models.base_model import BaseModel
from database.connection import execute_query


class EcoRewardModel(BaseModel):
    TABLE = "eco_rewards"

    @classmethod
    def add_reward(cls, user_id: int, action: str,
                   points: int, order_id: int = None,
                   description: str = "") -> int:
        return execute_query(
            """INSERT INTO eco_rewards
               (user_id, action, points, order_id, description)
               VALUES (%s,%s,%s,%s,%s)""",
            (user_id, action, points, order_id, description),
        )

    @classmethod
    def get_by_user(cls, user_id: int) -> list[dict]:
        return execute_query(
            "SELECT * FROM eco_rewards WHERE user_id=%s ORDER BY created_at DESC",
            (user_id,), fetch=True,
        )

    @classmethod
    def total_points(cls, user_id: int) -> int:
        rows = execute_query(
            "SELECT COALESCE(SUM(points),0) AS total FROM eco_rewards WHERE user_id=%s",
            (user_id,), fetch=True,
        )
        return int(rows[0]["total"]) if rows else 0

    @classmethod
    def exists_for_order(cls, order_id: int, action: str) -> bool:
        rows = execute_query(
            "SELECT id FROM eco_rewards WHERE order_id=%s AND action=%s LIMIT 1",
            (order_id, action), fetch=True,
        )
        return bool(rows)

    @classmethod
    def leaderboard(cls, limit: int = 10) -> list[dict]:
        return execute_query(
            """SELECT u.id, u.full_name, u.eco_points
               FROM users u
               WHERE u.role='user'
               ORDER BY u.eco_points DESC
               LIMIT %s""",
            (limit,), fetch=True,
        )
