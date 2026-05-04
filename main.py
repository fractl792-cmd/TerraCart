"""
TerraCart — Eco-Friendly E-Commerce Platform
Entry point: python main.py
"""

import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
from PIL import Image

from config import APP_NAME, COLORS, PRODUCT_CATEGORIES, ECO_POINTS, ECO_REDEEM
from utils.formatters import fmt_price
from views.base_window import BaseWindow, make_label, make_button, make_card, NamedModal
from views.dashboard_view import DashboardView
from views.product_view import (
    ProductListView, ProductDetailView, CategoryFilterBar
)
from views.order_view import (
    CartView, CheckoutView, AddAddressView, OrderListView
)
from views.lifecycle_view import LifecycleView
from views.reward_view import RewardView
from views.profile_view import ProfileView
from views.wishlist_view import WishlistView

from controllers.auth_controller import AuthController
from controllers.product_controller import ProductController
from controllers.order_controller import OrderController
from controllers.lifecycle_controller import LifecycleController
from controllers.reward_controller import RewardController
from models.user_model import UserModel
from database.connection import execute_query
from utils.logger import get_logger

logger = get_logger("TerraCart")


class TerraCartApp(BaseWindow):

    def __init__(self):
        super().__init__()
        self._cart: dict[int, dict] = {}   # product_id → cart item
        self._current_category = "All"
        self._current_search   = ""
        self._current_sort     = "Newest First"
        self._current_filters  = {
            "in_stock": False,
            "repairable": False,
            "recyclable": False,
        }
        self._current_page     = "home"
        self._current_product_id = None
        self._auth_frame       = None
        self.search_var = tk.StringVar()
        self.sort_var   = tk.StringVar(value=self._current_sort)

        self._init_db()
        self._build_ui()
        self.navigate("home")

    # ── DB init ─────────────────────────────────────────
    def _init_db(self):
        try:
            self._run_schema()
        except Exception as e:
            logger.error(f"DB init error: {e}")
            messagebox.showerror(
                "Database Error",
                f"Could not connect to MySQL.\n\n{e}\n\n"
                "Please check your .env and ensure MySQL is running.",
            )

    def _run_schema(self):
        import os
        schema_path = os.path.join(os.path.dirname(__file__), "database", "schema.sql")
        if not os.path.exists(schema_path):
            return
        with open(schema_path, "r", encoding="utf-8") as f:
            raw = f.read()
        # Execute each non-empty statement
        for stmt in raw.split(";"):
            stmt = stmt.strip()
            if stmt and not stmt.startswith("--"):
                try:
                    execute_query(stmt)
                except Exception:
                    pass   # Ignore "already exists" errors
        logger.info("Database schema initialized.")

    # ── UI ──────────────────────────────────────────────
    def _build_ui(self):
        self.dashboard = DashboardView(self, app_ref=self)

    def _destroy_auth(self):
        if self._auth_frame and self._auth_frame.winfo_exists():
            self._auth_frame.destroy()
        self._auth_frame = None

    def _show_dashboard(self):
        self.dashboard.place(relx=0, rely=0, relwidth=1, relheight=1)

    def _hide_dashboard(self):
        self.dashboard.place_forget()

    def update_dashboard(self):
        """Refresh the dashboard content and topbar state."""
        self.dashboard.update_topbar(AuthController.current_user())
        if self._current_page in ("login", "register"):
            return

        self.dashboard.set_active_nav(self._current_page)
        self.dashboard.clear_content()
        parent = self.dashboard.content

        if self._current_page == "home":
            self._show_home(parent)
        elif self._current_page == "products":
            self.search_var.set(self._current_search)
            self._show_products(parent)
        elif self._current_page == "orders":
            self._show_orders(parent)
        elif self._current_page == "purchase_history":
            self._show_purchase_history(parent)
        elif self._current_page == "rewards":
            self._show_rewards(parent)
        elif self._current_page == "lifecycle":
            self._show_lifecycle(parent)
        elif self._current_page == "reverse_request":
            self._show_reverse_request_dashboard(parent)
        elif self._current_page == "recycle":
            self._show_reverse("recycle", parent)
        elif self._current_page == "repair":
            self._show_reverse("repair", parent)
        elif self._current_page == "donate":
            self._show_reverse("donate", parent)
        elif self._current_page == "profile":
            self._show_profile(parent)
        elif self._current_page == "cart":
            self._show_cart(parent)
        elif self._current_page == "wishlist":
            self._show_wishlist(parent)
        elif self._current_page == "checkout":
            self._show_checkout(parent)
        elif self._current_page == "add_address":
            self._show_add_address(parent)
        elif self._current_page == "product_detail":
            self._show_product_detail(parent)
        elif self._current_page == "admin":
            self._show_admin(parent)

    # ── Navigation ──────────────────────────────────────
    def navigate(self, page: str):
        self._current_page = page
        if page in ("login", "register"):
            self._hide_dashboard()
            self._destroy_auth()
            if page == "login":
                self._show_login()
            else:
                self._show_register()
            return

        self._destroy_auth()
        self._show_dashboard()
        self.dashboard.set_active_nav(page)
        self.dashboard.clear_content()
        parent = self.dashboard.content

        if page == "home":
            self._show_home(parent)
        elif page == "products":
            # Update search var for the topbar search
            self.search_var.set(self._current_search)
            self._show_products(parent)
        elif page == "orders":
            self._require_login(lambda: self._show_orders(parent))
        elif page == "purchase_history":
            self._require_login(lambda: self._show_purchase_history(parent))
        elif page == "rewards":
            self._require_login(lambda: self._show_rewards(parent))
        elif page == "lifecycle":
            self._require_login(lambda: self._show_lifecycle(parent))
        elif page == "reverse_request":
            self._require_login(lambda: self._show_reverse_request_dashboard(parent))
        elif page == "recycle":
            self._require_login(lambda: self._show_reverse("recycle", parent))
        elif page == "repair":
            self._require_login(lambda: self._show_reverse("repair", parent))
        elif page == "donate":
            self._require_login(lambda: self._show_reverse("donate", parent))
        elif page == "profile":
            self._require_login(lambda: self._show_profile(parent))
        elif page == "cart":
            self._show_cart(parent)
        elif page == "wishlist":
            self._require_login(lambda: self._show_wishlist(parent))
        elif page == "checkout":
            self._require_login(lambda: self._show_checkout(parent))
        elif page == "add_address":
            self._require_login(lambda: self._show_add_address(parent))
        elif page == "product_detail":
            self._show_product_detail(parent)
        elif page == "admin":
            self._show_admin(parent)

    # ── Home page ───────────────────────────────────────
    def _show_home(self, parent):
        scroll = ctk.CTkScrollableFrame(
            parent, fg_color=COLORS["background"])
        scroll.pack(fill="both", expand=True)

        # Hero section
        hero = ctk.CTkFrame(
            scroll, fg_color=COLORS["primary"],
            corner_radius=16)
        hero.pack(fill="x", padx=20, pady=(20, 16))

        make_label(hero, APP_NAME, 32, bold=True,
                   color="white").pack(pady=(24, 6))
        make_label(hero,
                   "Sustainable shopping: Recycle, Reuse, Donate",
                   14, color=COLORS["accent"]).pack(pady=(0, 24))

        # Feature cards
        cards_row = ctk.CTkFrame(scroll, fg_color="transparent")
        cards_row.pack(fill="x", padx=20, pady=(0, 16))

        card_data = [
            ("♻", "Recycle", "Give items a second life by turning them into new materials."),
            ("🔄", "Reuse", "Extend product value through thoughtful reuse and repair."),
            ("❤️", "Donate", "Share quality goods with others and reduce waste."),
        ]
        for icon, title, desc in card_data:
            card = make_card(cards_row, corner_radius=12)
            card.pack(side="left", fill="both", expand=True, padx=4, pady=4)

            make_label(card, icon, 36, bold=True,
                       color=COLORS["primary"]).pack(pady=(16, 8))
            make_label(card, title, 16, bold=True).pack()
            make_label(card, desc, 11, color=COLORS["text_muted"],
                       wraplength=200, justify="center").pack(pady=(8, 16))

        # Featured products
        featured = make_card(scroll)
        featured.pack(fill="both", expand=True, padx=20, pady=(0, 16))

        make_label(featured, "Featured Products", 18, bold=True).pack(
            anchor="w", padx=16, pady=(16, 4))
        make_label(featured,
                   "Top eco-friendly items ready to shop",
                   12, color=COLORS["text_muted"]).pack(
            anchor="w", padx=16, pady=(0, 12))

        ProductListView(
            featured,
            ProductController.list_products(limit=16),
            on_click=self.open_product_detail,
            on_cart=self.add_to_cart,
            on_wish=lambda pid: None,
            use_scroll=False,
        )

        # Footer
        footer = make_card(scroll)
        footer.pack(fill="x", padx=20, pady=(0, 20))

        for col in range(3):
            footer.grid_columnconfigure(col, weight=1)

        left_col = ctk.CTkFrame(footer, fg_color="transparent")
        left_col.grid(row=0, column=0, padx=16, pady=12, sticky="nsew")
        make_label(left_col, "TerraCart", 14, bold=True,
                   color=COLORS["primary"]).pack(anchor="w")
        make_label(left_col,
                   "A circular economy platform that helps products live longer and the planet breathe easier.",
                   10, color=COLORS["text_muted"], wraplength=200).pack(anchor="w", pady=(6, 0))

        mid_col = ctk.CTkFrame(footer, fg_color="transparent")
        mid_col.grid(row=0, column=1, padx=16, pady=12, sticky="nsew")
        make_label(mid_col, "SUSTAINABILITY", 11, bold=True,
                   color=COLORS["text_dark"]).pack(anchor="w")
        for item in ["Circular Economy", "Repair & Reuse Program",
                     "Recycling Network", "Carbon Footprint", "Our Mission"]:
            make_label(mid_col, item, 10,
                       color=COLORS["text_muted"]).pack(anchor="w", pady=1)

        right_col = ctk.CTkFrame(footer, fg_color="transparent")
        right_col.grid(row=0, column=2, padx=16, pady=12, sticky="nsew")
        make_label(right_col, "CONTACT", 11, bold=True,
                   color=COLORS["text_dark"]).pack(anchor="w")
        for item in ["hello@terracart.eco", "01620-427441, 01837821708",
                     "Rupnagar Resident Area (R/A), Mirpur-2, Dhaka-1216"]:
            make_label(right_col, item, 10,
                       color=COLORS["text_muted"]).pack(anchor="w", pady=1)

    # ── Products page ───────────────────────────────────
    def _show_products(self, parent):
        header = make_card(parent)
        header.pack(fill="x", padx=20, pady=(20, 10))

        top_row = ctk.CTkFrame(header, fg_color="transparent")
        top_row.pack(fill="x", padx=20, pady=(18, 12))

        make_label(top_row, "Eco Products", 24, bold=True,
                   color=COLORS["text_dark"]).pack(anchor="w")
        make_label(top_row, "Browse 12 sustainable products ready to shop, repair, or recycle.",
                   13, color=COLORS["text_muted"]).pack(anchor="w", pady=(6, 0))

        search_row = ctk.CTkFrame(header, fg_color=COLORS["background"],
                                  corner_radius=16,
                                  border_width=1,
                                  border_color=COLORS["border"])
        search_row.pack(fill="x", padx=20, pady=(0, 16))

        search_entry = ctk.CTkEntry(
            search_row,
            textvariable=self.search_var,
            placeholder_text="Search products...",
            width=520, height=44,
            font=("Segoe UI", 13),
            border_width=0,
            fg_color=COLORS["card"],
            placeholder_text_color=COLORS["text_muted"],
        )
        search_entry.pack(side="left", padx=(14, 8), pady=8, fill="x", expand=True)
        search_entry.bind("<Return>", lambda e: self._apply_search())

        make_button(
            search_row, "Search",
            self._apply_search,
            width=110, height=40,
            color=COLORS["primary"],
            hover=COLORS["accent"],
        ).pack(side="left", padx=(0, 8), pady=8)

        ctk.CTkComboBox(
            search_row,
            values=["Newest First", "Price: Low to High",
                    "Price: High to Low", "Most Eco Points"],
            variable=self.sort_var,
            width=170,
            fg_color=COLORS["card"],
            button_color=COLORS["primary"],
            dropdown_hover_color=COLORS["accent"],
            text_color=COLORS["text_dark"],
            font=("Segoe UI", 13),
            command=self._select_sort,
        ).pack(side="left", padx=8, pady=8)

        make_button(
            search_row, "Filters",
            self._show_product_filter,
            width=110, height=40,
            color=COLORS["secondary"],
            hover=COLORS["accent"],
        ).pack(side="left", padx=(8, 20), pady=8)

        make_button(
            search_row, "+ Reverse Request",
            lambda: self._require_login(lambda: self.navigate("reverse_request")),
            width=150, height=40,
            color=COLORS["success"],
            hover=COLORS["primary"],
        ).pack(side="right", padx=(0, 8), pady=8)

        CategoryFilterBar(parent, PRODUCT_CATEGORIES,
                          on_select=self._filter_category)

        products = ProductController.list_products(
            keyword=self._current_search,
            category=self._current_category,
            order_by=self._current_sort,
            in_stock=self._current_filters["in_stock"],
            repairable=self._current_filters["repairable"],
            recyclable=self._current_filters["recyclable"],
            limit=100,
        )
        ProductListView(parent, products,
                        on_click=self.open_product_detail,
                        on_cart=self.add_to_cart,
                        on_wish=self._add_to_wishlist)


    def _select_sort(self, value: str):
        self._current_sort = value
        self.navigate("products")

    def _apply_search(self):
        self._current_search = self.search_var.get().strip()
        self.navigate("products")

    def _show_filter_hint(self):
        messagebox.showinfo(
            "Filters",
            "Use the search box, sort dropdown, category buttons, or the Filters button to narrow products.",
            parent=self,
        )

    def _show_reverse_request_form(self):
        self.navigate("reverse_request")

    def _show_reverse_request_dashboard(self, parent):
        for w in parent.winfo_children():
            w.destroy()

        user = AuthController.current_user()
        purchased_items = OrderController.get_user_purchase_items(
            user["id"], "Delivered"
        )
        if not purchased_items:
            messagebox.showinfo(
                "No Delivered Products",
                "You do not have any delivered purchased products available for reverse request.",
                parent=self,
            )
            self.navigate("purchase_history")
            return

        page = ctk.CTkScrollableFrame(
            parent, fg_color="#F9FAFB")
        page.pack(fill="both", expand=True)

        card = make_card(page, fg_color="white", corner_radius=20,
                         border_width=1, border_color="#E5E7EB")
        card.pack(fill="x", padx=20, pady=(20, 10))

        header = ctk.CTkFrame(card, fg_color="white")
        header.pack(fill="x", pady=20, padx=20)
        make_label(header, "New Reverse Logistics Request", 24,
                   bold=True, color=COLORS["text_dark"]).pack(side="left")
        ctk.CTkButton(
            header, text="✕",
            width=38, height=38,
            fg_color=COLORS["card"],
            hover_color=COLORS["hover"],
            text_color=COLORS["text_dark"],
            corner_radius=12,
            command=lambda: self.navigate("purchase_history"),
        ).pack(side="right")

        body = ctk.CTkFrame(page, fg_color="#F9FAFB")
        body.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        make_label(body, "Request Type", 16, bold=True,
                   color=COLORS["text_dark"]).pack(anchor="w", pady=(0, 10))

        type_frame = ctk.CTkFrame(body, fg_color="transparent")
        type_frame.pack(fill="x", pady=(0, 18))

        request_type = tk.StringVar(value="repair")
        type_buttons = {}

        def update_request_cards(selected):
            request_type.set(selected)
            for key, frame in type_buttons.items():
                selected_style = key == selected
                frame.configure(
                    fg_color="#E6F7F7" if selected_style else "white",
                    border_color=COLORS["primary"] if selected_style else "#E5E7EB",
                )
                for child in frame.winfo_children():
                    if isinstance(child, ctk.CTkLabel):
                        child.configure(
                            text_color=COLORS["primary"] if selected_style else COLORS["text_dark"]
                        )

        def make_type_card(icon, label_text, points, value):
            card_frame = ctk.CTkFrame(
                type_frame,
                fg_color="white",
                corner_radius=16,
                border_width=1,
                border_color="#E5E7EB",
                height=130,
            )
            card_frame.pack(side="left", expand=True, fill="x", padx=6)
            card_frame.pack_propagate(False)
            card_frame.bind("<Button-1>", lambda e, v=value: update_request_cards(v))

            icon_label = make_label(card_frame, icon, 22, bold=True,
                                    color=COLORS["text_dark"])
            icon_label.pack(pady=(18, 6))
            icon_label.bind("<Button-1>", lambda e, v=value: update_request_cards(v))

            make_label(card_frame, label_text, 14, bold=True,
                       color=COLORS["text_dark"]).pack(pady=(0, 4))
            points_label = make_label(card_frame, points, 12,
                                      color=COLORS["text_dark"])
            points_label.pack()
            points_label.bind("<Button-1>", lambda e, v=value: update_request_cards(v))
            return card_frame

        type_buttons["repair"] = make_type_card(
            "🔧", "Repair", f"+{ECO_POINTS['repair']} pts", "repair"
        )
        type_buttons["recycle"] = make_type_card(
            "♻️", "Recycle", f"+{ECO_POINTS['recycle']} pts", "recycle"
        )
        type_buttons["donate"] = make_type_card(
            "🎁", "Donation", f"+{ECO_POINTS['donate']} pts", "donate"
        )
        update_request_cards("repair")

        product_map = {
            f"{item['name']} (#{item['product_id']})": item
            for item in purchased_items
        }
        product_placeholder = "Choose a product..."
        product_var = tk.StringVar(value=product_placeholder)

        product_section = make_card(body, fg_color="white",
                                    corner_radius=16,
                                    border_width=1,
                                    border_color="#E5E7EB")
        product_section.pack(fill="x", pady=(0, 18))
        header_row = ctk.CTkFrame(product_section, fg_color="transparent")
        header_row.pack(fill="x", padx=20, pady=(18, 4))
        make_label(header_row, "🔎 Select Product", 14,
                   bold=True, color=COLORS["text_dark"]).pack(side="left")
        ctk.CTkLabel(
            header_row, text="Choose a product from your delivered orders.",
            text_color=COLORS["text_muted"], font=("Segoe UI", 11)
        ).pack(side="right")

        ctk.CTkOptionMenu(
            product_section,
            values=[product_placeholder] + list(product_map.keys()),
            variable=product_var,
            width=520,
            fg_color="white",
            button_color=COLORS["card"],
            dropdown_hover_color=COLORS["accent"],
            text_color=COLORS["text_dark"],
            font=("Segoe UI", 13),
        ).pack(padx=20, pady=(0, 20))

        center_placeholder = "Choose a center..."
        service_centers = [
            center_placeholder,
            "Dhaka Service Center",
            "Chittagong Service Center",
            "Sylhet Service Center",
            "Rajshahi Service Center",
        ]
        center_var = tk.StringVar(value=center_placeholder)

        service_section = make_card(body, fg_color="white",
                                    corner_radius=16,
                                    border_width=1,
                                    border_color="#E5E7EB")
        service_section.pack(fill="x", pady=(0, 18))
        header_row = ctk.CTkFrame(service_section, fg_color="transparent")
        header_row.pack(fill="x", padx=20, pady=(18, 4))
        make_label(header_row, "📍 Assign Service Center", 14,
                   bold=True, color=COLORS["text_dark"]).pack(side="left")
        ctk.CTkLabel(
            header_row, text="Select the nearest service location.",
            text_color=COLORS["text_muted"], font=("Segoe UI", 11)
        ).pack(side="right")

        ctk.CTkOptionMenu(
            service_section,
            values=service_centers,
            variable=center_var,
            width=520,
            fg_color="white",
            button_color=COLORS["card"],
            dropdown_hover_color=COLORS["accent"],
            text_color=COLORS["text_dark"],
            font=("Segoe UI", 13),
        ).pack(padx=20, pady=(0, 20))

        notes_section = make_card(body, fg_color="white",
                                  corner_radius=16,
                                  border_width=1,
                                  border_color="#E5E7EB")
        notes_section.pack(fill="x", pady=(0, 18))
        make_label(notes_section, "Additional Notes", 14,
                   bold=True, color=COLORS["text_dark"]).pack(
                       anchor="w", padx=20, pady=(18, 4))
        notes_box = ctk.CTkTextbox(
            notes_section, width=520, height=140,
            font=("Segoe UI", 13),
            corner_radius=16,
            fg_color="#F7FAFC",
            text_color=COLORS["text_dark"],
        )
        notes_box.pack(padx=20, pady=(0, 20))

        err_var = tk.StringVar()
        ctk.CTkLabel(body, textvariable=err_var,
                     text_color=COLORS["danger"],
                     font=("Segoe UI", 12)).pack(pady=(0, 8))

        btn_row = ctk.CTkFrame(body, fg_color="transparent")
        btn_row.pack(fill="x", pady=(0, 20), padx=20)
        submit_btn = make_button(
            btn_row, "Submit Request", lambda: None,
            width=200, height=44,
            color=COLORS["primary"],
        )
        submit_btn.configure(state="disabled")

        def update_submit_state(*args):
            can_submit = (
                product_var.get() != product_placeholder and
                center_var.get() != center_placeholder and
                notes_box.get("1.0", "end").strip()
            )
            submit_btn.configure(state="normal" if can_submit else "disabled")

        product_var.trace_add("write", update_submit_state)
        center_var.trace_add("write", update_submit_state)
        notes_box.bind("<KeyRelease>", lambda e: update_submit_state())

        def submit_request():
            selected_product = product_map.get(product_var.get())
            if not selected_product:
                err_var.set("Please choose a delivered product.")
                return
            selected_type = request_type.get()
            if selected_type == "repair" and not selected_product.get("is_repairable"):
                err_var.set("This product is not repairable.")
                return
            if selected_type == "recycle" and not selected_product.get("is_recyclable"):
                err_var.set("This product is not recyclable.")
                return
            if center_var.get() == center_placeholder:
                err_var.set("Please assign a service center.")
                return

            addresses = UserModel.get_addresses(user["id"])
            if not addresses:
                err_var.set("Please add an address before submitting a reverse request.")
                return

            note = notes_box.get("1.0", "end").strip()
            try:
                oid, _ = OrderController.place(
                    user_id=user["id"],
                    address_id=addresses[0]["id"],
                    cart_items=[{
                        "product_id": selected_product["product_id"],
                        "quantity": 1,
                        "unit_price": 0,
                    }],
                    order_type=selected_type,
                    payment_method="Free",
                    note=(f"Service Center: {center_var.get()}\n"
                          f"Product: {selected_product['name']}\n"
                          f"Notes: {note}"),
                )
                
                points_earned = ECO_POINTS.get(selected_type, 0)
                
                if points_earned > 0:
                    RewardController.add_transaction(
                        user["id"], selected_type, points_earned,
                        f"{selected_type.capitalize()} request for {selected_product['name']}"
                    )

                # Move lifecycle state for the selected product
                lifecycle_status = {
                    "repair": "Repairing",
                    "recycle": "Recycled",
                    "donate": "Disposed",
                }.get(selected_type, "In Use")

                LifecycleController.record(
                    selected_product["product_id"],
                    lifecycle_status,
                    order_id=oid,
                    user_id=user["id"],
                    note=(f"{selected_type.capitalize()} request submitted via reverse logistics")
                )
                
                self.update_dashboard()
                messagebox.showinfo(
                    "Request Submitted",
                    f"Your reverse request (Order #{oid}) has been submitted!\n"
                    f"You earned {points_earned} eco-points!",
                    parent=self,
                )
                self.navigate("purchase_history")
            except Exception as e:
                err_var.set(str(e))

        btn_row = ctk.CTkFrame(body, fg_color="transparent")
        btn_row.pack(fill="x", pady=(0, 20), padx=20)
        make_button(btn_row, "Cancel",
                    lambda: self.navigate("purchase_history"),
                    width=140, height=44,
                    color=COLORS["secondary"]).pack(side="left")
        submit_btn.configure(command=submit_request)
        submit_btn.pack(side="right")

    def _show_product_filter(self):
        modal = NamedModal(self, "product_filters")
        modal.title("Product Filters")
        modal.configure(fg_color=COLORS["background"])
        modal.geometry("420x320")

        ctk.CTkFrame(modal, fg_color=COLORS["background"]).pack(fill="both", expand=True, padx=20, pady=20)
        make_label(modal, "Filter Products", 18, bold=True,
                   color=COLORS["primary"]).pack(anchor="w", pady=(0, 12))

        category_var = tk.StringVar(value=self._current_category)
        make_label(modal, "Category", 12, color=COLORS["text_muted"]).pack(anchor="w")
        ctk.CTkOptionMenu(
            modal,
            values=["All"] + PRODUCT_CATEGORIES,
            variable=category_var,
            width=360,
            fg_color=COLORS["card"],
            button_color=COLORS["primary"],
            dropdown_hover_color=COLORS["accent"],
            text_color=COLORS["text_dark"],
        ).pack(pady=(4, 12))

        in_stock_var = tk.BooleanVar(value=self._current_filters["in_stock"])
        repairable_var = tk.BooleanVar(value=self._current_filters["repairable"])
        recyclable_var = tk.BooleanVar(value=self._current_filters["recyclable"])

        ctk.CTkCheckBox(modal, text="In Stock Only",
                        variable=in_stock_var).pack(anchor="w", pady=4)
        ctk.CTkCheckBox(modal, text="Repairable Items",
                        variable=repairable_var).pack(anchor="w", pady=4)
        ctk.CTkCheckBox(modal, text="Recyclable Items",
                        variable=recyclable_var).pack(anchor="w", pady=4)

        btn_frame = ctk.CTkFrame(modal, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(18, 0))

        def apply_filters():
            self._current_category = category_var.get()
            self._current_filters["in_stock"] = in_stock_var.get()
            self._current_filters["repairable"] = repairable_var.get()
            self._current_filters["recyclable"] = recyclable_var.get()
            modal.destroy()
            self.navigate("products")

        def reset_filters():
            category_var.set("All")
            in_stock_var.set(False)
            repairable_var.set(False)
            recyclable_var.set(False)

        make_button(btn_frame, "Apply Filters",
                    apply_filters, width=160, height=40).pack(side="left", padx=8)
        make_button(btn_frame, "Clear Filters",
                    reset_filters, width=160, height=40,
                    color=COLORS["secondary"]).pack(side="right", padx=8)

    def _filter_category(self, cat: str):
        self._current_category = cat
        self.navigate("products")

    # ── Orders page ─────────────────────────────────────
    def _show_orders(self, parent):
        user = AuthController.current_user()
        orders = OrderController.get_user_orders(user["id"])
        active_orders = [
            o for o in orders
            if o["status"] in ("Pending", "Accepted", "Processing", "Shipped")
        ]
        OrderListView(parent, active_orders)

    def _show_purchase_history(self, parent):
        user = AuthController.current_user()
        purchase_history = OrderController.get_user_orders_by_type(
            user["id"], "purchase", "Delivered"
        )

        header = make_card(parent)
        header.pack(fill="x", padx=20, pady=(20, 10))
        hdr_row = ctk.CTkFrame(header, fg_color="transparent")
        hdr_row.pack(fill="x", padx=20, pady=12)
        make_label(hdr_row, "Purchase History", 24, bold=True,
                   color=COLORS["text_dark"]).pack(side="left")
        make_button(
            hdr_row, "+ Reverse Request",
            lambda: self.navigate("reverse_request"),
            width=160, height=38,
            color=COLORS["success"],
            hover=COLORS["primary"],
        ).pack(side="right")

        # Create a container for the order list to prevent OrderListView from clearing the header
        list_container = ctk.CTkFrame(parent, fg_color="transparent")
        list_container.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        OrderListView(
            list_container,
            purchase_history,
            title="",  # Don't show title since we have our own header
            on_reverse=self._handle_reverse,
        )

    # ── Rewards page ────────────────────────────────────
    def _show_rewards(self, parent):
        for w in parent.winfo_children():
            w.destroy()

        user = AuthController.current_user()
        rewards = RewardController.user_rewards(user["id"])
        total_points = RewardController.total_points(user["id"])
        points_by_action = RewardController.points_by_action(user["id"])
        recent_history = RewardController.recent_history(user["id"], 5)

        # Calculate current tier based on total points
        tier_data = [
            {"min": 0, "max": 4999, "icon": "🌱", "name": "Seedling", "color": "#76D10C", "msg": "Welcome, new eco-warrior!"},
            {"min": 5000, "max": 19999, "icon": "🌿", "name": "Sprout", "color": "#10B981", "msg": "You're growing your eco impact!"},
            {"min": 20000, "max": 34999, "icon": "🌳", "name": "Sapling", "color": "#059669", "msg": "Your sustainability journey is blooming!"},
            {"min": 35000, "max": 49999, "icon": "🌲", "name": "Tree", "color": "#047857", "msg": "You're making a real impact!"},
            {"min": 50000, "max": float('inf'), "icon": "🌲🌲", "name": "Forest Guardian", "color": "#065f46", "msg": "You're a sustainability champion!"},
        ]

        current_tier = None
        for tier in tier_data:
            if tier["min"] <= total_points <= tier["max"]:
                current_tier = tier
                break

        page = ctk.CTkScrollableFrame(
            parent, fg_color="#F9FAFB")
        page.pack(fill="both", expand=True)

        # Header & Intro Section
        header_card = make_card(page, fg_color="white", corner_radius=20,
                               border_width=1, border_color="#E5E7EB")
        header_card.pack(fill="x", padx=20, pady=(20, 10))

        header_frame = ctk.CTkFrame(header_card, fg_color="white")
        header_frame.pack(fill="x", pady=20, padx=20)
        make_label(header_frame, "Eco Rewards", 28, bold=True,
                   color=COLORS["text_dark"]).pack(anchor="w")
        make_label(header_frame, "Track your eco-points and sustainability milestones.",
                   14, color=COLORS["text_muted"]).pack(anchor="w", pady=(4, 0))

        # Current Level & Point-Earning Cards
        level_section = ctk.CTkFrame(page, fg_color="#F9FAFB")
        level_section.pack(fill="x", padx=20, pady=(0, 18))

        # Level Card - Dynamic tier display
        level_card = make_card(level_section, fg_color=current_tier["color"], corner_radius=16)
        level_card.pack(fill="x", pady=(0, 18))

        level_content = ctk.CTkFrame(level_card, fg_color=current_tier["color"])
        level_content.pack(fill="x", padx=20, pady=20)

        level_header = ctk.CTkFrame(level_content, fg_color=current_tier["color"])
        level_header.pack(fill="x")
        make_label(level_header, current_tier["icon"], 32).pack(side="left", padx=(0, 12))
        level_info = ctk.CTkFrame(level_header, fg_color=current_tier["color"])
        level_info.pack(side="left")
        make_label(level_info, current_tier["name"], 20, bold=True, color="white").pack(anchor="w")
        make_label(level_info, current_tier["msg"], 12, color="white").pack(anchor="w")

        # Progress Bar - Calculate progress within current tier
        progress_frame = ctk.CTkFrame(level_content, fg_color=current_tier["color"])
        progress_frame.pack(fill="x", pady=(16, 8))
        progress_text = ctk.CTkFrame(progress_frame, fg_color=current_tier["color"])
        progress_text.pack(fill="x")
        
        current_pts = total_points - current_tier["min"]
        tier_range = current_tier["max"] - current_tier["min"] + 1
        progress_ratio = min(current_pts / tier_range, 1.0)
        
        make_label(progress_text, f"{total_points} pts", 12, color="white").pack(side="left")
        next_tier_start = current_tier["max"] + 1
        make_label(progress_text, f"Next: {next_tier_start} pts", 12, color="white").pack(side="right")

        progress_bar = ctk.CTkProgressBar(
            progress_frame, width=400, height=8,
            fg_color="white", progress_color="white")
        progress_bar.pack(pady=(4, 0))
        progress_bar.set(progress_ratio)

        pts_to_next = next_tier_start - total_points
        make_label(level_content, f"{pts_to_next} more points to reach {tier_data[tier_data.index(current_tier) + 1 if tier_data.index(current_tier) < len(tier_data) - 1 else -1]['name']}", 12,
                   color="white").pack(anchor="w", pady=(8, 0))

        # Point-Earning Cards - Single row layout
        earning_cards = ctk.CTkFrame(level_section, fg_color="#F9FAFB")
        earning_cards.pack(fill="x", padx=0)

        def make_earning_card(icon, title, points_range, description, icon_color, action_key):
            card = make_card(earning_cards, fg_color="white", corner_radius=12,
                           border_width=1, border_color="#E5E7EB")
            card.pack(side="left", expand=True, fill="both", padx=4, pady=(0, 12))

            card_content = ctk.CTkFrame(card, fg_color="white")
            card_content.pack(fill="both", expand=True, padx=16, pady=16)

            icon_frame = ctk.CTkFrame(card_content, fg_color=icon_color,
                                    width=48, height=48, corner_radius=24)
            icon_frame.pack(pady=(0, 8))
            icon_frame.pack_propagate(False)
            make_label(icon_frame, icon, 20, color="white").pack(expand=True)

            # Show earned points for this action
            earned_points = points_by_action.get(action_key, 0)
            make_label(card_content, f"+{earned_points} pts", 16, bold=True,
                       color=COLORS["text_dark"]).pack(pady=(0, 2))
            make_label(card_content, description, 12,
                       color=COLORS["text_muted"]).pack()

        # Create all 4 cards in a single row
        make_earning_card("🛒", "Purchase", "+8 - 30", "Purchase an eco product", "#3B82F6", "purchase")
        make_earning_card("🔧", "Repair", "+50 - 100", "Request a repair", "#F59E0B", "repair")
        make_earning_card("♻️", "Recycle", "+30 - 150", "Recycle an item", "#10B981", "recycle")
        make_earning_card("🎁", "Donation", "+25 - 120", "Donate an item", "#EF4444", "donate")

        # Rewards Tier Section
        tier_section = ctk.CTkFrame(page, fg_color="#F9FAFB")
        tier_section.pack(fill="x", padx=20, pady=(0, 18))

        make_label(tier_section, "Rewards Tiers", 18, bold=True,
                   color=COLORS["text_dark"]).pack(anchor="w", pady=(0, 12))

        # Create responsive horizontal layout container
        tier_container = ctk.CTkFrame(tier_section, fg_color="#F9FAFB")
        tier_container.pack(fill="x")

        # Configure grid layout for 5 equal columns
        for i in range(5):
            tier_container.grid_columnconfigure(i, weight=1, uniform="tier")

        def make_tier_card(icon, name, points, is_current=False, is_unlocked=False, col_index=0):
            # Create card with fixed width using grid
            card = make_card(tier_container, fg_color="white" if not is_current else "#76D10C",
                           corner_radius=12, border_width=2 if is_current else 1,
                           border_color="#76D10C" if is_current else "#E5E7EB")
            card.grid(row=0, column=col_index, padx=4, pady=2, sticky="ew")

            card_content = ctk.CTkFrame(card, fg_color="white" if not is_current else "#76D10C")
            card_content.pack(fill="both", expand=True, padx=12, pady=12)

            # Center the icon
            icon_frame = ctk.CTkFrame(card_content, fg_color="transparent")
            icon_frame.pack(pady=(0, 6))
            make_label(icon_frame, icon, 28).pack()

            # Center the tier name
            name_frame = ctk.CTkFrame(card_content, fg_color="transparent")
            name_frame.pack(pady=(0, 2))
            make_label(name_frame, name, 14, bold=True,
                       color="white" if is_current else COLORS["text_dark"]).pack()

            # Center the points
            points_frame = ctk.CTkFrame(card_content, fg_color="transparent")
            points_frame.pack(pady=(0, 8))
            make_label(points_frame, points, 12,
                       color="#E6F7E6" if is_current else COLORS["text_muted"]).pack()

            # Status badge
            if is_current:
                current_tag = ctk.CTkFrame(card_content, fg_color="#10B981",
                                          corner_radius=8)
                current_tag.pack()
                make_label(current_tag, "Current", 10, bold=True, color="white").pack(padx=8, pady=2)
            elif is_unlocked:
                unlocked_tag = ctk.CTkFrame(card_content, fg_color="#6B7280",
                                           corner_radius=8)
                unlocked_tag.pack()
                make_label(unlocked_tag, "Unlocked", 10, bold=True, color="white").pack(padx=8, pady=2)
            else:
                locked_tag = ctk.CTkFrame(card_content, fg_color="#D1D5DB",
                                         corner_radius=8)
                locked_tag.pack()
                make_label(locked_tag, "Locked", 10, bold=True, color="#6B7280").pack(padx=8, pady=2)

        # Create all 5 tier cards in a single row
        tier_list = [
            ("🌱", "Seedling", "0+ pts", 0),
            ("🌿", "Sprout", "5000+ pts", 5000),
            ("🌳", "Sapling", "20000+ pts", 20000),
            ("🌲", "Tree", "35000+ pts", 35000),
            ("🌲🌲", "Forest Guardian", "50000+ pts", 50000),
        ]
        
        for col_index, (icon, name, points, tier_min) in enumerate(tier_list):
            is_current = (name == current_tier["name"])
            is_unlocked = (total_points >= tier_min) and not is_current
            make_tier_card(icon, name, points, is_current=is_current, is_unlocked=is_unlocked, col_index=col_index)

        # Points by Action & History Section
        action_section = ctk.CTkFrame(page, fg_color="#F9FAFB")
        action_section.pack(fill="x", padx=20, pady=(0, 20))

        action_row = ctk.CTkFrame(action_section, fg_color="#F9FAFB")
        action_row.pack(fill="x")

        # Points by Action Card
        action_card = make_card(action_row, fg_color="white", corner_radius=16,
                              border_width=1, border_color="#E5E7EB")
        action_card.pack(side="left", expand=True, fill="both", padx=(0, 8))

        action_content = ctk.CTkFrame(action_card, fg_color="white")
        action_content.pack(fill="x", padx=20, pady=20)

        make_label(action_content, "Points by Action", 16, bold=True,
                   color=COLORS["text_dark"]).pack(anchor="w", pady=(0, 12))

        # Display points by action dynamically
        action_types = {
            "purchase": ("🛒", "Purchase", "#3B82F6"),
            "repair": ("🔧", "Repair", "#F59E0B"),
            "recycle": ("♻️", "Recycle", "#10B981"),
            "donate": ("🎁", "Donation", "#EF4444")
        }

        for action_key, (icon, name, color) in action_types.items():
            points = points_by_action.get(action_key, 0)
            if points > 0:  # Only show actions with points
                action_item = ctk.CTkFrame(action_content, fg_color="white")
                action_item.pack(fill="x", pady=2)

                action_icon = ctk.CTkFrame(action_item, fg_color=color,
                                         width=40, height=40, corner_radius=20)
                action_icon.pack(side="left")
                action_icon.pack_propagate(False)
                make_label(action_icon, icon, 16, color="white").pack(expand=True)

                action_text = ctk.CTkFrame(action_item, fg_color="white")
                action_text.pack(side="left", padx=(12, 0), fill="x", expand=True)
                make_label(action_text, name, 14, bold=True,
                           color=COLORS["text_dark"]).pack(anchor="w")

                make_label(action_item, f"{points} pts", 14, bold=True,
                           color="#10B981").pack(side="right")

        # Points History Card
        history_card = make_card(action_row, fg_color="white", corner_radius=16,
                               border_width=1, border_color="#E5E7EB")
        history_card.pack(side="right", expand=True, fill="both", padx=(8, 0))

        history_content = ctk.CTkFrame(history_card, fg_color="white")
        history_content.pack(fill="x", padx=20, pady=20)

        history_header = ctk.CTkFrame(history_content, fg_color="white")
        history_header.pack(fill="x", pady=(0, 12))
        make_label(history_header, "Points Usage History", 16, bold=True,
                   color=COLORS["text_dark"]).pack(side="left")

        filter_btn = ctk.CTkButton(
            history_header, text="All", width=60, height=28,
            fg_color="#10B981", hover_color="#059669",
            text_color="white", font=("Segoe UI", 12, "bold"),
            corner_radius=14)
        filter_btn.pack(side="right")

        # History items from database
        for history_item in recent_history:
            item_frame = ctk.CTkFrame(history_content, fg_color="white")
            item_frame.pack(fill="x", pady=2)

            # Get icon based on action type
            action_icons = {
                "purchase": "🛒",
                "repair": "🔧",
                "recycle": "♻️",
                "donate": "🎁"
            }
            action_colors = {
                "purchase": "#3B82F6",
                "repair": "#F59E0B",
                "recycle": "#10B981",
                "donate": "#EF4444"
            }

            icon = action_icons.get(history_item["action"], "🛒")
            color = action_colors.get(history_item["action"], "#3B82F6")

            item_icon = ctk.CTkFrame(item_frame, fg_color=color,
                                   width=32, height=32, corner_radius=16)
            item_icon.pack(side="left")
            item_icon.pack_propagate(False)
            make_label(item_icon, icon, 14, color="white").pack(expand=True)

            item_text = ctk.CTkFrame(item_frame, fg_color="white")
            item_text.pack(side="left", padx=(12, 0), fill="x", expand=True)
            make_label(item_text, history_item["description"], 13, color=COLORS["text_dark"]).pack(anchor="w")
            make_label(item_text, history_item["date"], 11, color=COLORS["text_muted"]).pack(anchor="w")

            make_label(item_frame, history_item["points"], 13, bold=True,
                       color="#10B981").pack(side="right")

    def _show_lifecycle(self, parent):
        for w in parent.winfo_children():
            w.destroy()

        user = AuthController.current_user()
        history = LifecycleController.user_history(user["id"])

        LifecycleView(parent, history)

    # ── Reverse logistics ───────────────────────────────
    def _show_reverse(self, order_type: str, parent):
        for w in parent.winfo_children():
            w.destroy()

        icons = {"recycle": "♻", "repair": "🔧", "donate": "🎁"}
        colors= {"recycle": COLORS["secondary"],
                 "repair" : COLORS["warning"],
                 "donate" : "#EF4444"}

        hero = ctk.CTkFrame(
            parent, fg_color=colors[order_type],
            corner_radius=0)
        hero.pack(fill="x")
        make_label(hero,
                   f"{icons[order_type]}  {order_type.capitalize()} History",
                   26, bold=True, color="white").pack(pady=30)

        user = AuthController.current_user()
        if not user:
            make_label(parent,
                       "Please sign in to view your reverse logistics history.",
                       14, color=COLORS["text_muted"]).pack(pady=60)
            return

        processed_orders = OrderController.get_user_orders_by_type(
            user["id"], order_type, "Delivered"
        )

        history_title = {
            "repair": "Repair History",
            "recycle": "Recycle History",
            "donate": "Donate History",
        }.get(order_type, f"{order_type.capitalize()} History")

        if not processed_orders:
            make_label(parent,
                       f"No {order_type.capitalize()}ed orders yet.",
                       14, color=COLORS["text_muted"]).pack(pady=60)
            return

        OrderListView(parent, processed_orders, title=history_title)

    def _place_reverse(self, product_id: int, order_type: str):
        user = AuthController.current_user()
        if not user:
            self.open_login()
            return
        addresses = UserModel.get_addresses(user["id"])
        product   = ProductController.get_product(product_id)
        if not product:
            return

        top = ctk.CTkToplevel(self)
        top.title(f"{order_type.capitalize()} Request — TerraCart")
        top.geometry("500x400")
        top.configure(fg_color=COLORS["background"])
        top.grab_set()

        scroll = ctk.CTkScrollableFrame(
            top, fg_color=COLORS["background"])
        scroll.pack(fill="both", expand=True, padx=20, pady=20)

        make_label(scroll,
                   f"Request {order_type.capitalize()}: {product['name']}",
                   16, bold=True, color=COLORS["primary"]).pack(pady=(0, 10))

        if not addresses:
            make_label(scroll, "No address found. Please add one first.",
                       12, color=COLORS["danger"]).pack()
            make_button(scroll, "+ Add Address",
                        lambda: AddAddressView(top, user["id"],
                                               on_saved=top.destroy),
                        width=200).pack(pady=8)
            return

        addr_var = tk.IntVar(value=addresses[0]["id"])
        make_label(scroll, "Select Address:", 13, bold=True).pack(anchor="w")
        for addr in addresses:
            ctk.CTkRadioButton(
                scroll,
                text=f"[{addr['label']}] {addr['address_line']}, {addr['city']}",
                variable=addr_var, value=addr["id"],
                font=("Segoe UI", 12),
            ).pack(anchor="w", pady=3)

        err_var = tk.StringVar()
        ctk.CTkLabel(scroll, textvariable=err_var,
                     text_color=COLORS["danger"],
                     font=("Segoe UI", 12)).pack()

        def _submit():
            try:
                oid, _ = OrderController.place(
                    user_id     = user["id"],
                    address_id  = addr_var.get(),
                    cart_items  = [{
                        "product_id": product_id,
                        "quantity"  : 1,
                        "unit_price": 0,
                    }],
                    order_type  = order_type,
                    payment_method="Free",
                    note=f"User-initiated {order_type} request",
                )

                # Add lifecycle entry for the reverse action
                lifecycle_status = {
                    "repair": "Repairing",
                    "recycle": "Recycled",
                    "donate": "Reused",
                }.get(order_type, "Disposed")

                LifecycleController.record(
                    product_id, lifecycle_status,
                    order_id=oid,
                    user_id=user["id"],
                    note=f"Reverse logistics request: {order_type.capitalize()}"
                )

                points_earned = ECO_POINTS.get(order_type, 0)
                if points_earned > 0:
                    RewardController.add_transaction(
                        user["id"], order_type, points_earned,
                        oid, f"{order_type.capitalize()} request for {product['name']}"
                    )

                AuthController.refresh()
                self.dashboard.update_topbar(AuthController.current_user())
                self.update_dashboard()
                messagebox.showinfo(
                    "Request Submitted",
                    f"Your {order_type} request (Order #{oid}) "
                    f"has been submitted!\n"
                    f"You earned {points_earned} eco-points!",
                    parent=top,
                )
                top.destroy()
            except Exception as e:
                err_var.set(str(e))

        make_button(scroll, f"Submit {order_type.capitalize()} Request",
                    _submit, width=400, height=44).pack(pady=12)

    # ── Profile ─────────────────────────────────────────
    def main_navigation_handler(self, page: str):
        """Central navigation handler for view transitions."""
        self.navigate(page)

    def _show_profile(self, parent):
        user = AuthController.current_user()
        ProfileView(
            parent,
            user,
            on_update=lambda: (
                AuthController.refresh(),
                self.navigate("profile"),
            ),
            on_navigate=self.main_navigation_handler,
        )

    # ── Admin ────────────────────────────────────────────
    def _show_admin(self, parent):
        if not AuthController.is_admin():
            messagebox.showwarning(
                "Access Denied",
                "Admin access required.",
                parent=self,
            )
            return
        from views.admin_panel import AdminPanelView
        AdminPanelView(parent, app_ref=self)

    # ── Search ───────────────────────────────────────────
    def do_search(self):
        self._current_search   = self.dashboard.search_var.get().strip()
        self._current_category = "All"
        self.navigate("products")

    # ── Cart ─────────────────────────────────────────────
    def add_to_cart(self, product_id: int):
        product = ProductController.get_product(product_id)
        if not product:
            return
        if product.get("stock", 0) < 1:
            messagebox.showwarning(
                "Out of Stock",
                f"'{product['name']}' is out of stock.",
                parent=self,
            )
            return
        if product_id in self._cart:
            self._cart[product_id]["quantity"] += 1
        else:
            self._cart[product_id] = {
                "product_id": product_id,
                "name"      : product["name"],
                "unit_price": float(product["price"]),
                "quantity"  : 1,
            }
        self.dashboard.update_cart_btn(len(self._cart))
        messagebox.showinfo(
            "Cart",
            f"'{product['name']}' added to cart! 🛒",
            parent=self,
        )

    def open_cart(self):
        self.navigate("cart")

    def _show_cart(self, parent):
        CartView(
            parent,
            cart_items = list(self._cart.values()),
            on_checkout= lambda: self.navigate("checkout"),
            on_remove  = self._remove_from_cart,
            on_update_qty=self._update_qty,
        )

    def _remove_from_cart(self, product_id: int):
        self._cart.pop(product_id, None)
        self.dashboard.update_cart_btn(len(self._cart))

    def _update_qty(self, product_id: int, qty: int):
        if product_id in self._cart:
            self._cart[product_id]["quantity"] = qty

    def open_wishlist(self):
        self.navigate("wishlist")

    def _get_wishlist_products(self):
        """Fetch user's wishlist products from database."""
        user = AuthController.current_user()
        if not user:
            return []
        try:
            result = execute_query(
                """SELECT p.* FROM products p
                   INNER JOIN wishlist w ON p.id = w.product_id
                   WHERE w.user_id = %s
                   ORDER BY w.added_at DESC""",
                (user["id"],),
                fetch=True
            )
            return result if result else []
        except Exception as e:
            logger.error(f"Error fetching wishlist: {e}")
            return []

    def _show_wishlist(self, parent):
        wishlist_products = self._get_wishlist_products()
        WishlistView(
            parent,
            products=wishlist_products,
            on_click=self.open_product_detail,
            on_cart=self.add_to_cart,
            on_remove=self._remove_from_wishlist,
        )

    def _remove_from_wishlist(self, product_id: int):
        user = AuthController.current_user()
        if not user:
            return
        try:
            execute_query(
                "DELETE FROM wishlist WHERE user_id = %s AND product_id = %s",
                (user["id"], product_id),
            )
            messagebox.showinfo("Wishlist", "Removed from wishlist", parent=self)
            self.navigate("wishlist")
        except Exception as e:
            logger.error(f"Error removing from wishlist: {e}")
            messagebox.showerror("Error", "Could not remove from wishlist", parent=self)

    def _show_checkout(self, parent):
        user = AuthController.current_user()
        addresses = UserModel.get_addresses(user["id"])
        
        CheckoutView(
            parent,
            cart_items   = list(self._cart.values()),
            addresses    = addresses,
            user_points  = user["eco_points"],
            on_place_order=self._place_order,
            on_add_address=lambda: self.navigate("add_address"),
            on_back=lambda: self.navigate("cart"),
        )

    def _show_add_address(self, parent):
        user = AuthController.current_user()
        AddAddressView(
            parent,
            user_id = user["id"],
            on_saved = lambda: self.navigate("checkout"),
        )

    def _show_login(self):
        from views.login_view import LoginView
        self._auth_frame = LoginView(self, on_success=self._on_login)

    def _show_register(self):
        from views.login_view import RegisterView
        self._auth_frame = RegisterView(self, on_success=self._on_login)

    def _show_product_detail(self, parent):
        if not self._current_product_id:
            make_label(parent, "Product not found", 16, color=COLORS["danger"]).pack(pady=40)
            return
        product   = ProductController.get_product(int(self._current_product_id))
        lifecycle = LifecycleController.product_history(int(self._current_product_id))
        if not product:
            make_label(parent, f"Product with ID {self._current_product_id} not found", 16, color=COLORS["danger"]).pack(pady=40)
            return
        ProductDetailView(
            parent, product,
            on_cart   = self.add_to_cart,
            on_repair = lambda pid: self._handle_reverse(pid, "repair"),
            on_recycle= lambda pid: self._handle_reverse(pid, "recycle"),
            on_donate = lambda pid: self._handle_reverse(pid, "donate"),
            lifecycle_history=lifecycle,
            on_back=lambda: self.navigate("products"),
            on_wish=self._add_to_wishlist,
        )

    def _place_order(self, address_id: int,
                     payment_method: str, note: str,
                     redeem_points: bool = False):
        user = AuthController.current_user()
        try:
            oid, earned_pts = OrderController.place(
                user_id       = user["id"],
                address_id    = address_id,
                cart_items    = list(self._cart.values()),
                order_type    = "purchase",
                payment_method= payment_method,
                note          = note,
                redeem_points = redeem_points,
            )

            self._cart.clear()
            self.dashboard.update_cart_btn(0)
            AuthController.refresh()
            self.dashboard.update_topbar(AuthController.current_user())
            message = (
                f"Your order #{oid} has been placed successfully!\n"
                f"Eco-points will be awarded when the order is confirmed by admin."
            )
            if redeem_points:
                message = (
                    f"Your order #{oid} has been placed successfully!\n"
                    f"You redeemed {ECO_REDEEM['threshold']} eco-points for a {fmt_price(ECO_REDEEM['discount'])} discount.\n"
                    f"Eco-points will be awarded when the order is confirmed by admin."
                )
            messagebox.showinfo(
                "Order Placed! 🎉",
                message,
                parent=self,
            )
            self.navigate("orders")
        except Exception as e:
            messagebox.showerror("Order Failed", str(e), parent=self)

    # ── Product Detail ───────────────────────────────────
    def open_product_detail(self, product_id: int):
        self._current_product_id = int(product_id)
        self.navigate("product_detail")

    def _handle_reverse(self, product_id: int, order_type: str):
        user = AuthController.current_user()
        if not user:
            self.open_login()
            return
        self._place_reverse(product_id, order_type)

    def _add_to_wishlist(self, product_id: int):
        user = AuthController.current_user()
        if not user:
            self.open_login()
            return
        try:
            # Check if already in wishlist
            existing = execute_query(
                "SELECT id FROM wishlist WHERE user_id = %s AND product_id = %s",
                (user["id"], product_id),
                fetch=True
            )
            if existing:
                # Remove
                execute_query(
                    "DELETE FROM wishlist WHERE user_id = %s AND product_id = %s",
                    (user["id"], product_id),
                )
                messagebox.showinfo("Wishlist",
                                    "Removed from wishlist", parent=self)
            else:
                # Add
                execute_query(
                    "INSERT INTO wishlist (user_id, product_id) VALUES (%s,%s)",
                    (user["id"], product_id),
                )
                messagebox.showinfo("Wishlist",
                                    "Added to wishlist ♡", parent=self)
        except Exception as e:
            logger.error(f"Wishlist error: {e}")

    # ── Auth helpers ─────────────────────────────────────
    def open_login(self):
        self.navigate("login")

    def _on_login(self, user: dict):
        self.dashboard.update_topbar(user)
        if user.get("role") == "admin":
            self.dashboard.show_admin_btn()
        else:
            self.dashboard.hide_admin_btn()
        self.navigate("home")

    def logout(self):
        AuthController.logout()
        self.dashboard.update_topbar(None)
        self.dashboard.hide_admin_btn()
        self._cart.clear()
        self.dashboard.update_cart_btn(0)
        self.navigate("home")

    def _require_login(self, action):
        if AuthController.current_user():
            action()
        else:
            messagebox.showinfo(
                "Login Required",
                "Please sign in to continue.",
                parent=self,
            )
            self.open_login()


# ── Entry point ─────────────────────────────────────────
if __name__ == "__main__":
    app = TerraCartApp()
    app.mainloop()
