from models.base_model import BaseModel
from database.connection import execute_query
from utils.validators import validate_price, validate_stock


class ProductModel(BaseModel):
    TABLE = "products"

    @classmethod
    def create(cls, name: str, description: str, price,
               stock, category: str, image_url: str = "",
               is_repairable: bool = False,
               is_recyclable: bool = False,
               eco_rating: int = 0) -> int:
        price = validate_price(price)
        stock = validate_stock(stock)
        return execute_query(
            """INSERT INTO products
               (name,description,price,stock,category,image_url,
                is_repairable,is_recyclable,eco_rating)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
            (name.strip(), description, price, stock, category,
             image_url, int(is_repairable), int(is_recyclable), eco_rating),
        )

    @classmethod
    def update(cls, product_id: int, **kwargs) -> None:
        allowed = {"name","description","price","stock","category",
                   "image_url","is_repairable","is_recyclable",
                   "eco_rating","is_active"}
        fields, vals = [], []
        for k, v in kwargs.items():
            if k in allowed:
                fields.append(f"{k}=%s")
                vals.append(v)
        if not fields:
            return
        vals.append(product_id)
        execute_query(
            f"UPDATE products SET {','.join(fields)} WHERE id=%s", tuple(vals)
        )

    @classmethod
    def search(cls, keyword: str = "", category: str = "",
               order_by: str = "Newest First",
               in_stock: bool = False,
               repairable: bool = False,
               recyclable: bool = False,
               limit: int = 50, offset: int = 0) -> list[dict]:
        q = "SELECT * FROM products WHERE is_active=1"
        params: list = []
        if keyword:
            q += " AND (name LIKE %s OR description LIKE %s)"
            kw = f"%{keyword}%"
            params += [kw, kw]
        if category and category != "All":
            q += " AND category=%s"
            params.append(category)
        if in_stock:
            q += " AND stock > 0"
        if repairable:
            q += " AND is_repairable=1"
        if recyclable:
            q += " AND is_recyclable=1"

        sort_map = {
            "Newest First": "id DESC",
            "Price: Low to High": "price ASC",
            "Price: High to Low": "price DESC",
            "Most Eco Points": "eco_rating DESC",
        }
        q += f" ORDER BY {sort_map.get(order_by, 'id DESC')} LIMIT %s OFFSET %s"
        params += [limit, offset]
        return execute_query(q, tuple(params), fetch=True)

    @classmethod
    def decrement_stock(cls, product_id: int, qty: int) -> None:
        execute_query(
            "UPDATE products SET stock = stock - %s WHERE id=%s AND stock >= %s",
            (qty, product_id, qty),
        )

    @classmethod
    def get_active(cls, limit: int = 100, offset: int = 0) -> list[dict]:
        return execute_query(
            "SELECT * FROM products WHERE is_active=1 ORDER BY id DESC LIMIT %s OFFSET %s",
            (limit, offset), fetch=True,
        )

    @classmethod
    def count_active(cls) -> int:
        rows = execute_query(
            "SELECT COUNT(*) AS cnt FROM products WHERE is_active=1", fetch=True
        )
        return rows[0]["cnt"] if rows else 0
