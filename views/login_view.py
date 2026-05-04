import tkinter as tk
import customtkinter as ctk
from views.base_window import (make_label, make_button, make_card)
from config import COLORS


class LoginView(ctk.CTkFrame):
    def __init__(self, parent, on_success):
        super().__init__(parent, fg_color=COLORS["background"])
        self.pack(fill="both", expand=True)
        self.app = parent
        self.on_success = on_success
        try:
            self._build()
        except Exception as e:
            import traceback
            traceback.print_exc()
            self._build_error(str(e))

    def _center(self):
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x  = (sw - 480) // 2
        y  = (sh - 580) // 2
        self.geometry(f"+{x}+{y}")

    def _build_error(self, error_msg):
        """Fallback UI if build fails"""
        make_label(self, f"Failed to load login form:\n{error_msg}",
                   14, color=COLORS["danger"]).pack(pady=20)

    def _input_row(self, parent, icon: str, placeholder: str,
                   textvariable: tk.StringVar, show: str = "",
                   show_toggle: bool = False):
        row = ctk.CTkFrame(parent, fg_color=COLORS["card"],
                           corner_radius=12,
                           border_width=1,
                           border_color=COLORS["border"])

        icon_label = ctk.CTkLabel(row, text=icon,
                                  width=30, height=30,
                                  fg_color="transparent",
                                  text_color=COLORS["primary"],
                                  font=("Segoe UI", 18))
        icon_label.pack(side="left", padx=(12, 8), pady=8)

        entry = ctk.CTkEntry(row,
                             textvariable=textvariable,
                             placeholder_text=placeholder,
                             show=show,
                             fg_color=COLORS["background"],
                             border_width=0,
                             text_color=COLORS["text_dark"],
                             placeholder_text_color=COLORS["text_muted"],
                             font=("Segoe UI", 13))
        entry.pack(side="left", fill="x", expand=True,
                   padx=(0, 12), pady=8)

        if show_toggle:
            ctk.CTkButton(row, text="👁",
                          width=36, height=36,
                          fg_color="transparent",
                          hover_color=COLORS["card"],
                          text_color=COLORS["text_dark"],
                          corner_radius=12,
                          command=lambda e=entry: self._toggle_password_visibility(e)).pack(
                              side="right", padx=(0, 12), pady=8)

        row.pack(fill="x", padx=28, pady=(6, 12))
        return entry

    def _toggle_password_visibility(self, entry: ctk.CTkEntry):
        current = entry.cget("show")
        entry.configure(show="" if current == "•" else "•")

    def _build(self):
        card = make_card(self, width=420, height=620)
        card.place(relx=0.5, rely=0.5, anchor="center")

        top_bar = ctk.CTkFrame(card, fg_color="transparent")
        top_bar.pack(fill="x", pady=(16, 0), padx=28)
        ctk.CTkButton(top_bar, text="← Back",
                      command=lambda: self.app.navigate("home"),
                      fg_color="transparent",
                      hover_color=COLORS["card"],
                      text_color=COLORS["text_muted"],
                      corner_radius=12,
                      font=("Segoe UI", 12)).pack(anchor="w")

        tabs = ctk.CTkFrame(card, fg_color="transparent")
        tabs.pack(fill="x", pady=(12, 16), padx=28)
        ctk.CTkButton(
            tabs, text="Sign In",
            command=lambda: self.app.navigate("login"),
            fg_color=COLORS["card"],
            hover_color=COLORS["primary"],
            text_color=COLORS["primary"],
            font=("Segoe UI", 13, "bold"),
            corner_radius=12,
            width=160,
        ).pack(side="left", padx=(0, 6))
        ctk.CTkButton(
            tabs, text="Create Account",
            command=lambda: self.app.navigate("register"),
            fg_color="transparent",
            hover_color=COLORS["card"],
            text_color=COLORS["text_muted"],
            font=("Segoe UI", 13),
            corner_radius=12,
            width=160,
        ).pack(side="left")

        top_block = ctk.CTkFrame(card, fg_color="transparent")
        top_block.pack(fill="x", pady=(0, 18), padx=28)
        make_label(top_block, "TerraCart", 28, bold=True,
                   color=COLORS["primary"]).pack(anchor="w")
        make_label(top_block, "Welcome back", 20, bold=True,
                   color=COLORS["text_dark"]).pack(anchor="w", pady=(8, 0))
        make_label(top_block, "Sign in to your eco account", 13,
                   color=COLORS["text_muted"]).pack(anchor="w", pady=(4, 0))

        self.email_var = tk.StringVar()
        self.pass_var  = tk.StringVar()
        self.err_var   = tk.StringVar()

        make_label(card, "Email", 12, bold=True,
                   color=COLORS["text_dark"]).pack(anchor="w", padx=28, pady=(10, 0))
        self._input_row(card, "✉", "you@example.com",
                        self.email_var)

        make_label(card, "Password", 12, bold=True,
                   color=COLORS["text_dark"]).pack(anchor="w", padx=28, pady=(4, 0))
        self._input_row(card, "🔒", "Enter your password",
                        self.pass_var, show="•", show_toggle=True)

        ctk.CTkLabel(card, textvariable=self.err_var,
                     text_color=COLORS["danger"],
                     font=("Segoe UI", 12)).pack(pady=(0, 8))

        make_button(card, "Sign in →", self._submit_login,
                    width=360, height=48,
                    color=COLORS["primary"]).pack(pady=(4, 18))

        footer = ctk.CTkFrame(card, fg_color="transparent")
        footer.pack(fill="x", pady=(0, 20), padx=28)
        ctk.CTkLabel(footer,
                     text="New to TerraCart? ",
                     text_color=COLORS["text_muted"],
                     font=("Segoe UI", 12)).pack(side="left")
        ctk.CTkButton(footer, text="Create account",
                       command=self._open_register,
                       fg_color="transparent",
                       hover_color=COLORS["accent"],
                       text_color=COLORS["primary"],
                       corner_radius=8,
                       font=("Segoe UI", 12, "bold")).pack(side="left")

    def _submit_login(self):
        from controllers.auth_controller import AuthController
        try:
            user = AuthController.login(
                self.email_var.get(), self.pass_var.get()
            )
            self.on_success(user)
        except Exception as e:
            self.err_var.set(str(e))

    def _open_register(self):
        self.app.navigate("register")


