from models.lifecycle_model import LifecycleModel
from models.order_model import OrderModel
from utils.logger import get_logger

logger = get_logger(__name__)


def record_lifecycle(product_id: int, status: str,
                     order_id: int = None,
                     user_id: int = None,
                     note: str = "") -> None:
    LifecycleModel.add_entry(product_id, status, order_id, user_id, note)
    logger.info(f"Lifecycle: product={product_id} → {status}")


def get_product_history(product_id: int) -> list[dict]:
    return LifecycleModel.get_by_product(product_id)


def get_user_history(user_id: int) -> list[dict]:
    return LifecycleModel.get_by_user(user_id)
