import tkinter as tk
import customtkinter as ctk
from config import COLORS, ADDRESS_LABELS, ECO_REDEEM
from controllers.order_controller import OrderController
from views.base_window import make_label, make_button, make_card, SingleModal
from utils.formatters import calculate_points, fmt_price, fmt_date, fmt_eco


class CartView(ctk.CTkFrame):
    def __init__(self, parent, cart_items: list,
                 on_checkout, on_remove, on_update_qty):
        super().__init__(parent, fg_color=COLORS["background"])
        self.pack(fill="both", expand=True)
        self.cart_items   = cart_items
        self.on_checkout  = on_checkout
        self.on_remove    = on_remove
        self.on_update_qty= on_update_qty
        self._build()

    def _refresh(self):
        # Clear and rebuild
        for w in self.winfo_children():
            w.destroy()
        self._build()

    def _build(self):
        make_label(self, "🛒 My Cart", 20, bold=True,
                   color=COLORS["primary"]).pack(pady=(16, 10), padx=16)

        scroll = ctk.CTkScrollableFrame(
            self, fg_color=COLORS["background"], height=420)
        scroll.pack(fill="both", expand=True)

        if not self.cart_items:
            make_label(scroll, "Your cart is empty 🌿",
                       15, color=COLORS["text_muted"]).pack(pady=60)
        else:
            for item in self.cart_items:
                self._item_row(scroll, item)

        # Footer
        footer = make_card(self)
        footer.pack(fill="x", pady=16)

        total = sum(
            i.get("unit_price", 0) * i.get("quantity", 1)
            for i in self.cart_items
        )
        make_label(footer, f"Total: {fmt_price(total)}",
                   17, bold=True,
                   color=COLORS["primary"]).pack(
            side="left", padx=16, pady=12)

        make_button(
            footer, "Proceed to Checkout",
            self.on_checkout,
            width=200, height=40,
        ).pack(side="right", padx=16, pady=12)

    def _item_row(self, parent, item):
        row = make_card(parent)
        row.pack(fill="x", pady=4)

        ctk.CTkLabel(row, text="📦",
                     font=("Segoe UI", 28)).pack(
            side="left", padx=14, pady=8)

        info = ctk.CTkFrame(row, fg_color="transparent")
        info.pack(side="left", fill="both", expand=True)
        make_label(info, item.get("name", ""), 14, bold=True).pack(anchor="w")
        make_label(info, fmt_price(item.get("unit_price", 0)),
                   13, color=COLORS["primary"]).pack(anchor="w")

        # Qty spinner
        qty_frame = ctk.CTkFrame(row, fg_color="transparent")
        qty_frame.pack(side="right", padx=8)

        qty_var = tk.IntVar(value=item.get("quantity", 1))
        ctk.CTkButton(
            qty_frame, text="−", width=28, height=28,
            command=lambda: self._change_qty(item, qty_var, -1),
            fg_color=COLORS["secondary"],
        ).pack(side="left")
        ctk.CTkLabel(
            qty_frame, textvariable=qty_var,
            font=("Segoe UI", 14, "bold"),
            width=36,
        ).pack(side="left")
        ctk.CTkButton(
            qty_frame, text="+", width=28, height=28,
            command=lambda: self._change_qty(item, qty_var, +1),
            fg_color=COLORS["secondary"],
        ).pack(side="left")

        make_button(
            row, "🗑",
            lambda pid=item["product_id"]: self._remove(pid),
            width=36, height=36,
            color=COLORS["danger"],
        ).pack(side="right", padx=8)

    def _change_qty(self, item, var, delta):
        new_qty = max(1, var.get() + delta)
        var.set(new_qty)
        self.on_update_qty(item["product_id"], new_qty)

    def _remove(self, product_id):
        self.on_remove(product_id)
        # Refresh the view
        self._refresh()


