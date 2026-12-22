"""Game screen implementing the Play Game sequence and the state machine."""

from __future__ import annotations

import tkinter as tk

from space_fractions.game.game import Game
from space_fractions.game.states import GameState, InvalidTransitionError
from space_fractions.questions.models import Question
from space_fractions.ui.screen import Screen


class GameScreen(Screen):
    CORRECT_BG = "#0a3d0a"   # green
    WRONG_BG = "#5a0a0a"     # red

    def __init__(self, app, frame, game: Game):
        super().__init__(app, frame)
        self.game = game
        self.option_buttons = []
        self.prompt_label = None
        self.feedback_label = None
        self.state_label = None
        self.score_label = None
        self.pause_button = None
        self.end_button = None
        self.selected_var = tk.StringVar(value="")

    def build(self) -> None:
        container = tk.Frame(self.frame, bg="#0b1026")
        container.pack(fill="both", expand=True)

        header = tk.Frame(container, bg="#0b1026")
        header.pack(fill="x", pady=8)
        tk.Label(
            header, text="Playing", bg="#0b1026", fg="#ffffff",
            font=("Helvetica", 14),
        ).pack(side="left", padx=12)
        self.state_label = tk.Label(
            header, text="State: Playing", bg="#0b1026", fg="#88cc88",
            font=("Helvetica", 13),
        )
        self.state_label.pack(side="left", padx=12)
        self.score_label = tk.Label(
            header, text=f"Score: 0", bg="#0b1026", fg="#ffffff",
            font=("Helvetica", 14),
        )
        self.score_label.pack(side="right", padx=12)

        self.prompt_label = tk.Label(
            container, text="", bg="#0b1026", fg="#ffffff",
            font=("Helvetica", 18, "bold"), wraplength=600,
        )
        self.prompt_label.pack(pady=20)

        options_frame = tk.Frame(container, bg="#0b1026")
        options_frame.pack(pady=10)
        self.option_buttons = []
        for i in range(4):
            btn = tk.Radiobutton(
                options_frame, text="", variable=self.selected_var,
                value="", bg="#0b1026", fg="#ffffff",
                selectcolor="#0b1026", font=("Helvetica", 13),
                anchor="w", indicatoron=False, width=30,
                command=self._on_option_select,
            )
            btn.pack(fill="x", pady=3)
            self.option_buttons.append(btn)

        self.feedback_label = tk.Label(
            container, text="", bg="#0b1026", fg="#ffffff",
            font=("Helvetica", 14, "bold"),
        )
        self.feedback_label.pack(pady=10)

        controls = tk.Frame(container, bg="#0b1026")
        controls.pack(pady=10)
        tk.Button(
            controls, text="Submit Answer", command=self.submit,
            font=("Helvetica", 13), bg="#22335a", fg="white", width=16,
        ).pack(side="left", padx=6)
        self.pause_button = tk.Button(
            controls, text="Pause", command=self.pause,
            font=("Helvetica", 13), bg="#5a5522", fg="white", width=10,
        )
        self.pause_button.pack(side="left", padx=6)
        self.end_button = tk.Button(
            controls, text="End Game", command=self.end_game,
            font=("Helvetica", 13), bg="#5a2233", fg="white", width=10,
        )
        self.end_button.pack(side="left", padx=6)

        self._show_next_question()

    def _show_next_question(self) -> None:
        question = self.game.play()
        if question is None or self.game.is_game_over():
            self.app.show_score()
            return
        self.prompt_label.config(text=question.prompt)
        self.selected_var.set("")
        for i, btn in enumerate(self.option_buttons):
            text = question.options[i] if i < len(question.options) else ""
            btn.config(text=text, value=text)
            btn.config(state="normal", bg="#0b1026")
        self.feedback_label.config(text="")
        self._update_state_label()

    def _update_state_label(self) -> None:
        state = self.game.state
        name = state.value
        color = "#88cc88" if state is GameState.PLAYING else "#cccc88"
        if state is GameState.GAME_OVER:
            color = "#cc8888"
        if self.state_label is not None:
            self.state_label.config(text=f"State: {name}", fg=color)
        if self.option_buttons:
            enabled = state is GameState.PLAYING
            for btn in self.option_buttons:
                btn.config(state="normal" if enabled else "disabled")
        if self.pause_button is not None:
            if state is GameState.PLAYING:
                self.pause_button.config(text="Pause", state="normal")
            elif state is GameState.PAUSED:
                self.pause_button.config(text="Resume", state="normal")
            else:
                self.pause_button.config(state="disabled")
        if self.end_button is not None:
            self.end_button.config(
                state="normal" if state is GameState.PLAYING else "disabled"
            )
        if self.score_label is not None:
            self.score_label.config(text=f"Score: {self.game.score}")

    def _on_option_select(self) -> None:
        pass  # selection is tracked by selected_var

    def submit(self) -> None:
        if self.game.state is not GameState.PLAYING:
            self._show_error("Resume the game before answering.")
            return
        submitted = self.selected_var.get()
        if not submitted:
            self._show_error("Please choose an answer first.")
            return
        try:
            correct = self.game.submit_answer(submitted)
        except InvalidTransitionError as exc:
            self._show_error(str(exc))
            return
        if correct:
            self.feedback_label.config(text="Correct!", fg="#66ff66")
            self._highlight_options(correct_color=True)
        else:
            self.feedback_label.config(text="Wrong answer.", fg="#ff6666")
            self._highlight_options(correct_color=False)

    def _highlight_options(self, correct_color: bool) -> None:
        question = self.game.current_question()
        for btn in self.option_buttons:
            value = btn.cget("value")
            if not value:
                continue
            if value == question.answer:
                btn.config(bg=self.CORRECT_BG)
            elif value == self.selected_var.get() and not correct_color:
                btn.config(bg=self.WRONG_BG)
            else:
                btn.config(bg="#0b1026")
        # schedule advance to the next question after a short delay
        self.schedule(900, self._advance_question)

    def _advance_question(self) -> None:
        if self.game.state is GameState.GAME_OVER:
            return
        self.game.advance_if_needed()
        if self.game.is_game_over():
            self.app.show_score()
            return
        self._show_next_question()

    def pause(self) -> None:
        if self.game.state is GameState.PLAYING:
            self.game.pause()
            self._update_state_label()
        elif self.game.state is GameState.PAUSED:
            self.game.resume()
            self._update_state_label()

    def end_game(self) -> None:
        if self.game.state is not GameState.PLAYING:
            self._show_error("Resume the game before ending it.")
            return
        self.game.end_game()
        self.app.show_score()

    def _show_error(self, message: str) -> None:
        self.feedback_label.config(text=message, fg="#ffaa66")
