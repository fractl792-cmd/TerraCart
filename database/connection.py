import mysql.connector
from mysql.connector import Error, pooling
from config import DB_CONFIG
from utils.logger import get_logger

logger = get_logger(__name__)

_pool: pooling.MySQLConnectionPool | None = None


def get_pool() -> pooling.MySQLConnectionPool:
    global _pool
    if _pool is None:
        _pool = pooling.MySQLConnectionPool(
            pool_name="terracart_pool",
            pool_size=5,
            pool_reset_session=True,
            **DB_CONFIG,
        )
        logger.info("Connection pool created.")
    return _pool


def get_connection():
    """Return a pooled connection. Caller must close() it."""
    try:
        return get_pool().get_connection()
    except Error as e:
        logger.error(f"DB connection error: {e}")
        raise


def execute_query(query: str, params: tuple = (), fetch: bool = False):
    """
    Execute a single query.
    fetch=True  → returns list[dict]
    fetch=False → returns lastrowid
    """
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(query, params)
        if fetch:
            result = cur.fetchall()
            return result
        conn.commit()
        return cur.lastrowid
    except Error as e:
        conn.rollback()
        logger.error(f"Query error: {e}\nQuery: {query}\nParams: {params}")
        raise
    finally:
        cur.close()
        conn.close()


def execute_many(query: str, params_list: list[tuple]):
    conn = get_connection()
    try:
        cur = conn.cursor()
        cur.executemany(query, params_list)
        conn.commit()
    except Error as e:
        conn.rollback()
        logger.error(f"executemany error: {e}")
        raise
    finally:
        cur.close()
        conn.close()
