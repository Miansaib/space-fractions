"""Help screen for the end user (View Help use case)."""

from __future__ import annotations

import tkinter as tk

from space_fractions.ui.screen import Screen

HELP_TEXT = (
    "How to play Space Fractions:\n\n"
    "1. From the main menu, choose 'Play Game'.\n"
    "2. Read the fraction question and pick one of the options.\n"
    "3. A correct answer is shown in green; a wrong one in red.\n"
    "4. Use Pause to take a break and Resume to continue.\n"
    "5. When the game is done you will see your score.\n\n"
    "Topics: equivalent fractions, simplifying, comparing and adding.\n"
    "Good luck, astronaut!"
)


class HelpScreen(Screen):
    def build(self) -> None:
        container = tk.Frame(self.frame, bg="#0b1026")
        container.pack(fill="both", expand=True)
        tk.Label(
            container, text="Help", bg="#0b1026", fg="white",
            font=("Helvetica", 24, "bold"),
        ).pack(pady=20)
        tk.Label(
            container, text=HELP_TEXT, bg="#0b1026", fg="#ddddff",
            font=("Helvetica", 13), justify="left",
        ).pack(padx=40, pady=10)
        tk.Button(
            container, text="Back to Menu", command=self.app.show_menu,
            width=20, font=("Helvetica", 13), bg="#22335a", fg="white",
        ).pack(pady=15)
