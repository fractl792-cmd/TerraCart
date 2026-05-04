from services.order_service import place_order, cancel_order, update_order_status
from models.order_model import OrderModel
from models.user_model import UserModel


class OrderController:
    @staticmethod
    def place(user_id: int, address_id: int, cart_items: list,
              order_type: str = "purchase",
              payment_method: str = "Cash on Delivery",
              note: str = "",
              redeem_points: bool = False) -> tuple[int, int]:
        return place_order(
            user_id, address_id, cart_items, order_type,
            payment_method, note, redeem_points
        )

    @staticmethod
    def cancel(order_id: int, user_id: int):
        cancel_order(order_id, user_id)

    @staticmethod
    def get_user_orders(user_id: int):
        return OrderModel.get_user_orders(user_id)

    @staticmethod
    def get_user_orders_by_type(user_id: int, order_type: str,
                                status: str | None = None):
        return OrderModel.get_user_orders_by_type(user_id, order_type, status)

    @staticmethod
    def get_user_purchase_items(user_id: int, status: str):
        return OrderModel.get_user_purchase_items(user_id, status)

    @staticmethod
    def get_order_items(order_id: int):
        return OrderModel.get_order_items(order_id)

    @staticmethod
    def get_user_products_by_status(user_id: int, status: str):
        return OrderModel.get_user_products_by_status(user_id, status)

    @staticmethod
    def admin_update_status(order_id: int, status: str):
        return update_order_status(order_id, status)

    @staticmethod
    def get_all_orders():
        return OrderModel.get_all_orders()

    @staticmethod
    def stats():
        return OrderModel.admin_stats()
