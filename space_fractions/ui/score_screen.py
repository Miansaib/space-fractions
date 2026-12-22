"""Ending / score screen with feedback (View Score use case)."""

from __future__ import annotations

import tkinter as tk

from space_fractions.game.game import Game
from space_fractions.ui.screen import Screen


class ScoreScreen(Screen):
    def __init__(self, app, frame, game: Game):
        super().__init__(app, frame)
        self.game = game

    def build(self) -> None:
        container = tk.Frame(self.frame, bg="#0b1026")
        container.pack(fill="both", expand=True)
        tk.Label(
            container, text="Game Over", bg="#0b1026", fg="#ffcc66",
            font=("Helvetica", 28, "bold"),
        ).pack(pady=30)

        message = self.game.calculate_score_message()
        tk.Label(
            container, text="Final Score", bg="#0b1026", fg="#ffffff",
            font=("Helvetica", 16),
        ).pack(pady=(10, 0))
        tk.Label(
            container, text=str(self.game.view_score()), bg="#0b1026", fg="#66ff66",
            font=("Helvetica", 48, "bold"),
        ).pack(pady=5)
        tk.Label(
            container, text=message, bg="#0b1026", fg="#ddddff",
            font=("Helvetica", 14),
        ).pack(pady=10)
        tk.Label(
            container,
            text=f"Correct: {self.game.correct_count()} / {self.game.total_questions()}",
            bg="#0b1026", fg="#aaaacc", font=("Helvetica", 12),
        ).pack(pady=5)

        controls = tk.Frame(container, bg="#0b1026")
        controls.pack(pady=20)
        tk.Button(
            controls, text="Play Again", command=self.app.start_game,
            font=("Helvetica", 13), bg="#22335a", fg="white", width=16,
        ).pack(side="left", padx=8)
        tk.Button(
            controls, text="Main Menu", command=self.app.show_menu,
            font=("Helvetica", 13), bg="#22335a", fg="white", width=16,
        ).pack(side="left", padx=8)
