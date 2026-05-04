import tkinter as tk
import customtkinter as ctk
from config import COLORS, LIFECYCLE_STATES
from views.base_window import make_label, make_button, make_card
from utils.formatters import fmt_date


class LifecycleView:
    """Renders product lifecycle history."""

    STATUS_COLORS = {
        "New"      : "#10B981",
        "In Use"   : "#2D6A4F",
        "Repairing": "#F59E0B",
        "Reused"   : "#52B788",
        "Recycled" : "#0EA5E9",
        "Disposed" : "#EF4444",
    }

    def __init__(self, parent, history: list):
        self.parent  = parent
        self.history = history
        self._render()

    def _render(self):
        for w in self.parent.winfo_children():
            w.destroy()

        make_label(self.parent, "🔄 My Product Lifecycle",
                   20, bold=True,
                   color=COLORS["primary"]).pack(
            anchor="w", padx=0, pady=(16, 8))

        if self.history:
            status_counts = {state: 0 for state in LIFECYCLE_STATES}
            for entry in self.history:
                if entry["status"] in status_counts:
                    status_counts[entry["status"]] += 1

            latest_status = self.history[0]["status"]

            stepper = ctk.CTkFrame(self.parent, fg_color="transparent")
            stepper.pack(fill="x", padx=0, pady=(0, 16))

            for index, status in enumerate(LIFECYCLE_STATES):
                is_active = status == latest_status
                status_color = self.STATUS_COLORS.get(status, COLORS["text_muted"])
                frame = ctk.CTkFrame(
                    stepper,
                    fg_color="#F8FAFB" if not is_active else status_color,
                    corner_radius=16,
                    border_width=2 if is_active else 1,
                    border_color=status_color if is_active else "#E5E7EB",
                )
                frame.pack(side="left", expand=True, fill="x",
                           padx=(0 if index == 0 else 8))

                label_color = "white" if is_active else COLORS["text_dark"]
                make_label(frame, status, 12, bold=True,
                           color=label_color).pack(pady=(10, 2))
                make_label(frame, f"{status_counts.get(status, 0)} records",
                           10, color=label_color).pack(pady=(0, 10))

                if index < len(LIFECYCLE_STATES) - 1:
                    connector = ctk.CTkFrame(stepper, fg_color="#D1D5DB", width=16, height=2)
                    connector.pack(side="left", pady=24)

        else:
            make_label(self.parent,
                       "No lifecycle history found.",
                       14, color=COLORS["text_muted"]).pack(pady=60)
            return

        for entry in self.history:
            card = make_card(self.parent)
            card.pack(fill="x", padx=0, pady=4)

            row = ctk.CTkFrame(card, fg_color="transparent")
            row.pack(fill="x", padx=16, pady=10)

            # Status badge
            sc = self.STATUS_COLORS.get(entry["status"], COLORS["text_muted"])
            ctk.CTkLabel(
                row, text=entry["status"],
                fg_color=sc, text_color="white",
                font=("Segoe UI", 12, "bold"),
                corner_radius=6, width=90, height=26,
            ).pack(side="left", padx=(0, 12))

            prod = ctk.CTkFrame(row, fg_color="transparent")
            prod.pack(side="left", fill="both", expand=True)
            make_label(prod,
                       entry.get("product_name", "Unknown Product"),
                       13, bold=True).pack(anchor="w")
            if entry.get("note"):
                make_label(prod, entry["note"], 11,
                           color=COLORS["text_muted"]).pack(anchor="w")

            make_label(row, fmt_date(entry.get("changed_at")),
                       11, color=COLORS["text_muted"]).pack(side="right")
