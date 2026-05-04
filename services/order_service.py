from models.order_model import OrderModel
from models.product_model import ProductModel
from models.lifecycle_model import LifecycleModel
from models.eco_reward_model import EcoRewardModel
from models.user_model import UserModel
from services.reward_service import add_reward_transaction
from utils.exceptions import StockError, ValidationError
from utils.logger import get_logger
from config import ECO_POINTS, ECO_REDEEM
from utils.formatters import calculate_points

logger = get_logger(__name__)


def place_order(user_id: int, address_id: int,
                cart_items: list[dict],
                order_type: str = "purchase",
                payment_method: str = "Cash on Delivery",
                note: str = "",
                redeem_points: bool = False) -> tuple[int, int]:
    """
    cart_items = [{"product_id": x, "quantity": y, "unit_price": z}, ...]
    """
    if not cart_items:
        raise ValidationError("Cart is empty.")

    # Check stock for purchase orders
    if order_type == "purchase":
        for item in cart_items:
            p = ProductModel.find_by_id(item["product_id"])
            if not p or p["stock"] < item["quantity"]:
                raise StockError(
                    f"Insufficient stock for '{p['name'] if p else item['product_id']}'."
                )

    total = sum(i["unit_price"] * i["quantity"] for i in cart_items)
    final_total = float(total)

    discount = 0
    if order_type == "purchase" and redeem_points:
        current_points = UserModel.get_eco_points(user_id)
        threshold = ECO_REDEEM["threshold"]
        if current_points < threshold:
            raise ValidationError(
                "Not enough eco-points to redeem a discount."
            )
        discount = ECO_REDEEM["discount"]
        final_total = max(0.0, float(total) - discount)

    order_id = OrderModel.create_order(
        user_id, address_id, order_type, total, payment_method, note
    )

    for item in cart_items:
        OrderModel.add_item(
            order_id, item["product_id"],
            item["quantity"], item["unit_price"]
        )
        if order_type == "purchase":
            ProductModel.decrement_stock(item["product_id"], item["quantity"])

    if order_type == "purchase" and discount > 0:
        threshold = ECO_REDEEM["threshold"]
        EcoRewardModel.add_reward(
            user_id, "redeem", -threshold, order_id,
            f"Redeemed {threshold} eco-points for a discount"
        )
        UserModel.deduct_eco_points(user_id, threshold)

    pts = 0
    logger.info(f"Order #{order_id} placed | user={user_id} type={order_type} pending delivery")
    return order_id, 0


def _award_purchase_points_on_delivery(order: dict) -> int:
    if order["order_type"] != "purchase":
        return 0
    if EcoRewardModel.exists_for_order(order["id"], "purchase"):
        return 0

    points = calculate_points(order["total_amount"])
    if points <= 0:
        return 0

    add_reward_transaction(
        order["user_id"],
        "purchase",
        points,
        order["id"],
        "Eco-points awarded upon delivery"
    )

    logger.info(
        f"Awarded {points} eco points for delivered order #{order['id']}"
    )
    return points


def update_order_status(order_id: int, status: str) -> int:
    order = OrderModel.find_by_id(order_id)
    if not order:
        raise ValidationError("Order not found.")

    if order["status"] == status:
        return 0

    OrderModel.update_status(order_id, status)
    if status in ("Accepted", "Delivered"):
        return _award_purchase_points_on_delivery(order)

    return 0


def cancel_order(order_id: int, user_id: int) -> None:
    order = OrderModel.find_by_id(order_id)
    if not order:
        raise ValidationError("Order not found.")
    if order["user_id"] != user_id:
        raise ValidationError("Not your order.")
    if order["status"] not in ("Pending",):
        raise ValidationError("Only pending orders can be cancelled.")
    OrderModel.update_status(order_id, "Cancelled")
