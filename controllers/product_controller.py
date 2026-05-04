from models.product_model import ProductModel
from models.lifecycle_model import LifecycleModel
from utils.validators import validate_price, validate_stock


class ProductController:
    @staticmethod
    def list_products(keyword: str = "", category: str = "",
                      order_by: str = "Newest First",
                      in_stock: bool = False,
                      repairable: bool = False,
                      recyclable: bool = False,
                      limit: int = 50, offset: int = 0):
        return ProductModel.search(
            keyword, category, order_by,
            in_stock, repairable, recyclable,
            limit, offset
        )

    @staticmethod
    def get_product(product_id: int):
        return ProductModel.find_by_id(product_id)

    @staticmethod
    def add_product(name, description, price, stock,
                    category, image_url="",
                    is_repairable=False,
                    is_recyclable=False,
                    eco_rating=0):
        return ProductModel.create(
            name, description, price, stock, category,
            image_url, is_repairable, is_recyclable, eco_rating
        )

    @staticmethod
    def update_product(product_id: int, **kwargs):
        ProductModel.update(product_id, **kwargs)

    @staticmethod
    def delete_product(product_id: int):
        ProductModel.update(product_id, is_active=0)

    @staticmethod
    def get_lifecycle(product_id: int):
        return LifecycleModel.get_by_product(product_id)

    @staticmethod
    def latest_lifecycle(product_id: int):
        return LifecycleModel.latest_status(product_id)
