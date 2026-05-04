import os
from dotenv import load_dotenv

load_dotenv()

# ─── App Config ───────────────────────────────────────────
APP_NAME    = os.getenv("APP_NAME", "TerraCart")
APP_VERSION = os.getenv("APP_VERSION", "1.0.0")

# ─── Database Config ──────────────────────────────────────
DB_CONFIG = {
    "host"    : os.getenv("DB_HOST",     "localhost"),
    "port"    : int(os.getenv("DB_PORT", 3306)),
    "database": os.getenv("DB_NAME",     "terracart_db"),
    "user"    : os.getenv("DB_USER",     "root"),
    "password": os.getenv("DB_PASSWORD", ""),
}

# ─── Eco‑Points ───────────────────────────────────────────
ECO_POINTS = {
    "repair"  : 50,
    "recycle" : 75,
    "donate"  : 100,
    "purchase": 10,
}

ECO_REDEEM = {
    "threshold": 1000,
    "discount" : 500,
}

# ─── Lifecycle States ─────────────────────────────────────
LIFECYCLE_STATES = ["New", "In Use", "Repairing", "Reused", "Recycled", "Disposed"]

# ─── Order Status ─────────────────────────────────────────
ORDER_STATUS = {
    "PENDING"   : "Pending",
    "ACCEPTED"  : "Accepted",
    "PROCESSING": "Processing",
    "SHIPPED"   : "Shipped",
    "DELIVERED" : "Delivered",
    "CANCELLED" : "Cancelled",
}

# ─── Colour Palette ───────────────────────────────────────
COLORS = {
    "primary"    : "#2D6A4F",
    "secondary"  : "#52B788",
    "accent"     : "#95D5B2",
    "background" : "#F0F4F0",
    "card"       : "#FFFFFF",
    "text_dark"  : "#1B1B1B",
    "text_light" : "#FFFFFF",
    "text_muted" : "#6B7280",
    "warning"    : "#F59E0B",
    "danger"     : "#EF4444",
    "success"    : "#10B981",
    "border"     : "#D1D5DB",
    "hover"      : "#1B4332",
    "sidebar"    : "#1B4332",
    "topbar"     : "#2D6A4F",
}

# ─── Address Label Options ────────────────────────────────
ADDRESS_LABELS = ["Home", "Office", "Other"]

# ─── Product Categories ───────────────────────────────────
PRODUCT_CATEGORIES = [
    "Electronics", "Clothing", "Furniture",
    "Books", "Toys", "Sports", "Home & Kitchen",
    "Beauty", "Automotive", "Garden", "Other",
]

# ─── Window Sizes ─────────────────────────────────────────
WINDOW = {
    "width" : 1920,
    "height": 1080,
    "min_w" : 1400,
    "min_h" : 800,
}
