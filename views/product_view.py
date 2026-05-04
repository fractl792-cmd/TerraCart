import tkinter as tk
import customtkinter as ctk
from PIL import Image
from customtkinter import CTkImage
from config import COLORS, PRODUCT_CATEGORIES
from controllers.review_controller import ReviewController
from views.base_window import make_label, make_button, make_card, NamedModal
from utils.formatters import fmt_price, truncate


class ProductListView:
    """Renders product grid into a parent scrollable frame."""

    COLS = 4

    def __init__(self, parent, products: list, on_click, on_cart=None, on_wish=None,
                 use_scroll: bool = True):
        self.parent    = parent
        self.products  = products
        self.on_click  = on_click
        self.on_cart   = on_cart
        self.on_wish   = on_wish
        self.use_scroll = use_scroll
        self._render()

    def _render(self):
        for w in self.parent.winfo_children():
            w.destroy()

        if not self.products:
            make_label(self.parent, "No products found 🌿",
                       18, color=COLORS["text_muted"]).pack(pady=80)
            return

        container = self.parent
        if self.use_scroll:
            container = ctk.CTkScrollableFrame(
                self.parent, fg_color="transparent")
            container.pack(fill="both", expand=True)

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
            # Row configuration
            grid.rowconfigure(row, weight=1)
            self._product_card(card, p)

    def _product_card(self, card, p):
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

        info = ctk.CTkFrame(card, fg_color="transparent")
        info.pack(fill="both", expand=True, padx=8)
        make_label(info, truncate(p["name"], 32), 13, bold=True,
                   color=COLORS["text_dark"]).pack(anchor="w")
        make_label(info, p.get("category", ""), 10,
                   color=COLORS["text_muted"]).pack(anchor="w", pady=(1, 3))

        details = ctk.CTkFrame(info, fg_color="transparent")
        details.pack(fill="x", pady=(0, 4))
        make_label(details, fmt_price(p["price"]), 14, bold=True,
                   color=COLORS["primary"]).pack(side="left")
        stock_color = (COLORS["success"]
                       if p.get("stock", 0) > 0
                       else COLORS["danger"])
        stock_text = (f"In Stock ({p['stock']})"
                      if p.get("stock", 0) > 0
                      else "Out of Stock")
        make_label(details, stock_text, 10,
                   color=stock_color).pack(side="right")

        btn_row = ctk.CTkFrame(card, fg_color="transparent")
        btn_row.pack(fill="x", padx=8, pady=4)

        make_button(
            btn_row, "Details",
            lambda pid=p["id"]: self.on_click(pid),
            width=80, height=28,
            color=COLORS["secondary"],
        ).pack(side="left", padx=1)

        if self.on_cart:
            make_button(
                btn_row, "🛒 Add",
                lambda pid=p["id"]: self.on_cart(pid),
                width=70, height=28,
            ).pack(side="left", padx=1)

        if self.on_wish:
            ctk.CTkButton(
                btn_row, text="♡",
                command=lambda pid=p["id"]: self.on_wish(pid),
                width=32, height=28,
                fg_color="transparent",
                hover_color=COLORS["accent"],
                text_color=COLORS["danger"],
                font=("Segoe UI", 14),
            ).pack(side="left")


