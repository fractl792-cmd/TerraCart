from datetime import datetime


def fmt_price(amount) -> str:
    try:
        return f"৳ {float(amount):,.2f}"
    except (TypeError, ValueError):
        return "৳ 0.00"


def fmt_date(dt) -> str:
    if isinstance(dt, datetime):
        return dt.strftime("%d %b %Y, %I:%M %p")
    return str(dt)


def calculate_points(amount) -> int:
    try:
        return int(max(0, float(amount)) // 50)
    except (TypeError, ValueError):
        return 0


def fmt_eco(points: int) -> str:
    return f"🌿 {points:,} pts"


def truncate(text: str, length: int = 60) -> str:
    return text if len(text) <= length else text[:length] + "…"
