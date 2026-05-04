import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
from config import COLORS, PRODUCT_CATEGORIES, ORDER_STATUS
from views.base_window import make_label, make_button, make_card, SingleModal, NamedModal
from utils.formatters import fmt_price, fmt_date
from controllers.product_controller import ProductController


class AdminPanelView(ctk.CTkFrame):
    def __init__(self, parent, app_ref):
        super().__init__(parent, fg_color=COLORS["background"])
        self.pack(fill="both", expand=True)
        self.app = app_ref
        self.expanded_order_id = None  # Track which order details are expanded
        self._build()

    def _build(self):
        # Header
        hdr = ctk.CTkFrame(self, fg_color=COLORS["sidebar"],
                            height=52, corner_radius=0)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        make_label(hdr, "⚙️  TerraCart Admin Panel",
                   18, bold=True,
                   color=COLORS["text_light"]).pack(
            side="left", padx=20, pady=10)
        make_button(hdr, "✕ Close",
                    lambda: self.app.navigate("home"), width=80, height=34,
                    color=COLORS["danger"]).pack(
            side="right", padx=10)

        # Tab bar
        tab_bar = ctk.CTkFrame(self, fg_color=COLORS["primary"],
                               height=44, corner_radius=0)
        tab_bar.pack(fill="x")
        tab_bar.pack_propagate(False)

        self.tab_content = ctk.CTkScrollableFrame(
            self, fg_color=COLORS["background"],
            corner_radius=0,
        )
        self.tab_content.pack(fill="both", expand=True)

        tabs = [
            ("📊 Dashboard",  self._show_dashboard),
            ("📦 Products",   self._show_products),
            ("🧾 Orders",     self._show_orders),
            ("👥 Users",      self._show_users),
        ]
        for text, cmd in tabs:
            ctk.CTkButton(
                tab_bar, text=text,
                command=cmd,
                fg_color="transparent",
                hover_color=COLORS["primary"],
                text_color=COLORS["text_light"],
                font=("Segoe UI", 13, "bold"),
                height=44, corner_radius=0,
            ).pack(side="left", padx=2)

        self._show_dashboard()

    def _clear(self):
        for w in self.tab_content.winfo_children():
            w.destroy()

    # ── Dashboard ────────────────────────────────────────
    def _show_dashboard(self):
        self._clear()
        from controllers.order_controller import OrderController
        stats = OrderController.stats()

        make_label(self.tab_content,
                   "Dashboard Overview", 18, bold=True,
                   color=COLORS["primary"]).pack(
            anchor="w", padx=0, pady=(16, 12))

        cards_row = ctk.CTkFrame(
            self.tab_content, fg_color="transparent")
        cards_row.pack(fill="x", padx=0, pady=(0, 16))

        stat_cards = [
            ("Total Orders",    stats.get("total", 0),     COLORS["primary"]),
            ("Pending",         stats.get("pending", 0),   COLORS["warning"]),
            ("Delivered",       stats.get("delivered", 0), COLORS["success"]),
            ("Cancelled",       stats.get("cancelled", 0), COLORS["danger"]),
            ("Revenue",         fmt_price(stats.get("revenue", 0)), "#6366F1"),
        ]
        for title, val, color in stat_cards:
            box = ctk.CTkFrame(
                cards_row, fg_color=color,
                corner_radius=12, width=170, height=90)
            box.pack(side="left", padx=6)
            box.pack_propagate(False)
            make_label(box, str(val), 24, bold=True,
                       color="white").place(relx=0.5, rely=0.38,
                                            anchor="center")
            make_label(box, title, 12,
                       color="white").place(relx=0.5, rely=0.72,
                                            anchor="center")

    # ── Products ─────────────────────────────────────────
    def _show_products(self):
        self._clear()
        from controllers.product_controller import ProductController

        hdr = ctk.CTkFrame(self.tab_content, fg_color="transparent")
        hdr.pack(fill="x", padx=0, pady=(16, 8))
        make_label(hdr, "Product Management", 18, bold=True,
                   color=COLORS["primary"]).pack(side="left")
        make_button(hdr, "+ Add Product",
                    lambda: AddProductDialog(self.tab_content,
                                             on_save=self._show_products),
                    width=140, height=36,
                    color=COLORS["secondary"],
                    ).pack(side="right")

        products = ProductController.list_products(limit=200)
        if not products:
            make_label(self.tab_content,
                       "No products found.", 14,
                       color=COLORS["text_muted"]).pack(pady=60)
            return

        # Table header
        self._table_header(
            self.tab_content,
            ["ID", "Name", "Category", "Price",
             "Stock", "Repair", "Recycle", "Status", "Actions"],
        )
        for p in products:
            self._product_row(p)

    def _product_row(self, p):
        from controllers.product_controller import ProductController
        row = ctk.CTkFrame(self.tab_content,
                           fg_color=COLORS["card"],
                           corner_radius=6,
                           border_width=1,
                           border_color=COLORS["border"])
        row.pack(fill="x", padx=0, pady=2)

        cells = [
            str(p["id"]),
            p["name"][:28],
            p.get("category", ""),
            fmt_price(p["price"]),
            str(p["stock"]),
            "✓" if p.get("is_repairable") else "✗",
            "✓" if p.get("is_recyclable") else "✗",
            "Active" if p.get("is_active") else "Inactive",
        ]
        for cell in cells:
            ctk.CTkLabel(
                row, text=cell,
                font=("Segoe UI", 12),
                text_color=COLORS["text_dark"],
                width=88,
            ).pack(side="left", padx=4, pady=6)

        make_button(
            row, "Edit",
            lambda pid=p["id"]: EditProductDialog(
                self.tab_content, pid, on_save=self._show_products
            ),
            width=60, height=28,
            color=COLORS["secondary"],
        ).pack(side="right", padx=2)
        make_button(
            row, "Del",
            lambda pid=p["id"]: self._del_product(pid),
            width=50, height=28,
            color=COLORS["danger"],
        ).pack(side="right", padx=2)

    def _del_product(self, pid):
        from controllers.product_controller import ProductController
        from tkinter import messagebox
        if messagebox.askyesno("Confirm", "Deactivate this product?",
                               parent=self):
            ProductController.delete_product(pid)
            self._show_products()

    # ── Orders ───────────────────────────────────────────
    def _show_orders(self):
        self._clear()
        from controllers.order_controller import OrderController

        make_label(self.tab_content,
                   "Order Management", 18, bold=True,
                   color=COLORS["primary"]).pack(
            anchor="w", padx=20, pady=(16, 8))

        orders = OrderController.get_all_orders()
        if not orders:
            make_label(self.tab_content,
                       "No orders found.", 14,
                       color=COLORS["text_muted"]).pack(pady=60)
            return

        self._table_header(
            self.tab_content,
            ["ID", "Customer", "Type", "Total", "Status", "Date", "Actions"],
        )
        for o in orders:
            self._order_row(o)

    def _order_row(self, o):
        from controllers.order_controller import OrderController

        row = ctk.CTkFrame(self.tab_content,
                           fg_color=COLORS["card"],
                           corner_radius=6,
                           border_width=1,
                           border_color=COLORS["border"])
        row.pack(fill="x", padx=0, pady=2)

        # Main order info
        info_frame = ctk.CTkFrame(row, fg_color="transparent")
        info_frame.pack(fill="x", padx=6, pady=6)

        cells = [
            f"#{o['id']}",
            (o.get("full_name") or "")[:20],
            o["order_type"].capitalize(),
            fmt_price(o["total_amount"]),
            o["status"],
            str(o["created_at"])[:10],
        ]
        for cell in cells:
            ctk.CTkLabel(
                info_frame, text=cell,
                font=("Segoe UI", 12),
                text_color=COLORS["text_dark"],
                width=100,  # Match header width
            ).pack(side="left", padx=4, pady=6)

        # Action buttons
        actions_frame = ctk.CTkFrame(row, fg_color="transparent")
        actions_frame.pack(side="right", padx=6)

        # View Details button
        make_button(
            actions_frame,
            "Hide Details" if self.expanded_order_id == o["id"] else "View Details",
            lambda oid=o["id"]: self._toggle_order_detail(oid),
            width=100, height=28,
            color=COLORS["secondary"],
        ).pack(side="left", padx=2)

        # Status dropdown
        status_var = tk.StringVar(value=o["status"])
        ctk.CTkOptionMenu(
            actions_frame,
            values=list(ORDER_STATUS.values()),
            variable=status_var,
            command=lambda v, oid=o["id"]: self._change_order_status(oid, v),
            width=120, height=28,
            fg_color=COLORS["primary"],
        ).pack(side="left", padx=2)

        # Show order details if expanded
        if self.expanded_order_id == o["id"]:
            self._show_order_details(row, o)

    def _toggle_order_detail(self, order_id: int):
        """Toggle the expanded state of order details."""
        if self.expanded_order_id == order_id:
            self.expanded_order_id = None
        else:
            self.expanded_order_id = order_id
        self._show_orders()

    def _change_order_status(self, order_id: int, status: str):
        from controllers.order_controller import OrderController

        points_awarded = OrderController.admin_update_status(order_id, status)
        if points_awarded:
            messagebox.showinfo(
                "Eco Points Awarded",
                f"Eco points have been awarded to the customer: +{points_awarded} pts.",
                parent=self,
            )
        self._show_orders()

    def _show_order_details(self, parent, order):
        """Show detailed order information including items."""
        from controllers.order_controller import OrderController
        from utils.formatters import fmt_price

        # Order details card
        detail_card = ctk.CTkFrame(
            parent, fg_color=COLORS["background"],
            corner_radius=8, border_width=1,
            border_color=COLORS["border"]
        )
        detail_card.pack(fill="x", padx=12, pady=(0, 8))

        # Order header info
        header = ctk.CTkFrame(detail_card, fg_color="transparent")
        header.pack(fill="x", padx=16, pady=12)

        make_label(header, "Order Details", 14, bold=True,
                   color=COLORS["primary"]).pack(anchor="w", pady=(0, 8))

        # Customer and address info
        info_grid = ctk.CTkFrame(header, fg_color="transparent")
        info_grid.pack(fill="x", pady=(0, 8))

        make_label(info_grid, f"Customer: {order.get('full_name', 'N/A')}",
                   12, color=COLORS["text_dark"]).pack(anchor="w")
        make_label(info_grid, f"Email: {order.get('email', 'N/A')}",
                   12, color=COLORS["text_dark"]).pack(anchor="w")
        make_label(info_grid, f"Address: {order.get('address_line', 'N/A')}, {order.get('city', '')}",
                   12, color=COLORS["text_dark"]).pack(anchor="w")

        # Payment and note info
        if order.get('payment_method') or order.get('note'):
            payment_frame = ctk.CTkFrame(header, fg_color="transparent")
            payment_frame.pack(fill="x", pady=(8, 0))

            if order.get('payment_method'):
                make_label(payment_frame, f"Payment: {order['payment_method']}",
                           12, color=COLORS["text_dark"]).pack(anchor="w")
            if order.get('note'):
                make_label(payment_frame, f"Note: {order['note']}",
                           12, color=COLORS["text_dark"]).pack(anchor="w")

        # Order items
        items = OrderController.get_order_items(order["id"])
        if items:
            make_label(detail_card, "Order Items", 13, bold=True).pack(
                anchor="w", padx=16, pady=(12, 8))

            for item in items:
                item_row = ctk.CTkFrame(detail_card, fg_color=COLORS["card"],
                                       corner_radius=6)
                item_row.pack(fill="x", padx=16, pady=4)

                # Product info
                product_info = ctk.CTkFrame(item_row, fg_color="transparent")
                product_info.pack(side="left", fill="x", expand=True, padx=12, pady=8)

                make_label(product_info, item["name"], 12, bold=True,
                           color=COLORS["text_dark"]).pack(anchor="w")

                # Get product description if available
                product = ProductController.get_product(item["product_id"])
                if product and product.get("description"):
                    make_label(product_info, product["description"][:100] + "..." if len(product["description"]) > 100 else product["description"],
                               11, color=COLORS["text_muted"]).pack(anchor="w")

                make_label(product_info, f"Category: {item.get('category', 'N/A')}",
                           11, color=COLORS["text_muted"]).pack(anchor="w")

                # Quantity and price
                price_info = ctk.CTkFrame(item_row, fg_color="transparent")
                price_info.pack(side="right", padx=12, pady=8)

                make_label(price_info, f"Qty: {item['quantity']}", 12,
                           color=COLORS["text_dark"]).pack(anchor="e")
                make_label(price_info, f"Unit: {fmt_price(item['unit_price'])}", 12,
                           color=COLORS["primary"]).pack(anchor="e")
                make_label(price_info, f"Total: {fmt_price(item['quantity'] * item['unit_price'])}", 12, bold=True,
                           color=COLORS["success"]).pack(anchor="e")

    # ── Users ────────────────────────────────────────────
    def _show_users(self):
        self._clear()
        from models.user_model import UserModel

        make_label(self.tab_content,
                   "User Management", 18, bold=True,
                   color=COLORS["primary"]).pack(
            anchor="w", padx=20, pady=(16, 8))

        users = UserModel.all_users()
        self._table_header(
            self.tab_content,
            ["ID", "Name", "Email", "Phone",
             "Role", "Eco Points", "Active", "Joined"],
        )
        for u in users:
            row = ctk.CTkFrame(self.tab_content,
                               fg_color=COLORS["card"],
                               corner_radius=6,
                               border_width=1,
                               border_color=COLORS["border"])
            row.pack(fill="x", padx=0, pady=2)
            cells = [
                str(u["id"]),
                (u["full_name"] or "")[:18],
                (u["email"] or "")[:22],
                u.get("phone", "")[:14],
                u["role"],
                str(u["eco_points"]),
                "✓" if u["is_active"] else "✗",
                str(u["created_at"])[:10],
            ]
            for cell in cells:
                ctk.CTkLabel(
                    row, text=cell,
                    font=("Segoe UI", 12),
                    text_color=COLORS["text_dark"],
                    width=100,
                ).pack(side="left", padx=4, pady=6)

    # ── Helpers ──────────────────────────────────────────
    @staticmethod
    def _table_header(parent, columns: list):
        hdr = ctk.CTkFrame(parent,
                           fg_color=COLORS["primary"],
                           corner_radius=6)
        hdr.pack(fill="x", padx=0, pady=(0, 2))
        for i, col in enumerate(columns):
            # Actions column gets more width
            width = 140 if col == "Actions" else 100
            ctk.CTkLabel(
                hdr, text=col,
                font=("Segoe UI", 12, "bold"),
                text_color="white",
                width=width,
            ).pack(side="left", padx=4, pady=6)