class ProductDetailView(ctk.CTkFrame):
    """Full product detail view."""

    def __init__(self, parent, product: dict,
                 on_cart, on_repair, on_recycle, on_donate,
                 lifecycle_history: list, on_back=None, on_wish=None):
        super().__init__(parent, fg_color=COLORS["background"])
        self.pack(fill="both", expand=True)
        self.product = product
        self.on_cart = on_cart
        self.on_repair = on_repair
        self.on_recycle = on_recycle
        self.on_donate = on_donate
        self.lifecycle_history = lifecycle_history
        self.on_back = on_back
        self.on_wish = on_wish
        self._build()

    def _build(self):
        # Header with back button
        header = ctk.CTkFrame(self, fg_color=COLORS["card"], height=60)
        header.pack(fill="x", padx=0, pady=0)
        header.pack_propagate(False)

        if self.on_back:
            make_button(
                header, "← Back",
                self.on_back,
                width=80, height=36,
                color=COLORS["secondary"],
            ).pack(side="left", padx=16, pady=12)

        make_label(header, "Product Details", 18, bold=True,
                   color=COLORS["primary"]).pack(side="left", pady=12)

        scroll = ctk.CTkScrollableFrame(
            self, fg_color=COLORS["background"], border_width=0)
        scroll.pack(fill="both", expand=True, padx=20, pady=20)

        p = self.product

        # Header
        hdr = make_card(scroll)
        hdr.pack(fill="x", pady=(0, 12))

        top = ctk.CTkFrame(hdr, fg_color="transparent")
        top.pack(fill="x", padx=16, pady=16)

        # Image
        img = ctk.CTkFrame(
            top, fg_color=COLORS["accent"],
            width=160, height=160, corner_radius=10,
        )
        img.pack(side="left", padx=(0, 16))
        img.pack_propagate(False)

        if p.get("image_url"):
            try:
                pil_img = Image.open(p["image_url"])
                pil_img = pil_img.resize((160, 160), Image.Resampling.LANCZOS)
                ctk_img = CTkImage(pil_img, size=(160, 160))
                img_label = ctk.CTkLabel(img, image=ctk_img, text="")
                img_label.pack(expand=True)
            except Exception as e:
                ctk.CTkLabel(img, text="📦",
                             font=("Segoe UI", 64)).place(
                    relx=0.5, rely=0.5, anchor="center")
        else:
            ctk.CTkLabel(img, text="📦",
                         font=("Segoe UI", 64)).place(
                relx=0.5, rely=0.5, anchor="center")

        info = ctk.CTkFrame(top, fg_color="transparent")
        info.pack(side="left", fill="both", expand=True)

        make_label(info, p["name"], 18, bold=True).pack(anchor="w")
        make_label(info, p.get("category", ""), 13,
                   color=COLORS["text_muted"]).pack(anchor="w")
        make_label(info, fmt_price(p["price"]),
                   22, bold=True,
                   color=COLORS["primary"]).pack(anchor="w", pady=4)

        # Stock
        sc = COLORS["success"] if p.get("stock", 0) > 0 else COLORS["danger"]
        make_label(info,
                   f"Stock: {p.get('stock', 0)}",
                   13, color=sc).pack(anchor="w")

        # Eco info
        eco_row = ctk.CTkFrame(info, fg_color="transparent")
        eco_row.pack(anchor="w", pady=6)
        if p.get("is_repairable"):
            ctk.CTkLabel(eco_row, text="🔧 Repairable",
                         fg_color=COLORS["secondary"],
                         text_color="white",
                         font=("Segoe UI", 11),
                         corner_radius=4,
                         width=90, height=22).pack(
                side="left", padx=2)
        if p.get("is_recyclable"):
            ctk.CTkLabel(eco_row, text="♻ Recyclable",
                         fg_color=COLORS["primary"],
                         text_color="white",
                         font=("Segoe UI", 11),
                         corner_radius=4,
                         width=90, height=22).pack(
                side="left", padx=2)

        reviews = ReviewController.product_reviews(p["id"])
        avg_rating = ReviewController.average_rating(p["id"])
        review_card = make_card(scroll)
        review_card.pack(fill="x", pady=(0, 12))
        make_label(review_card, "Eco Reviews", 14, bold=True).pack(
            anchor="w", padx=16, pady=(12, 8))
        avg_stars = "⭐" * int(round(avg_rating)) if avg_rating else "No Rating"
        review_count = len(reviews)
        make_label(
            review_card,
            f"{avg_stars}  ({review_count} review{'s' if review_count != 1 else ''})",
            12, color=COLORS["success"] if review_count else COLORS["text_muted"]
        ).pack(anchor="w", padx=16, pady=(0, 8))
        if reviews:
            for r in reviews[:4]:
                entry = ctk.CTkFrame(review_card, fg_color=COLORS["background"],
                                     corner_radius=10)
                entry.pack(fill="x", padx=16, pady=4)
                header = ctk.CTkFrame(entry, fg_color="transparent")
                header.pack(fill="x", padx=10, pady=(10, 4))
                make_label(header,
                           r.get("full_name", "Anonymous"),
                           12, bold=True, color=COLORS["text_dark"]).pack(side="left")
                make_label(header,
                           "⭐" * int(r.get("rating", 0)),
                           12, color=COLORS["success"]).pack(side="right")
                make_label(entry,
                           r.get("comment", ""),
                           12, color=COLORS["text_muted"],
                           wraplength=560, justify="left").pack(
                    padx=10, pady=(0, 10))
        else:
            make_label(review_card,
                       "No reviews yet for this product.",
                       12, color=COLORS["text_muted"]).pack(
                anchor="w", padx=16, pady=(0, 12))

        # Description
        desc_card = make_card(scroll)
        desc_card.pack(fill="x", pady=(0, 12))
        make_label(desc_card, "Description", 14, bold=True).pack(
            anchor="w", padx=16, pady=(12, 4))
        make_label(desc_card,
                   p.get("description", "No description available."),
                   13, color=COLORS["text_muted"],
                   wraplength=580).pack(
            anchor="w", padx=16, pady=(0, 12))

        # Action buttons
        act = make_card(scroll)
        act.pack(fill="x", pady=(0, 12))
        make_label(act, "Actions", 14, bold=True).pack(
            anchor="w", padx=16, pady=(12, 8))

        btn_row = ctk.CTkFrame(act, fg_color="transparent")
        btn_row.pack(padx=16, pady=(0, 14))

        make_button(
            btn_row, "🛒 Add to Cart",
            lambda: self.on_cart(p["id"]),
            width=130, height=40,
        ).pack(side="left", padx=4)

        if self.on_wish:
            ctk.CTkButton(
                btn_row, text="♡ Wishlist",
                command=lambda: self.on_wish(p["id"]),
                width=100, height=40,
                fg_color="transparent",
                hover_color=COLORS["accent"],
                text_color=COLORS["danger"],
                font=("Segoe UI", 12),
            ).pack(side="left", padx=4)

        # End-of-Life Options
        eol = make_card(scroll)
        eol.pack(fill="x", pady=(0, 12))
        make_label(eol, "End-of-Life Options",
                   14, bold=True).pack(
            anchor="w", padx=16, pady=(12, 8))

        make_label(eol,
                   "Choose what to do with this product when you're done using it:",
                   12, color=COLORS["text_muted"]).pack(
            anchor="w", padx=16, pady=(0, 12))

        btn_row = ctk.CTkFrame(eol, fg_color="transparent")
        btn_row.pack(fill="x", padx=16, pady=(0, 16))

        # Recycle this product
        make_button(
            btn_row, "♻ Recycle this Product",
            lambda: self.on_recycle(p["id"]),
            width=180, height=40,
            color=COLORS["primary"],
        ).pack(side="left", padx=4)

        # Repair this product
        make_button(
            btn_row, "🔧 Repair this Product",
            lambda: self.on_repair(p["id"]),
            width=180, height=40,
            color=COLORS["warning"],
            hover="#D97706",
            text_color=COLORS["text_dark"],
        ).pack(side="left", padx=4)

        # Donate this product
        make_button(
            btn_row, "❤ Donate this Product",
            lambda: self.on_donate(p["id"]),
            width=180, height=40,
            color="#9333EA",
            hover="#7E22CE",
        ).pack(side="left", padx=4)


class CategoryFilterBar:
    def __init__(self, parent, categories: list, on_select):
        self.parent    = parent
        self.on_select = on_select
        self._build(categories)

    def _build(self, categories):
        bar = ctk.CTkFrame(self.parent, fg_color=COLORS["card"],
                           corner_radius=18,
                           border_width=1,
                           border_color=COLORS["border"])
        bar.pack(fill="x", padx=16, pady=(12, 0))

        make_label(bar, "Category:", 13,
                   color=COLORS["text_muted"]).pack(side="left", padx=8)

        all_cats = ["All"] + categories
        for cat in all_cats:
            ctk.CTkButton(
                bar, text=cat,
                command=lambda c=cat: self.on_select(c),
                fg_color=COLORS["secondary"],
                hover_color=COLORS["primary"],
                text_color="white",
                font=("Segoe UI", 12),
                width=90, height=28,
                corner_radius=14,
            ).pack(side="left", padx=3)
