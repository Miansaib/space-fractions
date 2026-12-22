"""SpaceFractionsApp: main tkinter application wiring screens and components."""

from __future__ import annotations

import tkinter as tk

from space_fractions.admin.admin import Admin, default_pin_hash
from space_fractions.game.game import Game
from space_fractions.questions.repository import (
    QuestionRepository,
    default_db_path,
)
from space_fractions.questions.seed import seed_repository

from space_fractions.ui.screen import Screen
from space_fractions.ui.intro_screen import IntroScreen
from space_fractions.ui.menu_screen import MenuScreen
from space_fractions.ui.help_screen import HelpScreen
from space_fractions.ui.game_screen import GameScreen
from space_fractions.ui.score_screen import ScoreScreen
from space_fractions.ui.admin_screen import AdminScreen


class SpaceFractionsApp:
    """Top-level application object (the UI component)."""

    def __init__(self, db_path: str = None, root: tk.Tk = None,
                 admin_pin_hash: str = None):
        self._owns_root = root is None
        self.root = root if root is not None else tk.Tk()
        self.root.title(Screen.TITLE)
        self.root.geometry("820x540")

        # Storage (QuestionComponent)
        if db_path is None:
            db_path = default_db_path()
        self.db_path = db_path
        self.repository = QuestionRepository(db_path)
        seed_repository(self.repository)

        # Admin component (pin hash stored only as salted hash)
        self.admin_pin_hash = admin_pin_hash or default_pin_hash()
        # Note: in a real deployment the hash is stored (e.g. in a file), not
        # regenerated each launch. The default PIN is handled for the demo.

        self._screen = None
        self._game = None
        self.root.protocol("WM_DELETE_WINDOW", self.quit_app)

    def _clear_screen(self) -> None:
        if self._screen is not None:
            self._screen.close()
            self._screen = None

    def _mount(self, screen: Screen) -> None:
        self._clear_screen()
        frame = tk.Frame(self.root, bg="#0b1026")
        frame.pack(fill="both", expand=True)
        screen.frame = frame
        screen.build()
        self._screen = screen

    # -- navigation ------------------------------------------------------

    def show_intro(self) -> None:
        self._mount(IntroScreen(self, None))

    def show_menu(self) -> None:
        self._mount(MenuScreen(self, None))

    def show_help(self) -> None:
        self._mount(HelpScreen(self, None))

    def start_game(self) -> None:
        questions = self.repository.all()
        if not questions:
            self.show_menu()
            return
        self._game = Game(game_id=f"game-{id(questions)}", questions=questions)
        self._mount(GameScreen(self, None, self._game))

    def show_score(self) -> None:
        if self._game is None:
            self.show_menu()
            return
        self._mount(ScoreScreen(self, None, self._game))

    def show_admin(self) -> None:
        admin = Admin("admin-1", "admin", self.repository)
        self._mount(AdminScreen(self, None, admin))

    def quit_app(self) -> None:
        try:
            self._clear_screen()
        finally:
            self.repository.close()
            self.root.destroy()

    def run(self) -> None:
        self.show_intro()
        self.root.mainloop()
