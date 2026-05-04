import tkinter as tk
import customtkinter as ctk
from config import COLORS, WINDOW, APP_NAME

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("green")


class BaseWindow(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.minsize(WINDOW["min_w"], WINDOW["min_h"])
        self.configure(fg_color=COLORS["background"])
        self.state("zoomed")  # Maximize window on large screens
        self.update_idletasks()

    def _center(self):
        # Window is now maximized, centering not needed
        pass


class SingleModal(ctk.CTkToplevel):
    """Toplevel window that enforces a single instance."""

    def __init__(self, master, *args, **kwargs):
        cls = type(self)
        if "_creating" not in cls.__dict__:
            cls._creating = False
        if "_instance" not in cls.__dict__:
            cls._instance = None

        if cls._creating:
            return

        existing = cls._instance
        if existing and existing.winfo_exists():
            try:
                existing.destroy()
            except Exception:
                pass

        cls._creating = True
        try:
            super().__init__(master, *args, **kwargs)
            cls._instance = self
            self.grab_set()
            self.focus_force()
            self.protocol("WM_DELETE_WINDOW", self._on_close)
        finally:
            cls._creating = False

    def _on_close(self):
        cls = type(self)
        if getattr(cls, "_instance", None) is self:
            cls._instance = None
        self.destroy()


class NamedModal(ctk.CTkToplevel):
    """Toplevel window with one instance per key."""

    def __init__(self, master, key, *args, **kwargs):
        cls = type(self)
        if "_creating" not in cls.__dict__:
            cls._creating = set()
        if "_instances" not in cls.__dict__:
            cls._instances = {}

        if key in cls._creating:
            return

        existing = cls._instances.get(key)
        if existing and existing.winfo_exists():
            try:
                existing.destroy()
            except Exception:
                pass

        cls._creating.add(key)
        try:
            super().__init__(master, *args, **kwargs)
            cls._instances[key] = self
            self._modal_key = key
            self.grab_set()
            self.focus_force()
            self.protocol("WM_DELETE_WINDOW", self._on_close)
        finally:
            cls._creating.discard(key)

    def _on_close(self):
        cls = type(self)
        if getattr(cls, "_instances", {}).get(self._modal_key) is self:
            cls._instances.pop(self._modal_key, None)
        self.destroy()


# ── Reusable small widgets ────────────────────────────────

def make_label(parent, text, font_size=14, bold=False,
               color=None, **kw):
    color = color or COLORS["text_dark"]
    weight = "bold" if bold else "normal"
    return ctk.CTkLabel(
        parent, text=text,
        font=("Segoe UI", font_size, weight),
        text_color=color, **kw,
    )


def make_button(parent, text, command, width=140, height=38,
                color=None, hover=None, text_color=None, **kw):
    options = {
        "text": text,
        "command": command,
        "height": height,
        "fg_color": color or COLORS["primary"],
        "hover_color": hover or COLORS["hover"],
        "text_color": text_color or COLORS["text_light"],
        "font": ("Segoe UI", 13, "bold"),
        "corner_radius": 8,
        **kw,
    }
    if width is not None:
        options["width"] = width
    return ctk.CTkButton(parent, **options)


def make_entry(parent, placeholder="", width=280,
               show="", **kw):
    return ctk.CTkEntry(
        parent, placeholder_text=placeholder,
        width=width, height=40, show=show,
        font=("Segoe UI", 13),
        border_color=COLORS["secondary"],
        **kw,
    )


def make_card(parent, **kw):
    options = {
        "fg_color": COLORS["card"],
        "corner_radius": 6,
        "border_width": 1,
        "border_color": "#E5E7EB",
    }
    options.update(kw)
    return ctk.CTkFrame(parent, **options)