# ── Add / Edit Product Dialogs ───────────────────────────

class AddProductDialog(ctk.CTkFrame):
    def __init__(self, parent, on_save):
        super().__init__(parent, fg_color=COLORS["background"])
        self.pack(fill="both", expand=True)
        self.on_save = on_save
        self._build()

    def _build(self):
        scroll = ctk.CTkScrollableFrame(
            self, fg_color=COLORS["background"])
        scroll.pack(fill="both", expand=True, padx=0, pady=0)

        make_label(scroll, "Add New Product",
                   18, bold=True,
                   color=COLORS["primary"]).pack(pady=(0, 16))

        self.vars: dict[str, tk.Variable] = {}

        text_fields = [
            ("name",        "Product Name",   "Name"),
            ("description", "Description",    "Describe the product"),
            ("price",       "Price (৳)",      "0.00"),
            ("stock",       "Stock Quantity", "0"),
            ("image_url",   "Image URL",      "https://..."),
        ]
        for key, label, ph in text_fields:
            make_label(scroll, label, 12,
                       color=COLORS["text_muted"]).pack(anchor="w")
            var = tk.StringVar()
            ctk.CTkEntry(scroll, textvariable=var,
                         placeholder_text=ph,
                         width=400, height=38,
                         font=("Segoe UI", 13),
                         border_color=COLORS["secondary"]).pack(
                pady=(2, 10))
            self.vars[key] = var

        # Category
        make_label(scroll, "Category", 12,
                   color=COLORS["text_muted"]).pack(anchor="w")
        cat_var = tk.StringVar(value=PRODUCT_CATEGORIES[0])
        ctk.CTkOptionMenu(
            scroll, values=PRODUCT_CATEGORIES,
            variable=cat_var, width=400,
        ).pack(pady=(2, 10))
        self.vars["category"] = cat_var

        # Checkboxes
        self.repair_var  = tk.BooleanVar()
        self.recycle_var = tk.BooleanVar()
        ctk.CTkCheckBox(
            scroll, text="Is Repairable",
            variable=self.repair_var,
        ).pack(anchor="w", pady=4)
        ctk.CTkCheckBox(
            scroll, text="Is Recyclable",
            variable=self.recycle_var,
        ).pack(anchor="w", pady=4)

        self.err_var = tk.StringVar()
        ctk.CTkLabel(scroll, textvariable=self.err_var,
                     text_color=COLORS["danger"],
                     font=("Segoe UI", 12)).pack()

        make_button(scroll, "Save Product",
                    self._save, width=400, height=44).pack(pady=12)

    def _save(self):
        from controllers.product_controller import ProductController
        try:
            ProductController.add_product(
                name         = self.vars["name"].get(),
                description  = self.vars["description"].get(),
                price        = self.vars["price"].get(),
                stock        = self.vars["stock"].get(),
                category     = self.vars["category"].get(),
                image_url    = self.vars["image_url"].get(),
                is_repairable= self.repair_var.get(),
                is_recyclable= self.recycle_var.get(),
            )
            self.on_save()
            self.destroy()
        except Exception as e:
            self.err_var.set(str(e))


