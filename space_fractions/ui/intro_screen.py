"""Intro screen: short animated title on a tkinter Canvas."""

from __future__ import annotations

import tkinter as tk

from space_fractions.ui.screen import Screen

TITLE = "SPACE FRACTIONS"
SUBTITLE = "A fraction adventure for grade 6"


class IntroScreen(Screen):
    def __init__(self, app, frame):
        super().__init__(app, frame)
        self.canvas = None
        self._step = 0
        self._alpha = 0.0
        self._text_id = None
        self._done = False

    def build(self) -> None:
        self.canvas = tk.Canvas(
            self.frame, bg="black", highlightthickness=0, width=800, height=500
        )
        self.canvas.pack(fill="both", expand=True)
        self.canvas.create_text(
            400, 150, text=SUBTITLE, fill="#8888cc",
            font=("Helvetica", 16), tags="subtitle",
        )
        self._text_id = self.canvas.create_text(
            400, 250, text=TITLE, fill="#ffffff",
            font=("Helvetica", 40, "bold"), tags="title",
        )
        self.canvas.create_text(
            400, 320, text="(Starring: numerators & denominators)",
            fill="#aaaacc", font=("Helvetica", 12), tags="hint",
        )
        # Animate: fade title in over ~1.6s then show the "Continue" hint.
        self.schedule(40, self._animate)

    def _animate(self) -> None:
        if self.canvas is None or not self.canvas.winfo_exists():
            return
        self._step += 1
        # pulse: brighten title via colour interpolation over 20 steps
        intensity = min(255, int(90 + self._step * 8))
        color = f"#{intensity:02x}{intensity:02x}ff"
        self.canvas.itemconfigure(self._text_id, fill=color)
        if self._step < 22:
            self.schedule(40, self._animate)
        else:
            # settle into "Press a button to begin"
            self.canvas.create_text(
                400, 380, text="Press any button to continue",
                fill="#ffffff", font=("Helvetica", 14), tags="continue",
            )
            self._done = True
            self.frame.focus_set()
            # Bind to the canvas too: the canvas fills the whole frame, so a
            # click on the frame never fires. Keys are still bound to the frame
            # (and to the canvas so keyboard focus is not swallowed).
            self.canvas.bind("<Button-1>", self._advance)
            self.frame.bind("<Key>", self._advance)
            self.canvas.bind("<Key>", self._advance)

    def _advance(self, _event=None):
        if not self._done:
            return
        self.canvas.unbind("<Button-1>")
        self.canvas.unbind("<Key>")
        self.frame.unbind("<Key>")
        self.app.show_menu()

    def close(self) -> None:
        if self.canvas is not None:
            self.canvas.unbind("<Button-1>")
            self.canvas.unbind("<Key>")
        self.frame.unbind("<Key>")
        super().close()
