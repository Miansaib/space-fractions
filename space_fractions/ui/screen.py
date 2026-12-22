"""Screen abstraction with safe after() callback tracking.

Every screen that schedules ``after`` callbacks registers them here so the app
can cancel them when the screen is closed (prevents late callbacks firing on a
destroyed widget / stale screen).
"""

from __future__ import annotations

import tkinter as tk


class Screen:
    """Base class for all UI screens."""

    TITLE = "Space Fractions"

    def __init__(self, app: "SpaceFractionsApp", frame: tk.Frame):
        self.app = app
        self.frame = frame
        self._after_ids = set()

    def schedule(self, delay_ms: int, callback) -> None:
        def runner():
            self._after_ids.discard(after_id)
            callback()

        after_id = self.frame.after(delay_ms, runner)
        self._after_ids.add(after_id)

    def close(self) -> None:
        """Cancel pending callbacks and destroy the frame."""
        for after_id in list(self._after_ids):
            try:
                self.frame.after_cancel(after_id)
            except Exception:
                pass
        self._after_ids.clear()
        if self.frame is not None and self.frame.winfo_exists():
            self.frame.destroy()

    def build(self) -> None:
        """Populate the screen. Overridden by subclasses."""
        raise NotImplementedError
