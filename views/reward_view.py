import tkinter as tk
import customtkinter as ctk
from config import COLORS
from views.base_window import make_label, make_button, make_card
from utils.formatters import fmt_eco, fmt_date


class RewardView:
    def __init__(self, parent, rewards: list,
                 total_points: int, leaderboard: list, user: dict):
        self.parent      = parent
        self.rewards     = rewards
        self.total_pts   = total_points
        self.leaderboard = leaderboard
        self.user        = user
        self._render()

    def _render(self):
        for w in self.parent.winfo_children():
            w.destroy()

        # Hero banner
        hero = ctk.CTkFrame(
            self.parent,
            fg_color=COLORS["primary"],
            corner_radius=16,
        )
        hero.pack(fill="x", padx=0, pady=(16, 12))

        make_label(hero, "🌿 Eco Rewards",
                   22, bold=True,
                   color=COLORS["text_light"]).pack(pady=(18, 4))
        make_label(hero, fmt_eco(self.total_pts),
                   36, bold=True,
                   color=COLORS["accent"]).pack()
        make_label(hero,
                   "Earn points by repairing, recycling & donating!",
                   13, color=COLORS["accent"]).pack(pady=(4, 18))

        # Guide
        guide = make_card(self.parent)
        guide.pack(fill="x", padx=0, pady=(0, 12))
        make_label(guide, "How to Earn", 14, bold=True).pack(
            anchor="w", padx=16, pady=(12, 6))
        guide_items = [
            ("🛒 Purchase",   "10 pts",  COLORS["primary"]),
            ("🔧 Repair",     "50 pts",  COLORS["warning"]),
            ("♻ Recycle",    "80 pts",  COLORS["secondary"]),
            ("❤ Donate",    "100 pts", "#9333EA"),
            ("✨ Redeem",     "1000 pts → discount", COLORS["text_dark"]),
        ]
        row = ctk.CTkFrame(guide, fg_color="transparent")
        row.pack(padx=16, pady=(0, 12))
        for icon_text, pts, color in guide_items:
            box = ctk.CTkFrame(row, fg_color=color,
                               corner_radius=10, width=130, height=70)
            box.pack(side="left", padx=6)
            box.pack_propagate(False)
            make_label(box, icon_text, 13, bold=True,
                       color="white").place(relx=0.5, rely=0.35,
                                            anchor="center")
            make_label(box, pts, 15, bold=True,
                       color="white").place(relx=0.5, rely=0.72,
                                            anchor="center")

        two_col = ctk.CTkFrame(self.parent, fg_color="transparent")
        two_col.pack(fill="both", expand=True, padx=0, pady=(0, 16))

        # History
        hist = make_card(two_col)
        hist.pack(side="left", fill="both", expand=True, padx=(0, 6))
        make_label(hist, "Reward History", 14, bold=True).pack(
            anchor="w", padx=16, pady=(12, 6))
        if not self.rewards:
            make_label(hist, "No rewards yet.", 12,
                       color=COLORS["text_muted"]).pack(pady=20)
        else:
            for r in self.rewards[:8]:
                rrow = ctk.CTkFrame(hist, fg_color=COLORS["background"],
                                    corner_radius=6)
                rrow.pack(fill="x", padx=12, pady=3)
                action_colors = {
                    "purchase": COLORS["primary"],
                    "repair"  : COLORS["warning"],
                    "recycle" : COLORS["secondary"],
                    "donate"  : "#9333EA",
                }
                ac = action_colors.get(r["action"], COLORS["text_muted"])
                ctk.CTkLabel(
                    rrow, text=r["action"].capitalize(),
                    fg_color=ac, text_color="white",
                    font=("Segoe UI", 11, "bold"),
                    corner_radius=4, width=70, height=20,
                ).pack(side="left", padx=10, pady=6)
                make_label(rrow, f"+{r['points']} pts", 12,
                           color=COLORS["success"]).pack(side="right",
                                                          padx=10)

        # Leaderboard
        lead = make_card(two_col)
        lead.pack(side="left", fill="both", expand=True, padx=(6, 0))
        if self.user.get('role') == 'admin':
            make_label(lead, "🏆 Leaderboard", 14, bold=True).pack(
                anchor="w", padx=16, pady=(12, 6))
            for i, u in enumerate(self.leaderboard[:8], 1):
                lrow = ctk.CTkFrame(lead, fg_color=COLORS["background"],
                                    corner_radius=6)
                lrow.pack(fill="x", padx=12, pady=3)
                medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(i, f"#{i}")
                make_label(lrow, f"{medal} {u['full_name']}",
                           12).pack(side="left", padx=10, pady=6)
                make_label(lrow, fmt_eco(u["eco_points"]),
                           12, color=COLORS["success"]).pack(
                    side="right", padx=10)
        else:
            make_label(lead, "🏆 Your Position", 14, bold=True).pack(
                anchor="w", padx=16, pady=(12, 6))
            # Find user's position
            user_entry = None
            position = None
            for i, u in enumerate(self.leaderboard, 1):
                if u['id'] == self.user['id']:
                    user_entry = u
                    position = i
                    break
            if user_entry:
                lrow = ctk.CTkFrame(lead, fg_color=COLORS["background"],
                                    corner_radius=6)
                lrow.pack(fill="x", padx=12, pady=3)
                medal = {1: "🥇", 2: "🥈", 3: "🥉"}.get(position, f"#{position}")
                make_label(lrow, f"{medal} {user_entry['full_name']}",
                           12).pack(side="left", padx=10, pady=6)
                # No points shown for non-admin
