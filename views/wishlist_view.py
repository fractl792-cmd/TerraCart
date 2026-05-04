import tkinter as tk
import customtkinter as ctk
from PIL import Image
from customtkinter import CTkImage

from config import COLORS
from views.base_window import make_label, make_button, make_card
from utils.formatters import fmt_price, truncate


class WishlistView:
    """Display user's wishlist products."""

    COLS = 4

    def __init__(self, parent, products: list, on_click, on_cart, on_remove):
        self.parent = parent
        self.products = products
        self.on_click = on_click
        self.on_cart = on_cart
        self.on_remove = on_remove
        self._render()

    def _render(self):
        for w in self.parent.winfo_children():
            w.destroy()

        # Header
        header = make_card(self.parent)
        header.pack(fill="x", padx=20, pady=(20, 10))

        top_row = ctk.CTkFrame(header, fg_color="transparent")
        top_row.pack(fill="x", padx=20, pady=(18, 12))

        make_label(top_row, "♡ My Wishlist", 24, bold=True,
                   color=COLORS["text_dark"]).pack(anchor="w")
        make_label(top_row, f"You have {len(self.products)} item(s) saved",
                   13, color=COLORS["text_muted"]).pack(anchor="w", pady=(6, 0))

        if not self.products:
            make_label(self.parent, "Your wishlist is empty 🌿",
                       18, color=COLORS["text_muted"]).pack(pady=80)
            return

        container = ctk.CTkScrollableFrame(
            self.parent, fg_color="transparent")
        container.pack(fill="both", expand=True, padx=0, pady=16)

        grid = ctk.CTkFrame(container, fg_color="transparent")
        grid.pack(fill="both", expand=True, padx=0, pady=16)

        # Configure grid columns
        for col in range(self.COLS):
            grid.columnconfigure(col, weight=1)

        for i, p in enumerate(self.products):
            row, col = divmod(i, self.COLS)
            card = make_card(grid)
            card.grid(row=row, column=col,
                      padx=8, pady=8, sticky="nsew")
            grid.rowconfigure(row, weight=1)
            self._product_card(card, p)

    def _product_card(self, card, p):
        # Badges
        badge_row = ctk.CTkFrame(card, fg_color="transparent")
        badge_row.pack(fill="x", padx=8, pady=(8, 2))
        if p.get("is_repairable"):
            ctk.CTkLabel(
                badge_row, text="🔧 Repairable",
                fg_color=COLORS["secondary"],
                text_color="white",
                font=("Segoe UI", 9),
                corner_radius=10,
                width=90, height=22,
            ).pack(side="left", padx=1)
        if p.get("is_recyclable"):
            ctk.CTkLabel(
                badge_row, text="♻ Recyclable",
                fg_color=COLORS["primary"],
                text_color="white",
                font=("Segoe UI", 9),
                corner_radius=10,
                width=90, height=22,
            ).pack(side="left", padx=1)

        # Image
        img_frame = ctk.CTkFrame(
            card, fg_color=COLORS["accent"],
            width=160, height=100, corner_radius=12,
        )
        img_frame.pack(padx=8, pady=(0, 8))
        img_frame.pack_propagate(False)

        if p.get("image_url"):
            try:
                img = Image.open(p["image_url"])
                img = img.resize((160, 100), Image.Resampling.LANCZOS)
                ctk_img = CTkImage(img, size=(160, 100))
                img_label = ctk.CTkLabel(img_frame, image=ctk_img, text="")
                img_label.pack(expand=True)
            except Exception as e:
                ctk.CTkLabel(
                    img_frame, text="📦",
                    font=("Segoe UI", 36),
                ).place(relx=0.5, rely=0.5, anchor="center")
        else:
            ctk.CTkLabel(
                img_frame, text="📦",
                font=("Segoe UI", 36),
            ).place(relx=0.5, rely=0.5, anchor="center")

        # Name
        make_label(card, truncate(p["name"], 30), 12, bold=True
                   ).pack(anchor="w", padx=8, pady=(0, 4))

        # Price and rating
        price_row = ctk.CTkFrame(card, fg_color="transparent")
        price_row.pack(fill="x", padx=8, pady=(0, 4))

        make_label(price_row, fmt_price(p["price"]), 13,
                   bold=True, color=COLORS["primary"]).pack(side="left")

        # Buttons
        btn_frame = ctk.CTkFrame(card, fg_color="transparent")
        btn_frame.pack(fill="x", padx=8, pady=(0, 8))

        stock_text = "In Stock" if p.get("stock", 0) > 0 else "Out of Stock"
        stock_color = COLORS["primary"] if p.get("stock", 0) > 0 else COLORS["text_muted"]

        make_button(
            btn_frame, "🛒 Add",
            lambda pid=p["id"]: self.on_cart(pid),
            width=60, height=32,
            color=stock_color,
        ).pack(side="left", padx=(0, 4), fill="x", expand=True)

        make_button(
            btn_frame, "♡",
            lambda pid=p["id"]: self.on_remove(pid),
            width=40, height=32,
            color=COLORS["danger"],
        ).pack(side="right", padx=(4, 0))
