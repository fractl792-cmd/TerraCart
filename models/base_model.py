from database.connection import execute_query, execute_many
from utils.logger import get_logger

logger = get_logger(__name__)


class BaseModel:
    TABLE: str = ""

    @classmethod
    def find_by_id(cls, record_id: int) -> dict | None:
        rows = execute_query(
            f"SELECT * FROM {cls.TABLE} WHERE id = %s LIMIT 1",
            (record_id,), fetch=True,
        )
        return rows[0] if rows else None

    @classmethod
    def all(cls, limit: int = 100, offset: int = 0) -> list[dict]:
        return execute_query(
            f"SELECT * FROM {cls.TABLE} LIMIT %s OFFSET %s",
            (limit, offset), fetch=True,
        )

    @classmethod
    def delete(cls, record_id: int) -> int:
        return execute_query(
            f"DELETE FROM {cls.TABLE} WHERE id = %s", (record_id,)
        )