class CheckoutView(ctk.CTkFrame):
    def __init__(self, parent, cart_items: list,
                 addresses: list, user_points: int,
                 on_place_order, on_add_address, on_back=None):
        super().__init__(parent, fg_color=COLORS["background"])
        self.pack(fill="both", expand=True)
        self.cart_items      = cart_items
        self.addresses       = addresses
        self.user_points     = user_points
        self.on_place        = on_place_order
        self.on_add_addr     = on_add_address
        self.on_back         = on_back
        self.selected_addr   = tk.IntVar(value=-1)
        self.redeem_var      = tk.BooleanVar(value=False)
        self.redeem_threshold= ECO_REDEEM["threshold"]
        self.redeem_amount   = ECO_REDEEM["discount"]
        self.subtotal        = 0.0
        self.discount_amount = 0.0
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

        make_label(header, "Checkout", 20, bold=True,
                   color=COLORS["primary"]).pack(side="left", pady=12)

        scroll = ctk.CTkScrollableFrame(
            self, fg_color=COLORS["background"])
        scroll.pack(fill="both", expand=True)

        # Address section
        addr_card = make_card(scroll)
        addr_card.pack(fill="x", pady=(0, 12))
        make_label(addr_card, "Delivery Address", 14, bold=True).pack(
            anchor="w", padx=16, pady=(12, 6))

        if not self.addresses:
            make_label(addr_card,
                       "No saved address. Add one below.",
                       12, color=COLORS["text_muted"]).pack(
                anchor="w", padx=16, pady=(0, 8))
        else:
            for addr in self.addresses:
                row = ctk.CTkFrame(addr_card, fg_color=COLORS["background"],
                                   corner_radius=8)
                row.pack(fill="x", padx=16, pady=3)
                ctk.CTkRadioButton(
                    row,
                    text=f"[{addr['label']}] {addr['recipient']}  📞 {addr['phone']}\n"
                         f"       {addr['address_line']}, {addr['city']}",
                    variable=self.selected_addr,
                    value=addr["id"],
                    font=("Segoe UI", 12),
                    text_color=COLORS["text_dark"],
                ).pack(anchor="w", padx=12, pady=6)

        make_button(
            addr_card, "+ Add New Address",
            self.on_add_addr,
            width=180, height=34,
            color=COLORS["secondary"],
        ).pack(anchor="w", padx=16, pady=(0, 12))

        # Order summary
        sum_card = make_card(scroll)
        sum_card.pack(fill="x", pady=(0, 12))
        make_label(sum_card, "Order Summary", 14, bold=True).pack(
            anchor="w", padx=16, pady=(12, 6))

        total = 0
        for item in self.cart_items:
            sub = item.get("unit_price", 0) * item.get("quantity", 1)
            total += sub
            row = ctk.CTkFrame(sum_card, fg_color="transparent")
            row.pack(fill="x", padx=16, pady=2)
            make_label(row,
                       f"{item['name']} × {item['quantity']}",
                       12).pack(side="left")
            make_label(row, fmt_price(sub),
                       12, color=COLORS["primary"]).pack(side="right")

        ctk.CTkFrame(sum_card, height=1,
                     fg_color=COLORS["border"]).pack(
            fill="x", padx=16, pady=6)

        self.discount_row = ctk.CTkFrame(sum_card, fg_color="transparent")
        self.discount_row.pack(fill="x", padx=16, pady=2)
        self.discount_row.pack_forget()
        make_label(self.discount_row, "Discount", 13,
                   bold=True, color=COLORS["danger"]).pack(side="left")
        self.discount_label = make_label(self.discount_row,
                                        fmt_price(0), 13,
                                        color=COLORS["danger"])
        self.discount_label.pack(side="right")

        total_row = ctk.CTkFrame(sum_card, fg_color="transparent")
        total_row.pack(fill="x", padx=16, pady=(0, 12))
        make_label(total_row, "Total", 15, bold=True).pack(side="left")
        self.total_label = make_label(total_row, fmt_price(total),
                                      15, bold=True,
                                      color=COLORS["primary"])
        self.total_label.pack(side="right")

        points_row = ctk.CTkFrame(sum_card, fg_color="transparent")
        points_row.pack(fill="x", padx=16, pady=(0, 12))
        make_label(points_row, "Total Points Earned", 13,
                   bold=True).pack(side="left")
        self.points_label = make_label(
            points_row, "0 pts", 13, bold=True,
            color=COLORS["primary"])
        self.points_label.pack(side="right")

        self.subtotal = total
        self._refresh_discount()

        redeem_card = make_card(scroll)
        redeem_card.pack(fill="x", pady=(0, 12))
        make_label(redeem_card, "Redeem Eco Points", 14,
                   bold=True).pack(anchor="w", padx=16, pady=(12, 6))
        if self.user_points >= self.redeem_threshold:
            ctk.CTkCheckBox(
                redeem_card,
                text=f"Redeem {self.redeem_threshold} points for {fmt_price(self.redeem_amount)} off",
                variable=self.redeem_var,
                command=self._refresh_discount,
                font=("Segoe UI", 13),
                width=500,
            ).pack(anchor="w", padx=16, pady=(0, 8), fill="x")
            make_label(redeem_card,
                       f"Available: {fmt_eco(self.user_points)}",
                       12, color=COLORS["text_muted"]).pack(
                anchor="w", padx=16, pady=(0, 12))
        else:
            make_label(redeem_card,
                       f"Earn {fmt_eco(self.redeem_threshold)} to claim a discount.",
                       12, color=COLORS["text_muted"]).pack(
                anchor="w", padx=16, pady=(0, 12))

        # Payment
        pay_card = make_card(scroll)
        pay_card.pack(fill="x", pady=(0, 12))
        make_label(pay_card, "Payment Method", 14, bold=True).pack(
            anchor="w", padx=16, pady=(12, 6))
        self.pay_var = tk.StringVar(value="Cash on Delivery")
        ctk.CTkRadioButton(
            pay_card, text="Cash on Delivery",
            variable=self.pay_var, value="Cash on Delivery",
            font=("Segoe UI", 12),
        ).pack(anchor="w", padx=20, pady=3)
        pay_card.pack(pady=(0, 12))

        # Note
        note_card = make_card(scroll)
        note_card.pack(fill="x", pady=(0, 16))
        make_label(note_card, "Order Note (optional)",
                   13, bold=True).pack(
            anchor="w", padx=16, pady=(12, 4))
        self.note_entry = ctk.CTkTextbox(
            note_card, width=540, height=70,
            font=("Segoe UI", 12))
        self.note_entry.pack(padx=16, pady=(0, 12))

        self.err_var = tk.StringVar()
        ctk.CTkLabel(scroll, textvariable=self.err_var,
                     text_color=COLORS["danger"],
                     font=("Segoe UI", 12)).pack()

        make_button(
            scroll, "✓ Place Order",
            self._place,
            width=540, height=46,
        ).pack(pady=10)

    def _refresh_discount(self):
        if self.redeem_var.get() and self.user_points >= self.redeem_threshold:
            self.discount_amount = self.redeem_amount
            self.discount_row.pack(fill="x", padx=16, pady=2)
            self.discount_label.configure(
                text=f"-{fmt_price(self.discount_amount)}"
            )
        else:
            self.discount_amount = 0.0
            self.discount_row.pack_forget()
        final_amount = max(0.0, self.subtotal - self.discount_amount)
        self.total_label.configure(
            text=fmt_price(final_amount)
        )
        earned = calculate_points(final_amount)
        self.points_label.configure(text=f"{earned} pts")

    def _place(self):
        addr_id = self.selected_addr.get()
        if addr_id == -1:
            self.err_var.set("Please select a delivery address.")
            return
        note = self.note_entry.get("1.0", "end").strip()
        self.on_place(addr_id, self.pay_var.get(), note,
                      self.redeem_var.get())