class RegisterView(ctk.CTkFrame):
    def __init__(self, parent, on_success):
        super().__init__(parent, fg_color=COLORS["background"])
        self.pack(fill="both", expand=True)
        self.app = parent
        self.on_success = on_success
        try:
            self._build()
        except Exception as e:
            import traceback
            traceback.print_exc()
            self._build_error(str(e))

    def _center(self):
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x  = (sw - 550) // 2
        y  = (sh - 850) // 2
        self.geometry(f"+{x}+{y}")

    def _build_error(self, error_msg):
        """Fallback UI if build fails"""
        make_label(self, f"Failed to load registration form:\n{error_msg}",
                   14, color=COLORS["danger"]).pack(pady=20)

    def _input_row(self, parent, icon: str, placeholder: str,
                   textvariable: tk.StringVar, show: str = "",
                   show_toggle: bool = False):
        row = ctk.CTkFrame(parent, fg_color=COLORS["card"],
                           corner_radius=12,
                           border_width=1,
                           border_color=COLORS["border"])

        icon_label = ctk.CTkLabel(row, text=icon,
                                  width=30, height=30,
                                  fg_color="transparent",
                                  text_color=COLORS["primary"],
                                  font=("Segoe UI", 18))
        icon_label.pack(side="left", padx=(12, 8), pady=8)

        entry = ctk.CTkEntry(row,
                             textvariable=textvariable,
                             placeholder_text=placeholder,
                             show=show,
                             fg_color=COLORS["background"],
                             border_width=0,
                             text_color=COLORS["text_dark"],
                             placeholder_text_color=COLORS["text_muted"],
                             font=("Segoe UI", 13))
        entry.pack(side="left", fill="x", expand=True,
                   padx=(0, 12), pady=8)

        if show_toggle:
            ctk.CTkButton(row, text="👁",
                          width=36, height=36,
                          fg_color="transparent",
                          hover_color=COLORS["card"],
                          text_color=COLORS["text_dark"],
                          corner_radius=12,
                          command=lambda e=entry: self._toggle_password_visibility(e)).pack(
                              side="right", padx=(0, 12), pady=6)

        row.pack(fill="x", padx=28, pady=(3, 6))
        return entry

    def _toggle_password_visibility(self, entry: ctk.CTkEntry):
        current = entry.cget("show")
        entry.configure(show="" if current == "•" else "•")

    def _build(self):
        card = make_card(self, width=440, height=680)
        card.place(relx=0.5, rely=0.5, anchor="center")

        top_bar = ctk.CTkFrame(card, fg_color="transparent")
        top_bar.pack(fill="x", pady=(16, 0), padx=28)
        ctk.CTkButton(top_bar, text="← Back",
                      command=lambda: self.app.navigate("home"),
                      fg_color="transparent",
                      hover_color=COLORS["card"],
                      text_color=COLORS["text_muted"],
                      corner_radius=12,
                      font=("Segoe UI", 12)).pack(anchor="w")

        tabs = ctk.CTkFrame(card, fg_color=COLORS["background"], corner_radius=12)
        tabs.pack(fill="x", pady=(12, 14), padx=20)
        ctk.CTkButton(
            tabs, text="Sign In",
            command=lambda: self.app.navigate("login"),
            fg_color="transparent",
            hover_color=COLORS["card"],
            text_color=COLORS["text_muted"],
            font=("Segoe UI", 13),
            corner_radius=12,
            width=180,
        ).pack(side="left", padx=(0, 6), pady=4)
        ctk.CTkButton(
            tabs, text="Create Account",
            command=lambda: self.app.navigate("register"),
            fg_color=COLORS["primary"],
            hover_color=COLORS["hover"],
            text_color=COLORS["text_light"],
            font=("Segoe UI", 13, "bold"),
            corner_radius=12,
            width=180,
        ).pack(side="left", pady=4)

        make_label(card, "Join TerraCart", 22, bold=True,
                   color=COLORS["text_dark"]).pack(anchor="w", padx=28, pady=(0, 2))
        make_label(card, "Start earning eco-points today", 13,
                   color=COLORS["text_muted"]).pack(anchor="w", padx=28, pady=(0, 12))

        self.name_var  = tk.StringVar()
        self.email_var = tk.StringVar()
        self.phone_var = tk.StringVar()
        self.pass_var  = tk.StringVar()
        self.conf_var  = tk.StringVar()
        self.err_var   = tk.StringVar()

        fields = [
            ("Full Name",        "👤", self.name_var,  "John Doe",          "", False),
            ("Email Address",    "✉", self.email_var, "you@example.com",   "", False),
            ("Phone Number",     "📞", self.phone_var, "+8801XXXXXXXXX",    "", False),
            ("Password",         "🔒", self.pass_var,  "At least 6 chars",  "•", True),
            ("Confirm Password", "🔒", self.conf_var,  "Re-enter password", "•", True),
        ]
        for label, icon, var, ph, show, toggle in fields:
            make_label(card, label, 12,
                       color=COLORS["text_muted"]).pack(
                anchor="w", padx=34, pady=(8, 0))
            self._input_row(card, icon, ph, var,
                            show=show, show_toggle=toggle)

        ctk.CTkLabel(card, textvariable=self.err_var,
                     text_color=COLORS["danger"],
                     font=("Segoe UI", 12)).pack(pady=(0, 6))

        action_frame = ctk.CTkFrame(card, fg_color="transparent")
        action_frame.pack(fill="x", padx=28, pady=(6, 12))
        make_button(action_frame, "Create Account",
                    self._submit_registration,
                    width=None,
                    height=48,
                    color=COLORS["primary"]).pack(fill="x", pady=(0, 10))

        ctk.CTkButton(card, text="Back to Sign In",
                       command=self._back,
                       fg_color="transparent",
                       hover_color=COLORS["card"],
                       text_color=COLORS["primary"],
                       corner_radius=12,
                       font=("Segoe UI", 12)).pack(fill="x", padx=28, pady=(0, 0))

        info_box = ctk.CTkFrame(card, fg_color=COLORS["accent"], corner_radius=12)
        info_box.pack(fill="x", padx=28, pady=(18, 18))
        make_label(info_box, "Eco Bonus", 12, bold=True,
                   color=COLORS["primary"]).pack(anchor="w", padx=14, pady=(10, 2))
        make_label(info_box,
                   "New members receive 50 eco-points just for joining TerraCart.",
                   11, color=COLORS["text_dark"], wraplength=360, justify="left").pack(
            anchor="w", padx=14, pady=(0, 12))

    def _submit_registration(self):
        from controllers.auth_controller import AuthController
        import traceback
        
        # Validate required fields
        name = self.name_var.get().strip()
        email = self.email_var.get().strip()
        password = self.pass_var.get()
        confirm = self.conf_var.get()
        phone = self.phone_var.get().strip()
        
        if not name:
            self.err_var.set("Full name is required.")
            return
        if not email:
            self.err_var.set("Email address is required.")
            return
        if not password:
            self.err_var.set("Password is required.")
            return
        if not confirm:
            self.err_var.set("Please confirm your password.")
            return
        
        try:
            uid = AuthController.register(name, email, password, confirm, phone)
            self.err_var.set("")  # Clear any previous errors
            from tkinter import messagebox
            messagebox.showinfo(
                "Success",
                "Account created successfully!\nPlease log in with your credentials.",
                parent=self,
            )
            self._back()
        except Exception as e:
            error_msg = str(e)
            self.err_var.set(error_msg)
            import sys
            traceback.print_exc(file=sys.stderr)

    def _back(self):
        self.app.navigate("login")
