from services.lifecycle_service import (
    record_lifecycle, get_product_history, get_user_history
)


class LifecycleController:
    @staticmethod
    def record(product_id, status, order_id=None, user_id=None, note=""):
        record_lifecycle(product_id, status, order_id, user_id, note)

    @staticmethod
    def product_history(product_id):
        return get_product_history(product_id)

    @staticmethod
    def user_history(user_id):
        return get_user_history(user_id)