class AddAddressView(ctk.CTkFrame):
    def __init__(self, parent, user_id: int, on_saved):
        super().__init__(parent, fg_color=COLORS["background"])
        self.pack(fill="both", expand=True)
        self.user_id  = user_id
        self.on_saved = on_saved
        self._build()

    def _build(self):
        # Header with back button
        header = ctk.CTkFrame(self, fg_color=COLORS["card"], height=60)
        header.pack(fill="x", padx=0, pady=0)
        header.pack_propagate(False)

        make_button(
            header, "← Back",
            lambda: self.on_saved(),  # Go back to checkout
            width=80, height=36,
            color=COLORS["secondary"],
        ).pack(side="left", padx=16, pady=12)

        make_label(header, "New Delivery Address",
                   18, bold=True,
                   color=COLORS["primary"]).pack(side="left", pady=12)

        scroll = ctk.CTkScrollableFrame(
            self, fg_color=COLORS["background"])
        scroll.pack(fill="both", expand=True)

        self.vars: dict[str, tk.StringVar] = {}
        fields = [
            ("label",        "Label",          "Home"),
            ("recipient",    "Recipient Name", "Full Name"),
            ("phone",        "Phone Number",   "+8801XXXXXXXXX"),
            ("address_line", "Address",        "House, Road, Area"),
            ("city",         "City",           "Dhaka"),
            ("state",        "State/Division", "Dhaka Division"),
            ("zip_code",     "Zip Code",       "1200"),
            ("country",      "Country",        "Bangladesh"),
        ]
        for key, label, ph in fields:
            make_label(scroll, label, 12,
                       color=COLORS["text_muted"]).pack(anchor="w")
            if key == "label":
                var = tk.StringVar(value="Home")
                ctk.CTkOptionMenu(
                    scroll, values=ADDRESS_LABELS,
                    variable=var, width=380,
                ).pack(pady=(2, 10))
            else:
                var = tk.StringVar()
                ctk.CTkEntry(scroll, textvariable=var,
                             placeholder_text=ph,
                             width=380, height=40,
                             font=("Segoe UI", 13),
                             border_color=COLORS["secondary"]).pack(
                    pady=(2, 10))
            self.vars[key] = var

        self.default_var = tk.BooleanVar(value=False)
        ctk.CTkCheckBox(scroll, text="Set as default address",
                        variable=self.default_var).pack(
            anchor="w", pady=6)

        self.err_var = tk.StringVar()
        ctk.CTkLabel(scroll, textvariable=self.err_var,
                     text_color=COLORS["danger"],
                     font=("Segoe UI", 12)).pack()

        make_button(scroll, "Save Address",
                    self._save, width=380, height=44).pack(pady=10)

    def _save(self):
        from models.user_model import UserModel
        from utils.validators import validate_phone
        
        # Validate required fields
        label = self.vars["label"].get().strip()
        recipient = self.vars["recipient"].get().strip()
        phone = self.vars["phone"].get().strip()
        address_line = self.vars["address_line"].get().strip()
        city = self.vars["city"].get().strip()
        
        if not label:
            self.err_var.set("Label is required.")
            return
        if not recipient:
            self.err_var.set("Recipient name is required.")
            return
        if not phone:
            self.err_var.set("Phone number is required.")
            return
        if not address_line:
            self.err_var.set("Address is required.")
            return
        if not city:
            self.err_var.set("City is required.")
            return
        
        try:
            UserModel.add_address(
                user_id     = self.user_id,
                label       = label,
                recipient   = recipient,
                phone       = phone,
                address_line= address_line,
                city        = self.vars["city"].get(),
                state       = self.vars["state"].get().strip(),
                zip_code    = self.vars["zip_code"].get().strip(),
                country     = self.vars["country"].get().strip(),
                is_default  = self.default_var.get(),
            )
            self.err_var.set("")
            self.on_saved()
        except Exception as e:
            self.err_var.set(str(e))


