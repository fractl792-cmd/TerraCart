import tkinter as tk
import customtkinter as ctk
from config import COLORS
from controllers.review_controller import ReviewController
from controllers.order_controller import OrderController
from views.base_window import make_label, make_button, make_card
from utils.formatters import fmt_eco, fmt_date


class ProfileView:
    def __init__(self, parent, user: dict, on_update, on_navigate=None):
        self.parent             = parent
        self.user               = user
        self.on_update          = on_update
        self.on_navigate        = on_navigate
        self.active_tab         = "reviews"
        self.rating_var         = tk.StringVar(value="5")
        self.review_product_var = tk.StringVar()
        self.review_err         = tk.StringVar()
        self.err_var            = tk.StringVar()
        self.comment_box        = None
        self.reviews            = []
        self.reviewable_products = []
        self.cancelled_products = []
        self.review_product_map = {}
        self._load_data()
        self._render()

    def _load_data(self):
        try:
            self.reviews = ReviewController.get_user_reviews(self.user["id"])
        except Exception as e:
            print(f"Error loading reviews: {e}")
            self.reviews = []
        
        try:
            self.reviewable_products = (
                OrderController.get_user_products_by_status(self.user["id"], "Delivered")
            )
        except Exception as e:
            print(f"Error loading reviewable products: {e}")
            self.reviewable_products = []
        
        try:
            self.cancelled_products = (
                OrderController.get_user_products_by_status(self.user["id"], "Cancelled")
            )
        except Exception as e:
            print(f"Error loading cancelled products: {e}")
            self.cancelled_products = []
        
        self.review_product_map = {}
        product_options = []
        for item in self.reviewable_products:
            label = f"{item['name']} (Order #{item['order_id']})"
            self.review_product_map[label] = str(item["product_id"])
            product_options.append(label)
        self.review_product_var.set(product_options[0] if product_options else "")

    def _render(self):
        for w in self.parent.winfo_children():
            w.destroy()

        # Create scrollable frame for all content
        scroll = ctk.CTkScrollableFrame(
            self.parent, fg_color=COLORS["background"])
        scroll.pack(fill="both", expand=True)

        # Hero
        hero = ctk.CTkFrame(
            scroll, fg_color=COLORS["primary"], corner_radius=16)
        hero.pack(fill="x", padx=0, pady=(16, 12))

        ctk.CTkLabel(
            hero, text="👤",
            font=("Segoe UI", 48),
        ).pack(pady=(20, 6))
        make_label(hero, self.user.get("full_name", ""), 20,
                   bold=True, color="white").pack()
        make_label(hero, self.user.get("email", ""), 13,
                   color=COLORS["accent"]).pack()
        make_label(hero, self.user.get("phone", "No phone"), 13,
                   color=COLORS["accent"]).pack(pady=(0, 10))

        info_row = ctk.CTkFrame(hero, fg_color="transparent")
        info_row.pack(pady=(0, 14))
        make_label(info_row,
                   f"Role: {self.user.get('role', 'user')}",
                   12, color="white").pack(side="left", padx=12)
        make_label(info_row,
                   f"Joined: {fmt_date(self.user.get('created_at', ''))}",
                   12, color="white").pack(side="left", padx=12)
        make_label(info_row,
                   f"Eco Points: {fmt_eco(self.user.get('eco_points', 0))}",
                   12, color="white").pack(side="left", padx=12)

        # Edit form
        form = make_card(scroll)
        form.pack(fill="x", padx=0, pady=(0, 12))
        make_label(form, "Edit Profile", 14, bold=True).pack(
            anchor="w", padx=16, pady=(12, 8))

        self.name_var = tk.StringVar(value=self.user.get("full_name", ""))
        self.phone_var = tk.StringVar(value=self.user.get("phone", ""))

        for label, var, ph in [
            ("Full Name", self.name_var, "Your full name"),
            ("Phone Number", self.phone_var, "+8801XXXXXXXXX"),
        ]:
            make_label(form, label, 12,
                       color=COLORS["text_muted"]).pack(anchor="w", padx=16)
            ctk.CTkEntry(form, textvariable=var,
                         placeholder_text=ph,
                         width=400, height=40,
                         font=("Segoe UI", 13),
                         border_color=COLORS["secondary"]).pack(
                pady=(2, 10), padx=16)

        ctk.CTkLabel(form, textvariable=self.err_var,
                     text_color=COLORS["danger"],
                     font=("Segoe UI", 12)).pack()

        make_button(form, "Update Profile",
                    self._update, width=400, height=40).pack(
            padx=16, pady=(0, 16))

        # Tab buttons
        tab_row = ctk.CTkFrame(scroll, fg_color="transparent")
        tab_row.pack(fill="x", padx=0, pady=(0, 12))

        for tab_key, tab_label in [
            ("reviews", "Review & Comment"),
            ("history", "Purchase History"),
        ]:
            is_active = self.active_tab == tab_key
            if tab_key == "history" and self.on_navigate:
                command = lambda key=tab_key: self.on_navigate("purchase_history")
            else:
                command = lambda key=tab_key: self._switch_tab(key)

            ctk.CTkButton(
                tab_row,
                text=tab_label,
                width=180,
                height=36,
                fg_color=COLORS["primary"] if is_active else COLORS["card"],
                text_color="white" if is_active else COLORS["text_dark"],
                command=command,
            ).pack(side="left", padx=8, pady=4)

        # Store scroll frame as instance variable for _render_review_tab and _render_history_tab
        self._scroll = scroll

        if self.active_tab == "reviews":
            self._render_review_tab()
        else:
            self._render_history_tab()

    def _render_review_tab(self):
        review_card = make_card(self._scroll)
        review_card.pack(fill="x", padx=0, pady=(0, 12))
        make_label(review_card, "Review & Comment", 14, bold=True).pack(
            anchor="w", padx=16, pady=(12, 8))

        if self.reviewable_products:
            product_row = ctk.CTkFrame(review_card, fg_color="transparent")
            product_row.pack(fill="x", padx=16, pady=(0, 8))
            make_label(product_row, "Product", 12,
                       color=COLORS["text_muted"]).pack(side="left")
            ctk.CTkComboBox(
                product_row,
                values=list(self.review_product_map.keys()),
                variable=self.review_product_var,
                width=320,
                fg_color=COLORS["card"],
                button_color=COLORS["primary"],
                dropdown_hover_color=COLORS["accent"],
                text_color=COLORS["text_dark"],
                font=("Segoe UI", 12),
            ).pack(side="left", padx=(12, 0))
        else:
            make_label(review_card,
                       "No completed deliveries available to review yet.",
                       12, color=COLORS["text_muted"]).pack(
                anchor="w", padx=16, pady=(0, 12))

        rating_row = ctk.CTkFrame(review_card, fg_color="transparent")
        rating_row.pack(fill="x", padx=16, pady=(0, 8))
        make_label(rating_row, "Rating", 12,
                   color=COLORS["text_muted"]).pack(side="left")
        ctk.CTkComboBox(
            rating_row,
            values=["5", "4", "3", "2", "1"],
            variable=self.rating_var,
            width=140,
            fg_color=COLORS["card"],
            button_color=COLORS["primary"],
            dropdown_hover_color=COLORS["accent"],
            text_color=COLORS["text_dark"],
            font=("Segoe UI", 12),
        ).pack(side="left", padx=(12, 0))

        make_label(review_card, "Comment", 12,
                   color=COLORS["text_muted"]).pack(
            anchor="w", padx=16, pady=(12, 4))

        self.comment_box = ctk.CTkTextbox(
            review_card, width=400, height=100,
            fg_color=COLORS["card"],
            border_color=COLORS["border"],
            border_width=1,
            font=("Segoe UI", 12),
        )
        self.comment_box.pack(padx=16, pady=(0, 8), fill="x")
        self.comment_box.insert("0.0", "Write your review here...")

        ctk.CTkLabel(review_card, textvariable=self.review_err,
                     text_color=COLORS["danger"],
                     font=("Segoe UI", 12)).pack(anchor="w", padx=16)

        make_button(review_card, "Submit Review",
                    self._submit_review, width=180, height=40).pack(
            padx=16, pady=(4, 16))

        review_list = make_card(self._scroll)
        review_list.pack(fill="x", padx=0, pady=(0, 12))
        make_label(review_list, "My Reviews", 14, bold=True).pack(
            anchor="w", padx=16, pady=(12, 8))

        if not self.reviews:
            make_label(review_list,
                       "No reviews yet. Share your eco feedback.",
                       12, color=COLORS["text_muted"]).pack(
                anchor="w", padx=16, pady=(0, 12))
        else:
            for r in self.reviews[:6]:
                entry = ctk.CTkFrame(review_list, fg_color=COLORS["background"],
                                     corner_radius=10)
                entry.pack(fill="x", padx=16, pady=6)
                top = ctk.CTkFrame(entry, fg_color="transparent")
                top.pack(fill="x", pady=(10, 4), padx=10)
                product_name = r.get("product_name") or "General Review"
                make_label(top, product_name, 12, bold=True,
                           color=COLORS["text_dark"]).pack(side="left")
                stars = "⭐" * int(r.get("rating", 0))
                make_label(top, stars or "No Rating", 12,
                           color=COLORS["success"]).pack(side="right")
                make_label(entry, r.get("comment", ""), 12,
                           color=COLORS["text_dark"], wraplength=520,
                           justify="left").pack(padx=10, pady=(0, 10))

    def _render_history_tab(self):
        history_card = make_card(self._scroll)
        history_card.pack(fill="x", padx=0, pady=(0, 12))
        make_label(history_card, "Purchase History", 14, bold=True).pack(
            anchor="w", padx=16, pady=(12, 8))

        if self.reviewable_products:
            make_label(history_card, "Delivered Products", 13,
                       bold=True).pack(anchor="w", padx=16, pady=(0, 8))
            for item in self.reviewable_products:
                row = ctk.CTkFrame(history_card, fg_color=COLORS["background"],
                                   corner_radius=8)
                row.pack(fill="x", padx=16, pady=4)
                left = ctk.CTkFrame(row, fg_color="transparent")
                left.pack(side="left", fill="x", expand=True, padx=12, pady=8)
                make_label(left, item["name"], 12, bold=True).pack(anchor="w")
                make_label(left,
                           f"Order #{item['order_id']} • Qty {item['quantity']}",
                           11, color=COLORS["text_muted"]).pack(anchor="w")
                make_label(row,
                           fmt_date(item["created_at"]),
                           11, color=COLORS["text_muted"]).pack(
                    side="right", padx=12, pady=8)
        else:
            make_label(history_card,
                       "No delivered products found.",
                       12, color=COLORS["text_muted"]).pack(
                anchor="w", padx=16, pady=(0, 12))

        if self.cancelled_products:
            make_label(history_card, "Cancelled Products", 13,
                       bold=True).pack(anchor="w", padx=16, pady=(12, 8))
            for item in self.cancelled_products:
                row = ctk.CTkFrame(history_card, fg_color=COLORS["background"],
                                   corner_radius=8)
                row.pack(fill="x", padx=16, pady=4)
                left = ctk.CTkFrame(row, fg_color="transparent")
                left.pack(side="left", fill="x", expand=True, padx=12, pady=8)
                make_label(left, item["name"], 12, bold=True).pack(anchor="w")
                make_label(left,
                           f"Order #{item['order_id']} • Qty {item['quantity']}",
                           11, color=COLORS["text_muted"]).pack(anchor="w")
                make_label(row,
                           fmt_date(item["created_at"]),
                           11, color=COLORS["danger"]).pack(
                    side="right", padx=12, pady=8)
        else:
            make_label(history_card,
                       "No cancelled products found.",
                       12, color=COLORS["text_muted"]).pack(
                anchor="w", padx=16, pady=(12, 12))

    def _switch_tab(self, tab_key: str):
        self.active_tab = tab_key
        self._render()

    def _update(self):
        from models.user_model import UserModel
        try:
            UserModel.update_profile(
                self.user["id"],
                self.name_var.get(),
                self.phone_var.get(),
            )
            from tkinter import messagebox
            messagebox.showinfo("Success", "Profile updated!")
            self.on_update()
        except Exception as e:
            self.err_var.set(str(e))

    def _submit_review(self):
        from tkinter import messagebox
        try:
            if not self.review_product_var.get():
                raise ValueError("Choose a purchased product to review first.")
            comment = self.comment_box.get("1.0", "end").strip()
            # Remove placeholder text if present
            if comment == "Write your review here...":
                comment = ""
            if not comment:
                raise ValueError("Please write a review comment before submitting.")

            selected_key = self.review_product_var.get()
            product_id = int(self.review_product_map[selected_key])
            ReviewController.add_review(
                self.user["id"],
                int(self.rating_var.get()),
                comment,
                product_id,
            )
            self.review_err.set("")
            self.comment_box.delete("1.0", "end")
            self.comment_box.insert("0.0", "Write your review here...")
            self._load_data()
            self._render()
            messagebox.showinfo("Thank you", "Your review has been submitted!")
        except Exception as e:
            self.review_err.set(str(e))
