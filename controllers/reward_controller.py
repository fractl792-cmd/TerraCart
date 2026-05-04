from services.reward_service import (
    get_user_rewards, get_leaderboard, get_total_points,
    get_points_by_action, get_recent_history, add_reward_transaction
)


class RewardController:
    @staticmethod
    def user_rewards(user_id: int):
        return get_user_rewards(user_id)

    @staticmethod
    def leaderboard(limit: int = 10):
        return get_leaderboard(limit)

    @staticmethod
    def total_points(user_id: int):
        return get_total_points(user_id)

    @staticmethod
    def points_by_action(user_id: int):
        return get_points_by_action(user_id)

    @staticmethod
    def recent_history(user_id: int, limit: int = 10):
        return get_recent_history(user_id, limit)

    @staticmethod
    def add_transaction(user_id: int, action: str, points: int,
                       order_id: int = None, description: str = ""):
        return add_reward_transaction(user_id, action, points, order_id, description)
