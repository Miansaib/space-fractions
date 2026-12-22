"""Main menu screen."""

from __future__ import annotations

import tkinter as tk

from space_fractions.ui.screen import Screen


class MenuScreen(Screen):
    def build(self) -> None:
        container = tk.Frame(self.frame, bg="#0b1026")
        container.pack(fill="both", expand=True)
        tk.Label(
            container, text="Space Fractions", bg="#0b1026", fg="white",
            font=("Helvetica", 32, "bold"),
        ).pack(pady=30)
        tk.Label(
            container, text="Main Menu", bg="#0b1026", fg="#bbbbdd",
            font=("Helvetica", 18),
        ).pack(pady=(0, 20))

        buttons = [
            ("Play Game", self.app.start_game),
            ("View Help", self.app.show_help),
            ("View Score", self.app.show_score),
            ("Admin", self.app.show_admin),
            ("Quit", self.app.quit_app),
        ]
        for label, command in buttons:
            tk.Button(
                container, text=label, command=command, width=24,
                font=("Helvetica", 14), bg="#22335a", fg="white",
                activebackground="#33508a",
            ).pack(pady=6)
