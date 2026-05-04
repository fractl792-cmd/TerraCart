from models.eco_reward_model import EcoRewardModel
from models.user_model import UserModel


def get_user_rewards(user_id: int) -> list[dict]:
    return EcoRewardModel.get_by_user(user_id)


def get_leaderboard(limit: int = 10) -> list[dict]:
    return EcoRewardModel.leaderboard(limit)


def get_total_points(user_id: int) -> int:
    return UserModel.get_eco_points(user_id)


def get_points_by_action(user_id: int) -> dict:
    """Get total points earned by each action type."""
    rows = EcoRewardModel.get_by_user(user_id)
    points_by_action = {
        "purchase": 0,
        "recycle": 0,
        "repair": 0,
        "donate": 0
    }

    for row in rows:
        action = row.get("action", "").lower()
        if action in points_by_action:
            points_by_action[action] += row.get("points", 0)

    return points_by_action


def get_recent_history(user_id: int, limit: int = 10) -> list[dict]:
    """Get recent reward history with formatted descriptions."""
    rewards = EcoRewardModel.get_by_user(user_id)[:limit]

    # Action type mappings for display
    action_icons = {
        "purchase": "🛒",
        "recycle": "♻️",
        "repair": "🔧",
        "donate": "🎁"
    }

    action_names = {
        "purchase": "Purchase",
        "recycle": "Recycle",
        "repair": "Repair",
        "donate": "Donation"
    }

    formatted_history = []
    for reward in rewards:
        action = reward.get("action", "").lower()
        icon = action_icons.get(action, "⭐")
        action_name = action_names.get(action, reward.get("action", "Action"))

        # Format description
        description = reward.get("description", "")
        if not description:
            description = f"{action_name} of 1 item"

        # Format date
        created_at = reward.get("created_at", "")
        if created_at:
            # Assuming created_at is a datetime object or string
            date_str = created_at.strftime("%b %d, %Y") if hasattr(created_at, 'strftime') else str(created_at)[:10]
        else:
            from datetime import datetime
            date_str = datetime.now().strftime("%b %d, %Y")

        formatted_history.append({
            "icon": icon,
            "description": description,
            "date": date_str,
            "points": f"+{reward.get('points', 0)}",
            "action": action
        })

    return formatted_history


def add_reward_transaction(user_id: int, action: str, points: int,
                          order_id: int = None, description: str = "") -> bool:
    """Add a reward transaction and update user's total points."""
    try:
        # Add the reward transaction
        EcoRewardModel.add_reward(user_id, action, points, order_id, description)

        # Update user's total eco points
        UserModel.update_eco_points(user_id, points)

        return True
    except Exception as e:
        print(f"Error adding reward: {e}")
        return False
