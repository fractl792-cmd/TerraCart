import tkinter as tk
import customtkinter as ctk
from config import COLORS
from views.base_window import make_label, make_button, make_card
from utils.formatters import fmt_price, fmt_eco


class DashboardView(ctk.CTkFrame):
    """Main layout shell: sidebar + topbar + content area."""

    def __init__(self, master, app_ref):
        super().__init__(master, fg_color=COLORS["background"])
        self.app = app_ref
        self.place(relx=0, rely=0, relwidth=1, relheight=1)
        self._build_topbar()
        self._build_sidebar()
        self._build_content()

    # ── Topbar ──────────────────────────────────────────
    def _build_topbar(self):
        self.topbar = ctk.CTkFrame(
            self, fg_color=COLORS["card"],
            height=60, corner_radius=0,
        )
        self.topbar.pack(fill="x", side="top")
        self.topbar.pack_propagate(False)

        make_label(self.topbar, "🌿 TerraCart", 18, bold=True,
                   color=COLORS["primary"]).pack(
            side="left", padx=12)

        nav_frame = ctk.CTkFrame(self.topbar, fg_color="transparent")
        nav_frame.pack(side="left", padx=20)

        nav_items = [
            ("Lifecycle", "lifecycle"),
            ("Eco Rewards", "rewards"),
        ]
        for text, key in nav_items:
            ctk.CTkButton(
                nav_frame, text=text,
                command=lambda k=key: self.app.navigate(k),
                fg_color=COLORS["card"],
                hover_color=COLORS["accent"],
                text_color=COLORS["text_dark"],
                font=("Segoe UI", 12),
                width=100, height=30,
                corner_radius=12,
            ).pack(side="left", padx=4)

        # Search bar
        search_frame = ctk.CTkFrame(self.topbar, fg_color="transparent")
        search_frame.pack(side="left", padx=(12, 0))

        self.search_entry = ctk.CTkEntry(
            search_frame,
            textvariable=self.app.search_var,
            placeholder_text="Search products...",
            width=220, height=32,
            font=("Segoe UI", 11),
            border_width=1,
            border_color=COLORS["border"],
            fg_color=COLORS["background"],
            placeholder_text_color=COLORS["text_muted"],
        )
        self.search_entry.pack(side="left", padx=(0, 6), pady=3)
        self.search_entry.bind("<Return>", lambda e: self._perform_search())

        ctk.CTkButton(
            search_frame, text="🔍",
            command=self._perform_search,
            fg_color=COLORS["primary"],
            hover_color=COLORS["secondary"],
            text_color=COLORS["text_light"],
            font=("Segoe UI", 12),
            width=36, height=32,
            corner_radius=6,
        ).pack(side="left", pady=3)

        # Right icons
        right_frame = ctk.CTkFrame(self.topbar, fg_color="transparent")
        right_frame.pack(side="right", padx=10)

        self.wishlist_btn = ctk.CTkButton(
            right_frame, text="♡ Wishlist",
            command=self.app.open_wishlist,
            fg_color=COLORS["secondary"],
            hover_color=COLORS["accent"],
            text_color=COLORS["text_dark"],
            font=("Segoe UI", 11, "bold"),
            width=95, height=28, corner_radius=6,
        )
        self.wishlist_btn.pack(side="left", padx=(0, 6))

        self.cart_btn = ctk.CTkButton(
            right_frame, text="🛒 Cart (0)",
            command=self.app.open_cart,
            fg_color=COLORS["primary"],
            hover_color=COLORS["secondary"],
            text_color=COLORS["text_light"],
            font=("Segoe UI", 11, "bold"),
            width=85, height=28, corner_radius=6,
        )
        self.cart_btn.pack(side="left", padx=(0, 6))

        self.login_btn = ctk.CTkButton(
            right_frame, text="Sign In",
            command=self.app.open_login,
            fg_color=COLORS["secondary"],
            hover_color=COLORS["accent"],
            text_color=COLORS["text_dark"],
            font=("Segoe UI", 11, "bold"),
            width=75, height=28, corner_radius=6,
        )
        self.login_btn.pack(side="left", padx=(0, 6))

        self.points_badge = ctk.CTkLabel(
            right_frame,
            text="🌿 0 pts",
            fg_color=COLORS["primary"],
            text_color="white",
            font=("Segoe UI", 10, "bold"),
            corner_radius=14,
            width=110,
            height=28,
        )
        self.points_badge.pack(side="left", padx=(0, 6))

        self.user_label = ctk.CTkLabel(
            right_frame,
            text="👤 Guest",
            fg_color="transparent",
            text_color=COLORS["text_dark"],
            font=("Segoe UI", 10, "bold"),
            corner_radius=14,
            width=95,
            height=28,
        )
        self.user_label.pack(side="left")

    def _perform_search(self):
        """Perform search and navigate to products page."""
        search_term = self.app.search_var.get().strip()
        if search_term:
            self.app._current_search = search_term
            self.app.navigate("products")

    # ── Sidebar ─────────────────────────────────────────
    def _build_sidebar(self):
        self.sidebar = ctk.CTkFrame(
            self, fg_color=COLORS["sidebar"],
            width=200, corner_radius=0,
        )
        self.sidebar.pack(fill="y", side="left")
        self.sidebar.pack_propagate(False)

        make_label(self.sidebar, "Browse", 11,
                   color=COLORS["accent"]).pack(
            pady=(20, 6), padx=16, anchor="w")

        self._nav_btns = {}
        nav_items = [
            ("🏠  Home",       "home"),
            ("📦  Products",   "products"),
            ("🛒  My Orders",  "orders"),
            ("🧾  Purchase History", "purchase_history"),
            ("↩️  Reverse Request", "reverse_request"),
            ("🌿  Eco Rewards","rewards"),
            ("♻️  Recycle",    "recycle"),
            ("🔧  Repair",     "repair"),
            ("❤️  Donate",     "donate"),
            ("👤  Profile",    "profile"),
        ]
        for text, key in nav_items:
            btn = ctk.CTkButton(
                self.sidebar, text=text,
                command=lambda k=key: self.app.navigate(k),
                fg_color="transparent",
                hover_color=COLORS["primary"],
                text_color=COLORS["text_light"],
                font=("Segoe UI", 13),
                anchor="w", height=38,
                corner_radius=8,
            )
            btn.pack(fill="x", padx=10, pady=2)
            self._nav_btns[key] = btn

        # Admin link (hidden by default)
        self.admin_btn = ctk.CTkButton(
            self.sidebar, text="⚙️  Admin Panel",
            command=lambda: self.app.navigate("admin"),
            fg_color=COLORS["warning"],
            hover_color="#D97706",
            text_color=COLORS["text_dark"],
            font=("Segoe UI", 13, "bold"),
            anchor="w", height=38, corner_radius=8,
        )

    def show_admin_btn(self):
        self.admin_btn.pack(fill="x", padx=10, pady=(16, 2))

    def hide_admin_btn(self):
        self.admin_btn.pack_forget()

    # ── Content area ────────────────────────────────────
    def _build_content(self):
        self.content = ctk.CTkFrame(
            self, fg_color=COLORS["background"],
            corner_radius=0,
        )
        self.content.pack(
            fill="both", expand=True, side="left")

    def set_active_nav(self, key: str):
        for k, btn in self._nav_btns.items():
            btn.configure(
                fg_color=COLORS["primary"] if k == key
                else "transparent"
            )

    def update_topbar(self, user: dict | None):
        if user:
            self.user_label.configure(
                text=f"👤 {user['full_name']}"
            )
            self.points_badge.configure(
                text=fmt_eco(user['eco_points'])
            )
            self.login_btn.configure(
                text="Sign Out",
                command=self.app.logout,
                fg_color=COLORS["danger"],
                hover_color="#B91C1C",
            )
        else:
            self.user_label.configure(text="👤 Guest")
            self.points_badge.configure(text="🌿 0 pts")
            self.login_btn.configure(
                text="Sign In",
                command=self.app.open_login,
                fg_color=COLORS["secondary"],
                hover_color=COLORS["accent"],
            )

    def update_cart_btn(self, count: int):
        self.cart_btn.configure(text=f"🛒 Cart ({count})")

    def clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()
