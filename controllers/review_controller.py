from models.review_model import ReviewModel


class ReviewController:
    @staticmethod
    def add_review(user_id: int, rating: int,
                   comment: str, product_id: int | None = None) -> int:
        review_id = ReviewModel.create(user_id, rating, comment, product_id)
        if product_id is not None:
            ReviewController._refresh_product_rating(product_id)
        return review_id

    @staticmethod
    def get_user_reviews(user_id: int) -> list[dict]:
        return ReviewModel.get_by_user(user_id)

    @staticmethod
    def product_reviews(product_id: int) -> list[dict]:
        return ReviewModel.get_by_product(product_id)

    @staticmethod
    def average_rating(product_id: int) -> float:
        avg = ReviewModel.get_average_rating(product_id)
        return avg if avg is not None else 0.0

    @staticmethod
    def _refresh_product_rating(product_id: int) -> None:
        from models.product_model import ProductModel

        avg = ReviewModel.get_average_rating(product_id)
        eco_rating = int(round(avg)) if avg is not None else 0
        ProductModel.update(product_id, eco_rating=eco_rating)