class OrderListView:
    """Renders user's order list."""

    def __init__(self, parent, orders: list, title: str = "My Orders",
                 on_reverse=None):
        self.parent = parent
        self.orders = orders
        self.title = title
        self.on_reverse = on_reverse
        self.expanded_order_id = None
        self._render()

    def _render(self):
        for w in self.parent.winfo_children():
            w.destroy()

        make_label(self.parent, self.title, 20, bold=True,
                   color=COLORS["primary"]).pack(
            anchor="w", padx=20, pady=(16, 8))

        if not self.orders:
            make_label(self.parent,
                       "No orders yet. Start shopping! 🛒",
                       15, color=COLORS["text_muted"]).pack(pady=60)
            return

        for o in self.orders:
            card = make_card(self.parent)
            card.pack(fill="x", padx=20, pady=6)

            top = ctk.CTkFrame(card, fg_color="transparent")
            top.pack(fill="x", padx=16, pady=10)

            status_colors = {
                "Pending"  : COLORS["warning"],
                "Accepted" : COLORS["primary"],
                "Processing": COLORS["secondary"],
                "Shipped"  : "#6366F1",
                "Delivered": COLORS["success"],
                "Cancelled": COLORS["danger"],
            }
            sc = status_colors.get(o["status"], COLORS["text_muted"])

            make_label(top, f"Order #{o['id']}", 14, bold=True).pack(
                side="left")
            ctk.CTkLabel(
                top, text=o["status"],
                fg_color=sc, text_color="white",
                font=("Segoe UI", 11, "bold"),
                corner_radius=4, width=80, height=22,
            ).pack(side="right")

            info = ctk.CTkFrame(card, fg_color="transparent")
            info.pack(fill="x", padx=16, pady=(0, 4))
            make_label(info,
                       f"Type: {o['order_type'].capitalize()}  |  "
                       f"Total: {fmt_price(o['total_amount'])}",
                       12, color=COLORS["text_muted"]).pack(side="left")

            make_label(info, fmt_date(o["created_at"]),
                       11, color=COLORS["text_muted"]).pack(side="right")

            make_button(
                card,
                "Hide Details" if self.expanded_order_id == o["id"] else "View Details",
                lambda oid=o["id"]: self._toggle_order_detail(oid),
                width=130, height=32,
                color=COLORS["secondary"],
            ).pack(anchor="e", padx=16, pady=(0, 10))

            if self.expanded_order_id == o["id"]:
                items = OrderController.get_order_items(o["id"])
                detail_card = make_card(card)
                detail_card.pack(fill="x", padx=16, pady=(0, 10))
                make_label(detail_card, "Order Items", 13, bold=True).pack(
                    anchor="w", padx=14, pady=(10, 4)
                )
                for item in items:
                    item_row = ctk.CTkFrame(detail_card, fg_color="transparent")
                    item_row.pack(fill="x", padx=14, pady=4)
                    make_label(item_row, item["name"], 12, bold=True).pack(side="left")
                    make_label(
                        item_row,
                        f"Qty: {item['quantity']}  |  Unit: {fmt_price(item['unit_price'])}",
                        12, color=COLORS["text_muted"]
                    ).pack(side="right")
                    if self.on_reverse and o["order_type"] == "purchase":
                        reverse_row = ctk.CTkFrame(detail_card, fg_color="transparent")
                        reverse_row.pack(fill="x", padx=14, pady=(4, 8))
                        if item.get("is_repairable"):
                            make_button(
                                reverse_row, "Repair",
                                lambda pid=item["product_id"]: self.on_reverse(pid, "repair"),
                                width=90, height=30,
                                color=COLORS["warning"],
                            ).pack(side="left", padx=(0, 6))
                        if item.get("is_recyclable"):
                            make_button(
                                reverse_row, "Recycle",
                                lambda pid=item["product_id"]: self.on_reverse(pid, "recycle"),
                                width=90, height=30,
                                color=COLORS["secondary"],
                            ).pack(side="left", padx=(0, 6))
                        make_button(
                            reverse_row, "Donate",
                            lambda pid=item["product_id"]: self.on_reverse(pid, "donate"),
                            width=90, height=30,
                            color="#9333EA",
                        ).pack(side="left", padx=(0, 6))

    def _toggle_order_detail(self, order_id: int):
        if self.expanded_order_id == order_id:
            self.expanded_order_id = None
        else:
            self.expanded_order_id = order_id
        self._render()