class EditProductDialog(ctk.CTkFrame):
    def __init__(self, parent, product_id: int, on_save):
        super().__init__(parent, fg_color=COLORS["background"])
        self.pack(fill="both", expand=True)
        self.product_id = product_id
        self.on_save    = on_save

        from models.product_model import ProductModel
        self.product = ProductModel.find_by_id(product_id)
        self._build()

    def _build(self):
        scroll = ctk.CTkScrollableFrame(
            self, fg_color=COLORS["background"])
        scroll.pack(fill="both", expand=True, padx=0, pady=0)

        p = self.product
        make_label(scroll, f"Edit: {p['name']}",
                   16, bold=True,
                   color=COLORS["primary"]).pack(pady=(0, 12))

        self.vars: dict[str, tk.Variable] = {}
        text_fields = [
            ("name",        "Name",           p["name"]),
            ("description", "Description",    p.get("description", "")),
            ("price",       "Price (৳)",      str(p["price"])),
            ("stock",       "Stock",          str(p["stock"])),
        ]
        for key, label, default in text_fields:
            make_label(scroll, label, 12,
                       color=COLORS["text_muted"]).pack(anchor="w")
            var = tk.StringVar(value=default)
            ctk.CTkEntry(scroll, textvariable=var,
                         width=400, height=38,
                         font=("Segoe UI", 13),
                         border_color=COLORS["secondary"]).pack(
                pady=(2, 10))
            self.vars[key] = var

        self.repair_var  = tk.BooleanVar(value=bool(p.get("is_repairable")))
        self.recycle_var = tk.BooleanVar(value=bool(p.get("is_recyclable")))
        self.active_var  = tk.BooleanVar(value=bool(p.get("is_active", 1)))
        ctk.CTkCheckBox(scroll, text="Repairable",
                        variable=self.repair_var).pack(anchor="w", pady=3)
        ctk.CTkCheckBox(scroll, text="Recyclable",
                        variable=self.recycle_var).pack(anchor="w", pady=3)
        ctk.CTkCheckBox(scroll, text="Active",
                        variable=self.active_var).pack(anchor="w", pady=3)

        self.err_var = tk.StringVar()
        ctk.CTkLabel(scroll, textvariable=self.err_var,
                     text_color=COLORS["danger"],
                     font=("Segoe UI", 12)).pack()

        make_button(scroll, "Update Product",
                    self._save, width=400, height=44).pack(pady=12)

    def _save(self):
        from controllers.product_controller import ProductController
        try:
            ProductController.update_product(
                self.product_id,
                name         = self.vars["name"].get(),
                description  = self.vars["description"].get(),
                price        = float(self.vars["price"].get()),
                stock        = int(self.vars["stock"].get()),
                is_repairable= int(self.repair_var.get()),
                is_recyclable= int(self.recycle_var.get()),
                is_active    = int(self.active_var.get()),
            )
            self.on_save()
        except Exception as e:
            self.err_var.set(str(e))
